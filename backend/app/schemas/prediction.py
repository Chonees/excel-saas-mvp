from pydantic import BaseModel
from uuid import UUID
from typing import Optional, Dict, Any
from datetime import datetime

class PredictionResponse(BaseModel):
    id: UUID
    file_id: UUID
    tenant_id: UUID
    model_type: str
    model_version: Optional[str]
    prediction_type: str
    prediction_value: str
    confidence_score: Optional[float]
    metadata: Optional[Dict[str, Any]]
    created_at: datetime

    class Config:
        from_attributes = True
