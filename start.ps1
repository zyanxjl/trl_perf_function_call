$ErrorActionPreference = "Continue"

Write-Host "[1/3] 后端依赖安装（如需）"
if (Test-Path "requirements.txt") {
    pip install -r requirements.txt
}

Write-Host "[2/3] 启动后端 uvicorn （新窗口请手动）"
if (Get-Command uvicorn -ErrorAction SilentlyContinue) {
    Start-Process -NoNewWindow -PassThru python -ArgumentList "-m uvicorn llm_func_trainer.api.main:app --host 127.0.0.1 --port 8000 --reload"
} else {
    Write-Host "未找到 uvicorn，请先安装：pip install uvicorn"
}

Write-Host "[3/3] 启动前端（开发模式）"
if (Test-Path "frontend") {
    Set-Location frontend
    npm install
    npm run dev
} else {
    Write-Host "未找到 frontend 目录，跳过前端启动"
}

