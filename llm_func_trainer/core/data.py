import torch
from typing import Dict, List, Any
from .model import ChatmlSpecialTokens
from ..utils.logger import logger

class FunctionCallDataProcessor:
    def __init__(self, tokenizer, max_seq_length: int = 1024):
        self.tokenizer = tokenizer
        self.max_seq_length = max_seq_length
        
        # Pre-calculate special token IDs
        # We need to handle potential single-token or multi-token representations depending on tokenizer
        # But for logic simplicity, we assume they are added as special tokens and thus single IDs if properly tokenized
        # However, to be robust like the notebook, we use tokenizer() to get IDs.
        
        self.THINK = self._get_token_ids(ChatmlSpecialTokens.think_start.value)
        self.TCALL = self._get_token_ids(ChatmlSpecialTokens.call_start.value)
        self.RESP  = self._get_token_ids(ChatmlSpecialTokens.resp_start.value)
        self.ERESP = self._get_token_ids(ChatmlSpecialTokens.resp_end.value)
        self.TURN  = self._get_token_ids(ChatmlSpecialTokens.turn_end.value)
        self.MODELT= self._get_token_ids("<start_of_turn>model") # This might need adjustment based on template

    def _get_token_ids(self, text: str) -> List[int]:
        """
        Helper to get token IDs for a string, excluding special tokens added by default like bos/eos if possible
        """
        # add_special_tokens=False is important
        return self.tokenizer(text, add_special_tokens=False)["input_ids"]

    def find_sub_sequence(self, full_ids: List[int], sub_ids: List[int], start: int = 0) -> int:
        """
        Find sub_ids in full_ids starting from index 'start'.
        Returns index of start of match, or -1 if not found.
        """
        L, S = len(full_ids), len(sub_ids)
        if S == 0: return -1
        
        for i in range(start, L - S + 1):
            if full_ids[i:i+S] == sub_ids:
                return i
        return -1

    def process_sample(self, sample: Dict[str, Any]) -> Dict[str, List[int]]:
        """
        Process a single sample: tokenize and apply masking strategy.
        Expected sample has 'text' field (already formatted chat).
        """
        text = sample.get('text', '')
        if not text:
            # Fallback if 'text' is not present but 'messages' is
            if 'messages' in sample:
                text = self.tokenizer.apply_chat_template(sample['messages'], tokenize=False)
            else:
                logger.warning("Sample missing 'text' or 'messages'")
                return {}

        tok = self.tokenizer(
            text,
            truncation=True,
            max_length=self.max_seq_length,
            padding='max_length',
        )
        
        input_ids = tok['input_ids']
        attention_mask = tok['attention_mask']
        seq_len = len(input_ids)
        labels = [-100] * seq_len
        
        # 1. Find the start position for loss calculation (Model turn)
        # Priority: <think> -> <start_of_turn>model
        start_pos = self.find_sub_sequence(input_ids, self.THINK)
        if start_pos < 0:
            start_pos = self.find_sub_sequence(input_ids, self.MODELT)
            
        if start_pos < 0:
            # No model turn found, ignore this sample
            tok['labels'] = labels
            return tok
            
        # 2. Find the end position of the assistant turn
        end_pos = self.find_sub_sequence(input_ids, self.TURN, start_pos)
        if end_pos < 0:
            end_pos = seq_len
        else:
            end_pos += len(self.TURN)
            
        # 3. Copy input_ids to labels for the model's turn (unmasking)
        # We unmask everything from start_pos to end_pos
        for i in range(start_pos, min(end_pos, seq_len)):
            if attention_mask[i]:
                labels[i] = input_ids[i]
                
        # 4. Mask out the <tool_response> ... </tool_response> sections
        # These are external inputs, model shouldn't predict them
        cursor = 0
        while True:
            # Find start of tool response
            r0 = self.find_sub_sequence(input_ids, self.RESP, cursor)
            if r0 < 0:
                break
                
            # Find end of tool response
            r1 = self.find_sub_sequence(input_ids, self.ERESP, r0 + len(self.RESP))
            
            # Determine masking range
            if r1 >= 0:
                block_end = r1 + len(self.ERESP)
            else:
                block_end = seq_len
                
            # Ensure we don't go beyond the current turn (though tool response usually inside turn or separate turn?)
            # In the notebook logic: 
            # "If we found a closing tag, mask up to it. Otherwise mask to end."
            # Also check if we hit end of turn before closing tag?
            # The notebook logic: t1 = find(TURN, block_end). This logic seemed to extend the block end? 
            # Wait, let's look at notebook:
            # "block_end = (r1 + len(ERESP)) if r1>=0 else seq_len"
            # "t1 = find_sub(input_ids, TURN, block_end)" -> This looks for turn end AFTER the tool response?
            # Actually, tool response usually comes from "User" or "Tool" role, not "Model".
            # If the format is:
            # <model> Call </model>
            # <tool> Response </tool>
            # <model> Answer </model>
            # Then we might have multiple model turns. 
            # The simple logic in notebook assumes one main "assistant" response generation which might include thinking and calling.
            # But wait, if Tool Response is in a separate turn (Role: Tool), it shouldn't be inside the range we enabled in step 3?
            # Step 3 enabled from "start_pos" (first model turn) to "end_pos" (first model turn end).
            # If the structure is multi-turn, the notebook logic `process_sample` seems optimized for a specific single-turn or specific format.
            # Let's stick to the notebook's logic for Phase 0 as requested ("Strictly reproduce").
            
            # Masking loop
            for j in range(r0, block_end):
                if j < seq_len:
                    labels[j] = -100
            
            cursor = block_end

        tok['labels'] = labels
        return tok

