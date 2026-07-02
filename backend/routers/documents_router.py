import os
import shutil
from typing import List
from fastapi import APIRouter, Depends, UploadFile, File, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session
from .. import models, schemas, auth, database
from ..tasks import process_uploaded_document

router = APIRouter(
    prefix="/documents",
    tags=["Knowledge Base"],
)

UPLOAD_DIR = os.getenv("UPLOAD_DIR", "./uploads")
os.makedirs(UPLOAD_DIR, exist_ok=True)

@router.post("/", response_model=dict)
async def upload_document(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(auth.get_current_active_user)
):
    if not file.filename:
        raise HTTPException(status_code=400, detail="No file uploaded")
    
    # Save the file
    file_path = os.path.join(UPLOAD_DIR, f"{current_user.id}_{file.filename}")
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    
    # Create DB record
    db_document = models.Document(
        title=file.filename,
        content_type=file.filename.split('.')[-1].lower(),
        file_path=file_path,
        status="pending",
        owner_id=current_user.id
    )
    db.add(db_document)
    db.commit()
    db.refresh(db_document)

    # Queue Celery task
    process_uploaded_document.delay(db_document.id)

    return {"message": "Document uploaded and processing started.", "document_id": db_document.id}

@router.get("/", response_model=List[dict])
def list_documents(
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(auth.get_current_active_user)
):
    docs = db.query(models.Document).filter(models.Document.owner_id == current_user.id).all()
    return [{"id": d.id, "title": d.title, "status": d.status, "created_at": d.created_at} for d in docs]
