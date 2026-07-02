import json
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from pydantic import BaseModel
from .. import models, auth, database
from ..rag import generate_chat_response
from ..advanced_ai import summarize_conversation

router = APIRouter(
    prefix="/chat",
    tags=["Chat"],
)

class ChatRequest(BaseModel):
    message: str
    conversation_id: int = None

@router.post("/")
async def chat_endpoint(
    request: ChatRequest,
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(auth.get_current_active_user)
):
    # Handle conversation
    if request.conversation_id:
        conversation = db.query(models.Conversation).filter(models.Conversation.id == request.conversation_id).first()
        if not conversation or conversation.user_id != current_user.id:
            raise HTTPException(status_code=404, detail="Conversation not found")
    else:
        conversation = models.Conversation(user_id=current_user.id, title=request.message[:50])
        db.add(conversation)
        db.commit()
        db.refresh(conversation)

    # Save user message
    user_message = models.Message(
        conversation_id=conversation.id,
        role="user",
        content=request.message
    )
    db.add(user_message)
    db.commit()

    # Stream generator
    async def response_generator():
        full_response = ""
        citations = []
        
        async for chunk in generate_chat_response(current_user.id, request.message):
            data = json.loads(chunk)
            if "citations" in data:
                citations = data["citations"]
            if "token" in data:
                full_response += data["token"]
            yield chunk

        # Save assistant message after stream finishes
        assistant_message = models.Message(
            conversation_id=conversation.id,
            role="assistant",
            content=full_response,
            citations=json.dumps(citations)
        )
        db.add(assistant_message)
        db.commit()

    return StreamingResponse(response_generator(), media_type="text/event-stream")

@router.get("/history")
def get_conversations(
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(auth.get_current_active_user)
):
    conversations = db.query(models.Conversation).filter(models.Conversation.user_id == current_user.id).all()
    return [{"id": c.id, "title": c.title, "created_at": c.created_at} for c in conversations]

@router.get("/history/{conversation_id}")
def get_conversation_messages(
    conversation_id: int,
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(auth.get_current_active_user)
):
    conversation = db.query(models.Conversation).filter(models.Conversation.id == conversation_id).first()
    if not conversation or conversation.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="Conversation not found")
    
    return [{"id": m.id, "role": m.role, "content": m.content, "created_at": m.created_at} for m in conversation.messages]

@router.get("/summary/{conversation_id}")
def get_conversation_summary(
    conversation_id: int,
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(auth.get_current_active_user)
):
    conversation = db.query(models.Conversation).filter(models.Conversation.id == conversation_id).first()
    if not conversation or conversation.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="Conversation not found")
    
    summary = summarize_conversation(conversation.messages)
    return {"summary": summary}
