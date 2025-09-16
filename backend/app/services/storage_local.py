import os
import uuid
from typing import Optional
from pathlib import Path

class LocalStorageService:
    def __init__(self):
        self.storage_path = Path("./storage")
        self.storage_path.mkdir(exist_ok=True)
    
    def upload_file(self, file_data: bytes, filename: str, tenant_id: str) -> str:
        """Upload file to local filesystem and return the storage path"""
        try:
            # Create tenant directory
            tenant_path = self.storage_path / tenant_id
            tenant_path.mkdir(exist_ok=True)
            
            # Generate unique file ID
            file_id = str(uuid.uuid4())
            file_path = tenant_path / f"{file_id}_{filename}"
            
            # Save file
            with open(file_path, 'wb') as f:
                f.write(file_data)
            
            return str(file_path.relative_to(self.storage_path))
        except Exception as e:
            raise Exception(f"Error uploading file: {e}")
    
    def download_file(self, storage_path: str) -> bytes:
        """Download file from local filesystem"""
        try:
            file_path = self.storage_path / storage_path
            with open(file_path, 'rb') as f:
                return f.read()
        except Exception as e:
            raise Exception(f"Error downloading file: {e}")
    
    def delete_file(self, storage_path: str) -> bool:
        """Delete file from local filesystem"""
        try:
            file_path = self.storage_path / storage_path
            if file_path.exists():
                file_path.unlink()
            return True
        except Exception as e:
            print(f"Error deleting file: {e}")
            return False

storage_service = LocalStorageService()
