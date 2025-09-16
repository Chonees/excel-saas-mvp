from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, status
from sqlalchemy.orm import Session
from typing import List
from ..database import get_db
from ..models import User, ExcelFile, Prediction
from ..schemas import ExcelFileResponse
from ..services.auth import get_current_active_user
from ..services.storage import storage_service
from ..services.queue import queue_service
import uuid

router = APIRouter(prefix="/api/files", tags=["Excel Files"])

@router.post("/upload", response_model=ExcelFileResponse)
async def upload_excel(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    # Validate file type
    if not file.filename.endswith(('.xlsx', '.xls', '.csv')):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only Excel files (.xlsx, .xls) and CSV files are allowed"
        )
    
    # Read file content
    file_content = await file.read()
    
    # Upload to storage
    storage_path = storage_service.upload_file(
        file_content,
        file.filename,
        str(current_user.tenant_id)
    )
    
    # Create database record
    excel_file = ExcelFile(
        tenant_id=current_user.tenant_id,
        user_id=current_user.id,
        filename=file.filename,
        original_name=file.filename,
        file_size=len(file_content),
        storage_path=storage_path,
        status='pending'
    )
    db.add(excel_file)
    db.commit()
    db.refresh(excel_file)
    
    # Enqueue processing job
    queue_service.enqueue_job('process_excel', {
        'file_id': str(excel_file.id),
        'storage_path': storage_path,
        'tenant_id': str(current_user.tenant_id)
    })
    
    return excel_file

@router.get("/", response_model=List[ExcelFileResponse])
async def list_files(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    files = db.query(ExcelFile).filter(
        ExcelFile.tenant_id == current_user.tenant_id
    ).order_by(ExcelFile.created_at.desc()).all()
    
    # Add predictions to each file
    for file in files:
        predictions = db.query(Prediction).filter(
            Prediction.file_id == file.id
        ).all()
        file.predictions = [
            {
                "type": p.prediction_type,
                "value": p.prediction_value,
                "confidence": p.confidence_score
            }
            for p in predictions
        ]
    
    return files

@router.get("/{file_id}", response_model=ExcelFileResponse)
async def get_file(
    file_id: uuid.UUID,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    file = db.query(ExcelFile).filter(
        ExcelFile.id == file_id,
        ExcelFile.tenant_id == current_user.tenant_id
    ).first()
    
    if not file:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="File not found"
        )
    
    # Add predictions
    predictions = db.query(Prediction).filter(
        Prediction.file_id == file.id
    ).all()
    file.predictions = [
        {
            "type": p.prediction_type,
            "value": p.prediction_value,
            "confidence": p.confidence_score
        }
        for p in predictions
    ]
    
    return file

@router.delete("/{file_id}")
async def delete_file(
    file_id: uuid.UUID,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    file = db.query(ExcelFile).filter(
        ExcelFile.id == file_id,
        ExcelFile.tenant_id == current_user.tenant_id
    ).first()
    
    if not file:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="File not found"
        )
    
    # Delete from storage
    if file.storage_path:
        storage_service.delete_file(file.storage_path)
    
    # Delete from database
    db.delete(file)
    db.commit()
    
    return {"message": "File deleted successfully"}
