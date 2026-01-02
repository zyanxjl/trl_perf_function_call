# LLM-FuncTrainer

大模型函数调用（Function Calling）+ 思维链（Thinking）微调与评估示例工程。包含：
- 核心引擎：自定义掩码策略（只训练 `<think>` 与 `<tool_call>`，屏蔽 `<tool_response>`）。
- 后端 API：FastAPI 提供训练、推理、评测接口，WebSocket 推送实时日志。
- 前端 UI：React/Vite，支持训练配置、实时 Loss 曲线、思维链可视化聊天、评测结果展示。

## 功能速览
- **训练实验室**：启动/停止训练，实时查看 Loss 日志（WS）。
- **推理演练场**：聊天界面可展开 `<think>`，查看模型“内心独白”。
- **评测集成**：提供评测入口（当前为 Mock 结果，可替换 BFCL/Gorilla），支持结果对比展示。
- **系统监控**：轮询 CPU/RAM/GPU（如可用）资源占用。

## 目录结构（关键部分）
```
llm_func_trainer/
  core/        # Phase 0: 配置、模型管理、数据处理（掩码策略）、Trainer 封装
  api/         # Phase 1: FastAPI 路由与服务（训练/推理/评测/系统）
  eval/        # Phase 3: 评测入口封装（当前 Mock，可替换为 BFCL）
frontend/      # Phase 2: React/Vite 前端
start.sh       # 一键启动脚本（Linux/macOS）
start.ps1      # 一键启动脚本（Windows）
```

## 快速开始（开发模式）
### 后端
```bash
pip install -r requirements.txt   # 如需
uvicorn llm_func_trainer.api.main:app --host 127.0.0.1 --port 8000 --reload
# 健康检查: http://127.0.0.1:8000/health
```

### 前端
```bash
cd frontend
npm install
npm run dev        # 默认 http://127.0.0.1:5173
```
> Vite 已配置代理，将 `/api`、`/ws` 指向 `http://127.0.0.1:8000`。

### 一键脚本
- Linux/macOS: `bash start.sh`
- Windows: `powershell -ExecutionPolicy Bypass -File start.ps1`

## 核心设计要点
- **掩码策略（关键）**：`core/data.py`
  - Loss 仅计算 `<think>`、`<tool_call>` 及最终回复；`<tool_response>` 全部设为 `-100`。
  - 避免模型死记外部工具返回，专注“思考+调用”能力。
- **训练/日志**：`api/services/training_service.py` 线程后台执行；`/api/train/ws/logs/{job_id}` 推送实时日志。
- **推理**：`/api/chat/completions`（Mock），前端可展开显示思维链。
- **评测**：`/api/eval/*`（当前 Mock 随机分数，位于 `eval/runner.py`，可替换为真实 BFCL 调用）。

## 前端页面
- 训练配置与状态卡片
- 实时 Loss 曲线 + 日志终端
- 聊天演练场（思维链折叠/展开，支持 Markdown）
- 评测控制与结果图表（雷达/柱状图，对比可扩展）
- 系统资源小部件

## 评测（替换为真实 BFCL 的指引）
1) 将 `llm_func_trainer/eval/runner.py` 中的 Mock 替换为 gorilla/bfcl 脚本调用，写入标准 JSON 结果：
   ```json
   {
     "model": "...",
     "categories": ["simple", ...],
     "scores": {"simple": 0.8, ...},
     "backend": "vllm",
     "num_gpus": 1,
     "gpu_memory_utilization": 0.9,
     "created_at": 1710000000
   }
   ```
2) 前端无需改动，结果将自动展示。

## 最小验证流程（无 GPU / Mock 环境）
1) 启动后端 + 前端。
2) 训练：提交任意 dataset_path（后端当前为模拟循环），观察 WS 日志与 Loss 曲线。
3) 推理：在聊天框输入“计算 1+1”，查看回复及思维链折叠。
4) 评测：在评测控制输入模型路径（随意字符串），启动评测，待完成后查看图表。

## 注意事项
- 真实训练需具备对应模型、显存与依赖（如 transformers、trl、peft、bitsandbytes 等）。
- Windows 终端的 `curl` 可能受执行策略影响，可用 `python -c "import requests; print(requests.get('http://127.0.0.1:8000/health').json())"` 代替。
- WebSocket 地址在前端硬编码为 `ws://127.0.0.1:8000`，跨机部署请相应调整。

## 许可证
本项目为示例用途，未附加特定开源许可证。请在使用前确认所依赖模型与数据集的许可条款。***

