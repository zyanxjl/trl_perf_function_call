from fastapi import APIRouter
from ..schemas import SystemMetrics
import psutil
try:
    import torch
except ImportError:
    torch = None

router = APIRouter()

@router.get("/metrics", response_model=SystemMetrics)
async def get_system_metrics():
    # CPU
    cpu_usage = psutil.cpu_percent(interval=None)
    
    # RAM
    ram = psutil.virtual_memory()
    ram_usage_gb = ram.used / (1024 ** 3)
    ram_total_gb = ram.total / (1024 ** 3)
    
    # GPU (Mock if no torch or no cuda)
    gpu_usage_mb = 0.0
    gpu_total_mb = 0.0
    gpu_utilization = 0.0
    
    if torch and torch.cuda.is_available():
        try:
            device = torch.cuda.current_device()
            gpu_usage_mb = torch.cuda.memory_allocated(device) / (1024 ** 2)
            gpu_total_mb = torch.cuda.get_device_properties(device).total_memory / (1024 ** 2)
            # Utilization is harder to get without pynvml, we'll leave 0 or simulate
        except Exception:
            pass
            
    return SystemMetrics(
        cpu_usage=cpu_usage,
        ram_usage_gb=round(ram_usage_gb, 2),
        ram_total_gb=round(ram_total_gb, 2),
        gpu_usage_mb=round(gpu_usage_mb, 2),
        gpu_total_mb=round(gpu_total_mb, 2),
        gpu_utilization=gpu_utilization
    )

