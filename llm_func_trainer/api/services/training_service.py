import asyncio
import uuid
import threading
import time
from typing import Dict
from ..schemas import TrainingConfig, TrainingStatus
from ...utils.logger import logger

# Global dictionary to store jobs
# In a real production app, this should be in a database or Redis
jobs: Dict[str, Dict] = {}

class TrainingJobManager:
    def __init__(self):
        pass

    def start_training(self, config: TrainingConfig) -> str:
        job_id = str(uuid.uuid4())
        jobs[job_id] = {
            "status": TrainingStatus.PENDING,
            "config": config,
            "thread": None,
            "stop_flag": False,
            "logs": [] 
        }
        
        # Start training in a separate thread
        thread = threading.Thread(target=self._run_training, args=(job_id, config))
        jobs[job_id]["thread"] = thread
        thread.start()
        
        return job_id

    def _run_training(self, job_id: str, config: TrainingConfig):
        logger.info(f"Job {job_id} started training.")
        jobs[job_id]["status"] = TrainingStatus.RUNNING
        
        try:
            # TODO: Replace with actual SFTTrainer logic
            # Simulating training loop
            total_steps = 10
            for i in range(total_steps):
                if jobs[job_id]["stop_flag"]:
                    logger.info(f"Job {job_id} stopped by user.")
                    jobs[job_id]["status"] = TrainingStatus.STOPPED
                    return

                # Simulate work
                time.sleep(1) 
                
                # Update mock logs (in real implementation, this goes to callback)
                log_entry = {"step": i + 1, "loss": 2.0 - (i * 0.1)}
                jobs[job_id]["logs"].append(log_entry)
                logger.info(f"Job {job_id} step {i+1}/{total_steps}")

            jobs[job_id]["status"] = TrainingStatus.COMPLETED
            logger.info(f"Job {job_id} completed.")
            
        except Exception as e:
            logger.error(f"Job {job_id} failed: {e}")
            jobs[job_id]["status"] = TrainingStatus.FAILED

    def stop_training(self, job_id: str) -> bool:
        if job_id in jobs and jobs[job_id]["status"] in [TrainingStatus.PENDING, TrainingStatus.RUNNING]:
            jobs[job_id]["stop_flag"] = True
            return True
        return False

    def get_status(self, job_id: str) -> TrainingStatus:
        if job_id in jobs:
            return jobs[job_id]["status"]
        return None

training_manager = TrainingJobManager()

