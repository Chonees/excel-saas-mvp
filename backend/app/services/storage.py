from minio import Minio
from minio.error import S3Error
from io import BytesIO
from typing import Optional
import uuid
from ..config import settings

class StorageService:
    def __init__(self):
        self.client = Minio(
            settings.MINIO_ENDPOINT,
            access_key=settings.MINIO_ACCESS_KEY,
            secret_key=settings.MINIO_SECRET_KEY,
            secure=settings.MINIO_SECURE
        )
        self.bucket = settings.MINIO_BUCKET
        self._ensure_bucket_exists()
    
    def _ensure_bucket_exists(self):
        try:
            if not self.client.bucket_exists(self.bucket):
                self.client.make_bucket(self.bucket)
        except S3Error as e:
            print(f"Error creating bucket: {e}")
    
    def upload_file(self, file_data: bytes, filename: str, tenant_id: str) -> str:
        """Upload file to MinIO and return the storage path"""
        try:
            file_id = str(uuid.uuid4())
            storage_path = f"{tenant_id}/{file_id}/{filename}"
            
            self.client.put_object(
                self.bucket,
                storage_path,
                BytesIO(file_data),
                len(file_data)
            )
            
            return storage_path
        except S3Error as e:
            raise Exception(f"Error uploading file: {e}")
    
    def download_file(self, storage_path: str) -> bytes:
        """Download file from MinIO"""
        try:
            response = self.client.get_object(self.bucket, storage_path)
            return response.read()
        except S3Error as e:
            raise Exception(f"Error downloading file: {e}")
    
    def delete_file(self, storage_path: str) -> bool:
        """Delete file from MinIO"""
        try:
            self.client.remove_object(self.bucket, storage_path)
            return True
        except S3Error as e:
            print(f"Error deleting file: {e}")
            return False
    
    def get_file_url(self, storage_path: str, expires: int = 3600) -> str:
        """Get presigned URL for file"""
        try:
            return self.client.presigned_get_object(
                self.bucket,
                storage_path,
                expires=expires
            )
        except S3Error as e:
            raise Exception(f"Error generating URL: {e}")

storage_service = StorageService()
