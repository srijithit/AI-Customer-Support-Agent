from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func
from .. import models, auth, database

router = APIRouter(
    prefix="/admin",
    tags=["Admin Analytics"],
)

@router.get("/analytics")
def get_analytics(
    db: Session = Depends(database.get_db),
    current_admin: models.User = Depends(auth.get_current_admin_user)
):
    """
    Returns platform-wide metrics for the admin dashboard.
    Requires admin privileges.
    """
    total_users = db.query(models.User).count()
    total_conversations = db.query(models.Conversation).count()
    total_documents = db.query(models.Document).count()
    total_messages = db.query(models.Message).count()
    
    # Count documents by status
    docs_by_status = db.query(
        models.Document.status, 
        func.count(models.Document.id)
    ).group_by(models.Document.status).all()
    
    status_counts = {status: count for status, count in docs_by_status}

    # Recent users
    recent_users = db.query(models.User).order_by(models.User.created_at.desc()).limit(5).all()

    return {
        "metrics": {
            "total_users": total_users,
            "total_conversations": total_conversations,
            "total_documents": total_documents,
            "total_messages": total_messages
        },
        "document_status": status_counts,
        "recent_users": [{"id": u.id, "email": u.email, "role": u.role, "created_at": u.created_at} for u in recent_users]
    }
