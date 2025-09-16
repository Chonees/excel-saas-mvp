from sqlalchemy import Column, String, Integer, DateTime, ForeignKey, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from ..database_local import Base
import uuid

class ExcelData(Base):
    __tablename__ = "excel_data"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    file_id = Column(UUID(as_uuid=True), ForeignKey("excel_files.id"), nullable=False)
    sheet_name = Column(String(255))
    row_number = Column(Integer)
    column_name = Column(String(255))
    cell_value = Column(Text)
    data_type = Column(String(50))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    file = relationship("ExcelFile", backref="excel_data")
