from pydantic import BaseModel
from uuid import UUID
from typing import Optional
from datetime import datetime

class TenantCreate(BaseModel):
    name: str
    domain: Optional[str] = None

class TenantResponse(BaseModel):
    id: UUID
    name: str
    domain: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True
