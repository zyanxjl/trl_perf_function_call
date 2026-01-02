from fastapi import APIRouter, HTTPException
from ..schemas import EvaluationConfig, EvaluationJobResponse, EvaluationResult, TrainingStatus
from ..services.eval_service import eval_manager, eval_jobs

router = APIRouter()

@router.post("/start", response_model=EvaluationJobResponse)
async def start_eval(config: EvaluationConfig):
    job_id = eval_manager.start_eval(config)
    return EvaluationJobResponse(job_id=job_id, status=TrainingStatus.PENDING, message="Evaluation started")

@router.get("/status/{job_id}", response_model=EvaluationJobResponse)
async def get_status(job_id: str):
    status = eval_manager.get_status(job_id)
    if not status:
        raise HTTPException(status_code=404, detail="Job not found")
    return EvaluationJobResponse(job_id=job_id, status=status)

@router.get("/result/{job_id}", response_model=EvaluationResult)
async def get_result(job_id: str):
    result = eval_manager.get_result(job_id)
    if not result:
        raise HTTPException(status_code=404, detail="Result not ready or job not found")
    return result

@router.get("/history")
async def list_history():
    history = []
    for jid, job in eval_jobs.items():
        history.append({
            "job_id": jid,
            "status": job.get("status"),
            "result_path": job.get("result_path"),
            "error": job.get("error")
        })
    return history

