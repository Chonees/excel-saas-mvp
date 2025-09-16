from sqlalchemy import Column, String, Boolean, DateTime, ForeignKey, Text, Integer, BigInteger, Float, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from .database_local import Base
import uuid

class Tenant(Base):
    __tablename__ = "tenants"
    
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    name = Column(String(255), nullable=False)
    domain = Column(String(255))
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, onupdate=func.now())

class User(Base):
    __tablename__ = "users"
    
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    tenant_id = Column(String(36), ForeignKey("tenants.id"), nullable=False)
    email = Column(String(255), unique=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    full_name = Column(String(255))
    is_active = Column(Boolean, default=True)
    is_admin = Column(Boolean, default=False)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, onupdate=func.now())
    
    tenant = relationship("Tenant", backref="users")

class ExcelFile(Base):
    __tablename__ = "excel_files"
    
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    tenant_id = Column(String(36), ForeignKey("tenants.id"), nullable=False)
    user_id = Column(String(36), ForeignKey("users.id"), nullable=False)
    filename = Column(String(255), nullable=False)
    original_name = Column(String(255), nullable=False)
    file_size = Column(BigInteger)
    storage_path = Column(String(500))
    status = Column(String(50), default='pending')
    error_message = Column(Text)
    sheets_count = Column(Integer)
    rows_count = Column(Integer)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, onupdate=func.now())
    
    tenant = relationship("Tenant", backref="excel_files")
    user = relationship("User", backref="excel_files")

class ExcelData(Base):
    __tablename__ = "excel_data"
    
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    file_id = Column(String(36), ForeignKey("excel_files.id"), nullable=False)
    sheet_name = Column(String(255))
    row_number = Column(Integer)
    column_name = Column(String(255))
    cell_value = Column(Text)
    data_type = Column(String(50))
    created_at = Column(DateTime, server_default=func.now())
    
    file = relationship("ExcelFile", backref="excel_data")

class StructuredData(Base):
    __tablename__ = "structured_data"
    
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    file_id = Column(String(36), ForeignKey("excel_files.id"), nullable=False)
    tenant_id = Column(String(36), ForeignKey("tenants.id"), nullable=False)
    data_category = Column(String(100))
    extracted_data = Column(JSON)
    metadata = Column(JSON)
    created_at = Column(DateTime, server_default=func.now())
    
    file = relationship("ExcelFile", backref="structured_data")
    tenant = relationship("Tenant", backref="structured_data")

class Prediction(Base):
    __tablename__ = "predictions"
    
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    file_id = Column(String(36), ForeignKey("excel_files.id"), nullable=False)
    tenant_id = Column(String(36), ForeignKey("tenants.id"), nullable=False)
    model_type = Column(String(100))
    model_version = Column(String(50))
    prediction_type = Column(String(100))
    prediction_value = Column(Text)
    confidence_score = Column(Float)
    metadata = Column(JSON)
    created_at = Column(DateTime, server_default=func.now())
    
    file = relationship("ExcelFile", backref="predictions")
    tenant = relationship("Tenant", backref="predictions")

class ProcessingJob(Base):
    __tablename__ = "processing_jobs"
    
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    file_id = Column(String(36), ForeignKey("excel_files.id"), nullable=False)
    job_type = Column(String(100))
    status = Column(String(50), default='queued')
    started_at = Column(DateTime)
    completed_at = Column(DateTime)
    error_message = Column(Text)
    created_at = Column(DateTime, server_default=func.now())
    
    file = relationship("ExcelFile", backref="processing_jobs")
