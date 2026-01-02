from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .routes import training, inference, system
from .routes import eval

app = FastAPI(
    title="LLM-FuncTrainer API",
    description="Backend API for Function Calling Fine-tuning Platform",
    version="0.1.0"
)

# CORS Configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allow all origins for dev
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include Routers
app.include_router(training.router, prefix="/api/train", tags=["Training"])
app.include_router(inference.router, prefix="/api/chat", tags=["Inference"])
app.include_router(system.router, prefix="/api/system", tags=["System"])
app.include_router(eval.router, prefix="/api/eval", tags=["Evaluation"])

@app.get("/health")
async def health_check():
    return {"status": "ok"}

@app.get("/")
async def root():
    return {"message": "Welcome to LLM-FuncTrainer API"}

