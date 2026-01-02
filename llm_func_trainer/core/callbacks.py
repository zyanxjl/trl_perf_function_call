try:
    from transformers import TrainerCallback
except ImportError:
    TrainerCallback = object

import asyncio
from typing import Dict, Any

# Global queue for streaming logs
# Key: job_id, Value: asyncio.Queue
log_queues: Dict[str, asyncio.Queue] = {}

class StreamLogCallback(TrainerCallback):
    def __init__(self, job_id: str):
        self.job_id = job_id
        if job_id not in log_queues:
            log_queues[job_id] = asyncio.Queue()

    def on_log(self, args, state, control, logs=None, **kwargs):
        if logs:
            # We need to run this async operation in a thread-safe way
            # Since Trainer runs in a thread, and asyncio run loop is in main thread
            # We use run_coroutine_threadsafe if we have access to loop, or simple put_nowait?
            # asyncio.Queue is not thread-safe between different threads if loop is different.
            # But here we are in a simple case. 
            # A better approach for thread -> async communication is loop.call_soon_threadsafe
            
            # For simplicity in Phase 1 mockup:
            # We assume the training thread writes to a simpler queue or we handle it in training service.
            # But let's try to do it right.
            try:
                loop = asyncio.get_running_loop()
            except RuntimeError:
                loop = None
            
            if loop:
                # Same loop (unlikely for sync trainer)
                log_queues[self.job_id].put_nowait(logs)
            else:
                # Different thread. We assume the websocket handler created the queue in the main loop.
                # We need to get the main loop.
                # This is tricky.
                # Simpler alternative: Use a simple thread-safe queue from `queue` module, 
                # and have a background async task bridge it to websocket.
                pass 

# Simplified approach for Phase 1:
# The WebSocket endpoint will poll the `jobs` dictionary in `training_service` for new logs.
# This avoids complex async/thread interop issues for now.

