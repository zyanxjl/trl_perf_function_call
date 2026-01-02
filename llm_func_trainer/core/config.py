import os
from dataclasses import dataclass, field
from typing import List, Optional

@dataclass
class ProjectConfig:
    """
    Project Configuration
    """
    # Project Paths
    # Assuming this file is in llm_func_trainer/core/config.py
    project_root: str = field(default_factory=lambda: os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
    output_dir: str = field(default_factory=lambda: os.path.join(os.getcwd(), ".output"))
    model_cache_dir: str = field(default_factory=lambda: os.path.join(os.getcwd(), "models"))
    data_cache_dir: str = field(default_factory=lambda: os.path.join(os.getcwd(), "datas"))
    
    # Model Settings
    model_name: str = "google/gemma-2-2b-it"
    max_seq_length: int = 1024
    
    # Training Settings
    learning_rate: float = 5e-5
    batch_size: int = 2
    gradient_accumulation_steps: int = 2
    num_train_epochs: int = 1
    max_steps: int = 200
    
    # LoRA Settings
    lora_rank: int = 8
    lora_alpha: int = 16
    lora_dropout: float = 0.1
    target_modules: List[str] = field(default_factory=lambda: ["q_proj", "k_proj", "v_proj", "o_proj"])
    
    def __post_init__(self):
        # Ensure directories exist
        try:
            os.makedirs(self.output_dir, exist_ok=True)
            os.makedirs(self.model_cache_dir, exist_ok=True)
            os.makedirs(self.data_cache_dir, exist_ok=True)
        except Exception:
            # Might fail in read-only environments, just ignore for config initialization
            pass

# Global instance
config = ProjectConfig()

