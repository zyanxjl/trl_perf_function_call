try:
    from trl import SFTTrainer, SFTConfig
except ImportError:
    SFTTrainer = object
    SFTConfig = object

from typing import Optional
from .model import ModelManager
from .data import FunctionCallDataProcessor
from ..utils.logger import logger

class FuncCallTrainer:
    def __init__(self, 
                 model_manager: ModelManager, 
                 data_processor: FunctionCallDataProcessor, 
                 training_args: Optional[SFTConfig] = None,
                 train_dataset = None,
                 eval_dataset = None):
        self.model_manager = model_manager
        self.data_processor = data_processor
        self.training_args = training_args
        self.train_dataset = train_dataset
        self.eval_dataset = eval_dataset
        self.trainer = None

    def build_trainer(self):
        logger.info("Building SFT Trainer...")
        if not self.model_manager.model:
            logger.warning("Model is not loaded in ModelManager. Trainer might fail.")
            
        self.trainer = SFTTrainer(
            model=self.model_manager.model,
            args=self.training_args,
            train_dataset=self.train_dataset,
            eval_dataset=self.eval_dataset,
            tokenizer=self.model_manager.config.model_name, # or passed tokenizer object
            peft_config=None, # Should get from model_manager
        )
        return self.trainer

