from enum import Enum
try:
    from transformers import AutoTokenizer, AutoModelForCausalLM
except ImportError:
    # Handle the case where transformers is not installed for connectivity check
    AutoTokenizer = None
    AutoModelForCausalLM = None

import torch
from typing import List, Optional, Dict
from .config import config
from ..utils.logger import logger

class ChatmlSpecialTokens(str, Enum):
    tools_start   = "<tools>"
    tools_end     = "</tools>"
    think_start   = "<think>"
    think_end     = "</think>"
    call_start    = "<tool_call>"
    call_end      = "</tool_call>"
    resp_start    = "<tool_response>"
    resp_end      = "</tool_response>"
    turn_start    = "<start_of_turn>"
    turn_end      = "</end_of_turn>"
    pad_token     = "<pad>"
    eos_token     = "<eos>"

    @classmethod
    def list(cls):
        return [t.value for t in cls]

class TokenizerManager:
    def __init__(self, model_name: str = config.model_name, base_model_path: str = None, tokenizer_obj = None):
        """
        :param tokenizer_obj: Optional pre-loaded tokenizer object (useful for testing/mocking)
        """
        self.model_name = model_name
        self.base_model_path = base_model_path or model_name
        
        if tokenizer_obj:
            self.tokenizer = tokenizer_obj
        else:
            self.tokenizer = self._load_tokenizer()
            
        self._register_special_tokens()
        self._setup_chat_template()

    def _load_tokenizer(self):
        if AutoTokenizer is None:
            raise ImportError("transformers library is not installed.")
            
        logger.info(f"Loading tokenizer from {self.base_model_path}")
        try:
            tokenizer = AutoTokenizer.from_pretrained(
                self.base_model_path,
                padding_side="right",
                trust_remote_code=True
            )
            return tokenizer
        except Exception as e:
            logger.error(f"Failed to load tokenizer: {e}")
            raise

    def _register_special_tokens(self):
        """
        Register special tokens for Function Calling and Thinking.
        """
        special_tokens_list = ChatmlSpecialTokens.list()
        
        # We use additional_special_tokens for our custom tags
        # Note: Some models might already have pad/eos set, but we ensure our constants are respected if needed
        special_tokens_dict = {
            "additional_special_tokens": special_tokens_list
        }
        
        # Only add pad/eos if they are not already set or we want to force them
        # Typically we just add the XML tags
        
        num_added = self.tokenizer.add_special_tokens(special_tokens_dict)
        logger.info(f"Added {num_added} special tokens to tokenizer.")

    def _setup_chat_template(self):
        """
        Apply the specific Jinja2 template for Gemma-2 with thinking and function calling support.
        """
        # Template from the notebook
        gemma_jinja = """{{ bos_token }}
{% for message in messages %}
<start_of_turn>{{ message.role }}

{{ message.content }}

<end_of_turn>
<eos>

{% endfor %}
{% if add_generation_prompt %}
<start_of_turn>model

{% endif %}"""
        self.tokenizer.chat_template = gemma_jinja
        logger.info("Chat template applied.")

    def apply_chat_template(self, messages: list, tokenize: bool = False, add_generation_prompt: bool = False):
        return self.tokenizer.apply_chat_template(
            messages, 
            tokenize=tokenize, 
            add_generation_prompt=add_generation_prompt
        )
    
    def get_tokenizer(self):
        return self.tokenizer

class ModelManager:
    """
    Task 0.4: Model Loading & LoRA Configuration Manager
    """
    def __init__(self, config):
        self.config = config
        self.model = None
        
    def load_base_model(self):
        # Placeholder for actual loading logic
        logger.info(f"Loading base model: {self.config.model_name}")
        # In real implementation:
        # self.model = AutoModelForCausalLM.from_pretrained(...)
        pass
        
    def get_lora_config(self, target_modules: List[str] = None, rank: int = None, alpha: int = None):
        if not target_modules:
            target_modules = self.config.target_modules
        rank = rank or self.config.lora_rank
        alpha = alpha or self.config.lora_alpha
        
        # import PEFT here to avoid dependency if just checking config
        from peft import LoraConfig, TaskType
        
        return LoraConfig(
            r=rank,
            lora_alpha=alpha,
            lora_dropout=self.config.lora_dropout,
            target_modules=target_modules,
            task_type=TaskType.CAUSAL_LM
        )

