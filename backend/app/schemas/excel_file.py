from pydantic import BaseModel
from uuid import UUID
from typing import Optional, List, Dict, Any
from datetime import datetime

class ExcelFileUpload(BaseModel):
    filename: str
    original_name: str
    file_size: int

class ExcelFileResponse(BaseModel):
    id: UUID
    tenant_id: UUID
    user_id: UUID
    filename: str
    original_name: str
    file_size: Optional[int]
    status: str
    error_message: Optional[str]
    sheets_count: Optional[int]
    rows_count: Optional[int]
    created_at: datetime
    predictions: Optional[List[Dict[str, Any]]] = []

    class Config:
        from_attributes = True
