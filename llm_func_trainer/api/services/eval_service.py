import uuid
import threading
from typing import Dict
from ...utils.logger import logger
from ...eval.runner import run_evaluation, load_result
from ..schemas import EvaluationConfig, TrainingStatus

eval_jobs: Dict[str, Dict] = {}

class EvaluationJobManager:
    def start_eval(self, config: EvaluationConfig) -> str:
        job_id = str(uuid.uuid4())
        eval_jobs[job_id] = {
            "status": TrainingStatus.PENDING,
            "config": config,
            "thread": None,
            "result_path": None,
            "error": None,
        }
        thread = threading.Thread(target=self._run_eval, args=(job_id, config), daemon=True)
        eval_jobs[job_id]["thread"] = thread
        thread.start()
        return job_id

    def _run_eval(self, job_id: str, config: EvaluationConfig):
        try:
            logger.info(f"[Eval] Job {job_id} start, model={config.model_path}")
            eval_jobs[job_id]["status"] = TrainingStatus.RUNNING
            result_path = run_evaluation(
                model_path=config.model_path,
                test_categories=config.test_categories,
                backend=config.backend,
                num_gpus=config.num_gpus,
                gpu_memory_utilization=config.gpu_memory_utilization,
            )
            eval_jobs[job_id]["result_path"] = result_path
            eval_jobs[job_id]["status"] = TrainingStatus.COMPLETED
            logger.info(f"[Eval] Job {job_id} completed, result={result_path}")
        except Exception as e:
            logger.error(f"[Eval] Job {job_id} failed: {e}")
            eval_jobs[job_id]["error"] = str(e)
            eval_jobs[job_id]["status"] = TrainingStatus.FAILED

    def get_status(self, job_id: str):
        return eval_jobs.get(job_id, {}).get("status")

    def get_result(self, job_id: str):
        job = eval_jobs.get(job_id)
        if not job or not job.get("result_path"):
            return None
        return load_result(job["result_path"])

eval_manager = EvaluationJobManager()

