from fastapi import APIRouter, HTTPException
from ..schemas import ChatCompletionRequest, ChatCompletionResponse, ChatCompletionResponseChoice, ChatMessage
import time
import uuid
import re

router = APIRouter()

# Mock inference logic for Phase 1
def mock_generate(prompt: str):
    # Simulate processing time
    time.sleep(1)
    
    # Check for simple arithmetic patterns to return tool use
    if "+" in prompt or "plus" in prompt:
        return "<think>User asking for addition. I should use calculate function.</think><tool_call>{'name': 'calculate', 'args': '...'}</tool_call>The answer is ..."
    
    return "<think>Standard greeting.</think>Hello! How can I help you with function calling today?"

@router.post("/chat/completions", response_model=ChatCompletionResponse)
async def chat_completions(request: ChatCompletionRequest):
    # Extract prompt (simple concatenation for mock)
    prompt = "\n".join([msg.content for msg in request.messages])
    
    # Generate
    raw_response = mock_generate(prompt)
    
    # Parse <think> content
    thinking_process = None
    content = raw_response
    
    think_match = re.search(r"<think>(.*?)</think>", raw_response, re.DOTALL)
    if think_match:
        thinking_process = think_match.group(1).strip()
        # Remove think tag from content for display
        content = raw_response.replace(think_match.group(0), "").strip()
    
    choice = ChatCompletionResponseChoice(
        index=0,
        message=ChatMessage(role="assistant", content=content),
        finish_reason="stop",
        thinking_process=thinking_process
    )
    
    return ChatCompletionResponse(
        id=str(uuid.uuid4()),
        created=int(time.time()),
        model=request.model or "gemma-2-2b-it",
        choices=[choice]
    )

