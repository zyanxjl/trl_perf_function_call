import unittest
from unittest.mock import MagicMock, patch
import sys
import os

# Mock modules BEFORE importing project modules
sys.modules['torch'] = MagicMock()
sys.modules['transformers'] = MagicMock()
sys.modules['peft'] = MagicMock()
sys.modules['trl'] = MagicMock()

# Add project root
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

# Now import project modules
from llm_func_trainer.core.data import FunctionCallDataProcessor
from llm_func_trainer.core.model import TokenizerManager, ChatmlSpecialTokens

class TestPhase0(unittest.TestCase):
    def setUp(self):
        # Mock Tokenizer
        self.mock_tokenizer = MagicMock()
        self.mock_tokenizer.add_special_tokens.return_value = 0
        self.mock_tokenizer.apply_chat_template.return_value = "MOCK_CHAT_TEMPLATE_OUTPUT"
        
        # Mock encoding: simple mapping for testing
        self.token_map = {
            "<think>": [1001],
            "</think>": [1002],
            "<tool_call>": [2001],
            "</tool_call>": [2002],
            "<tool_response>": [3001],
            "</tool_response>": [3002],
            "<start_of_turn>model": [5001], 
            "</end_of_turn>": [5002],
        }
        
        def mock_call(text, **kwargs):
            if text == "<think>": return {"input_ids": [1001]}
            if text == "<tool_call>": return {"input_ids": [2001]}
            if text == "<tool_response>": return {"input_ids": [3001]}
            if text == "</tool_response>": return {"input_ids": [3002]}
            if text == "</end_of_turn>": return {"input_ids": [5002]}
            if text == "<start_of_turn>model": return {"input_ids": [5001]}
            return {"input_ids": [0] * 10, "attention_mask": [1] * 10}

        self.mock_tokenizer.side_effect = mock_call
        self.mock_tokenizer.__call__ = MagicMock(side_effect=mock_call)
        
        self.processor = FunctionCallDataProcessor(self.mock_tokenizer, max_seq_length=128)
        
    def test_processor_logic(self):
        # Inject the IDs directly
        self.processor.THINK = [1001]
        self.processor.TCALL = [2001]
        self.processor.RESP = [3001]
        self.processor.ERESP = [3002]
        self.processor.TURN = [5002]
        self.processor.MODELT = [5001]
        
        # Construct synthetic input_ids
        input_ids = [99]*5 + [5001, 1001, 7, 8, 2001, 10, 11, 3001, 13, 14, 3002, 5002]
        attention_mask = [1] * len(input_ids)
        
        # Mock tokenizer return
        self.mock_tokenizer.side_effect = None  # Clear side_effect to use return_value
        self.mock_tokenizer.return_value = {
            "input_ids": input_ids,
            "attention_mask": attention_mask
        }
        
        result = self.processor.process_sample({"text": "raw text"})
        labels = result['labels']
        
        print(f"Input IDs: {input_ids}")
        print(f"Labels:    {labels}")
        
        # Check User Part
        for i in range(5):
            self.assertEqual(labels[i], -100)
            
        # Check Model Start (masked if using THINK priority)
        self.assertEqual(labels[5], -100)
        
        # Check Unmasked Region (Think -> Content)
        self.assertEqual(labels[6], 1001)
        self.assertEqual(labels[11], 11)
        
        # Check Masked Tool Response
        for i in range(12, 16):
            self.assertEqual(labels[i], -100)
            
        # Check End Turn (Unmasked)
        self.assertEqual(labels[16], 5002)
        
        print("Verification passed!")

if __name__ == '__main__':
    unittest.main()
