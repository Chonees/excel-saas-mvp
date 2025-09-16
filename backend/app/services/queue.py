import redis
import json
from typing import Dict, Any
from ..config import settings

class QueueService:
    def __init__(self):
        self.redis_client = redis.from_url(settings.REDIS_URL)
        self.queue_name = "excel_processing_queue"
    
    def enqueue_job(self, job_type: str, data: Dict[str, Any]) -> str:
        """Add a job to the processing queue"""
        job = {
            "type": job_type,
            "data": data
        }
        self.redis_client.lpush(self.queue_name, json.dumps(job))
        return f"Job {job_type} enqueued"
    
    def get_job(self) -> Dict[str, Any]:
        """Get a job from the queue (blocking)"""
        result = self.redis_client.brpop(self.queue_name, timeout=5)
        if result:
            return json.loads(result[1])
        return None
    
    def get_queue_size(self) -> int:
        """Get the current queue size"""
        return self.redis_client.llen(self.queue_name)

queue_service = QueueService()
