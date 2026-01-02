from fastapi import APIRouter, HTTPException, WebSocket, WebSocketDisconnect
from ..schemas import TrainingConfig, JobResponse, TrainingStatus
from ..services.training_service import training_manager, jobs
import asyncio
import json

router = APIRouter()

@router.post("/start", response_model=JobResponse)
async def start_training(config: TrainingConfig):
    job_id = training_manager.start_training(config)
    return JobResponse(job_id=job_id, status=TrainingStatus.PENDING, message="Training started")

@router.post("/stop/{job_id}", response_model=JobResponse)
async def stop_training(job_id: str):
    success = training_manager.stop_training(job_id)
    if not success:
        raise HTTPException(status_code=400, detail="Job not found or cannot be stopped")
    status = training_manager.get_status(job_id)
    return JobResponse(job_id=job_id, status=status, message="Training stop requested")

@router.get("/status/{job_id}", response_model=JobResponse)
async def get_status(job_id: str):
    status = training_manager.get_status(job_id)
    if not status:
        raise HTTPException(status_code=404, detail="Job not found")
    return JobResponse(job_id=job_id, status=status)

@router.websocket("/ws/logs/{job_id}")
async def websocket_endpoint(websocket: WebSocket, job_id: str):
    await websocket.accept()
    try:
        if job_id not in jobs:
            await websocket.close(code=1000, reason="Job not found")
            return

        last_log_index = 0
        while True:
            # Check if job exists
            if job_id not in jobs:
                break
                
            job_data = jobs[job_id]
            current_logs = job_data.get("logs", [])
            
            # Send new logs
            if len(current_logs) > last_log_index:
                new_logs = current_logs[last_log_index:]
                for log in new_logs:
                    await websocket.send_json(log)
                last_log_index = len(current_logs)
            
            # Check if job finished
            if job_data["status"] in [TrainingStatus.COMPLETED, TrainingStatus.FAILED, TrainingStatus.STOPPED]:
                # Send one last check then close
                if len(current_logs) > last_log_index:
                    new_logs = current_logs[last_log_index:]
                    for log in new_logs:
                        await websocket.send_json(log)
                await websocket.send_json({"status": job_data["status"]})
                break
            
            await asyncio.sleep(0.5)
            
    except WebSocketDisconnect:
        print(f"Client disconnected from logs for {job_id}")

