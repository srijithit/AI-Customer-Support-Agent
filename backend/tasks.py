import os
from .database import SessionLocal
from .models import Document
from .document_processor import process_document
from celery_worker import celery_app

@celery_app.task(name="process_uploaded_document")
def process_uploaded_document(document_id: int):
    """
    Background task to process, chunk, and embed a document.
    """
    db = SessionLocal()
    try:
        document = db.query(Document).filter(Document.id == document_id).first()
        if not document:
            return "Document not found"

        document.status = "processing"
        db.commit()

        # Execute extraction and embedding
        success = process_document(document)

        if success:
            document.status = "indexed"
        else:
            document.status = "failed"
        
        db.commit()
        return "Success" if success else "Failed"
    except Exception as e:
        db.rollback()
        document = db.query(Document).filter(Document.id == document_id).first()
        if document:
            document.status = "failed"
            db.commit()
        raise e
    finally:
        db.close()
