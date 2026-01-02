from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from enum import Enum

class TrainingStatus(str, Enum):
    PENDING = "PENDING"
    RUNNING = "RUNNING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"
    STOPPED = "STOPPED"

class TrainingConfig(BaseModel):
    model_name: str = "google/gemma-2-2b-it"
    dataset_path: str
    output_dir: str = ".output"
    learning_rate: float = 5e-5
    num_train_epochs: int = 1
    batch_size: int = 2
    gradient_accumulation_steps: int = 2
    lora_rank: int = 8
    lora_alpha: int = 16
    lora_dropout: float = 0.1
    
class JobResponse(BaseModel):
    job_id: str
    status: TrainingStatus
    message: Optional[str] = None

class ChatMessage(BaseModel):
    role: str
    content: str

class ChatCompletionRequest(BaseModel):
    messages: List[ChatMessage]
    model: Optional[str] = None
    max_tokens: Optional[int] = 512
    temperature: Optional[float] = 0.7
    stream: bool = False

class ChatCompletionResponseChoice(BaseModel):
    index: int
    message: ChatMessage
    finish_reason: Optional[str] = None
    thinking_process: Optional[str] = None # Custom field for thinking content

class ChatCompletionResponse(BaseModel):
    id: str
    object: str = "chat.completion"
    created: int
    model: str
    choices: List[ChatCompletionResponseChoice]

class SystemMetrics(BaseModel):
    cpu_usage: float
    ram_usage_gb: float
    ram_total_gb: float
    gpu_usage_mb: float
    gpu_total_mb: float
    gpu_utilization: float

# Evaluation
class EvaluationConfig(BaseModel):
    model_path: str
    test_categories: List[str] = ["simple", "multiple"]
    backend: str = "hf"
    num_gpus: int = 1
    gpu_memory_utilization: float = 0.8

class EvaluationJobResponse(BaseModel):
    job_id: str
    status: TrainingStatus
    message: Optional[str] = None

class EvaluationResult(BaseModel):
    model: str
    categories: List[str]
    scores: Dict[str, Any]
    backend: str
    num_gpus: int
    gpu_memory_utilization: float
    created_at: int

