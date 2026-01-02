import json
import os
import time
import random
from typing import List, Dict, Any

# Mock evaluation runner.
# In real usage, this should call gorilla/bfcl scripts.


def run_evaluation(
    model_path: str,
    test_categories: List[str],
    backend: str = "hf",
    num_gpus: int = 1,
    gpu_memory_utilization: float = 0.8,
    output_dir: str = "evaluation_results",
) -> str:
    os.makedirs(output_dir, exist_ok=True)
    timestamp = int(time.time())
    fname = f"{timestamp}_{os.path.basename(model_path) or 'model'}.json"
    output_path = os.path.join(output_dir, fname)

    # Simulate scores
    scores = {}
    for cat in test_categories:
        scores[cat] = round(random.uniform(0.3, 0.9), 3)

    result = {
        "model": model_path,
        "categories": test_categories,
        "scores": scores,
        "backend": backend,
        "num_gpus": num_gpus,
        "gpu_memory_utilization": gpu_memory_utilization,
        "created_at": timestamp,
    }

    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)

    return output_path


def load_result(path: str) -> Dict[str, Any]:
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)

