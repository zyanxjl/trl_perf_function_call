import React, { useState } from "react";
import {
  startEvaluation,
  getEvaluationStatus,
  getEvaluationResult,
  getEvaluationHistory,
} from "../services/api";
import { EvalResult, EvalStatus } from "../types";

type Props = {
  onResult: (res: EvalResult) => void;
};

const defaultCategories = "simple,multiple";

const EvalControl: React.FC<Props> = ({ onResult }) => {
  const [modelPath, setModelPath] = useState("");
  const [categories, setCategories] = useState(defaultCategories);
  const [jobId, setJobId] = useState<string | null>(null);
  const [status, setStatus] = useState<EvalStatus | null>(null);
  const [history, setHistory] = useState<any[]>([]);
  const [isLoading, setIsLoading] = useState(false);

  const startEval = async () => {
    if (!modelPath) return;
    setIsLoading(true);
    try {
      const payload = {
        model_path: modelPath,
        test_categories: categories
          .split(",")
          .map((c) => c.trim())
          .filter(Boolean),
      };
      const res = await startEvaluation(payload);
      setJobId(res.job_id);
      setStatus("PENDING");
      pollStatus(res.job_id);
    } catch (e) {
      console.error(e);
      alert("启动评测失败，请检查后端服务");
    } finally {
      setIsLoading(false);
    }
  };

  const pollStatus = async (id: string) => {
    let attempts = 0;
    const timer = setInterval(async () => {
      attempts += 1;
      try {
        const st = await getEvaluationStatus(id);
        setStatus(st.status);
        if (st.status === "COMPLETED") {
          clearInterval(timer);
          const result = await getEvaluationResult(id);
          onResult(result);
          refreshHistory();
        } else if (["FAILED", "STOPPED"].includes(st.status)) {
          clearInterval(timer);
        }
      } catch (e) {
        console.error(e);
        clearInterval(timer);
      }
      if (attempts > 60) clearInterval(timer);
    }, 1500);
  };

  const refreshHistory = async () => {
    try {
      const res = await getEvaluationHistory();
      setHistory(res || []);
    } catch (e) {
      console.error(e);
    }
  };

  React.useEffect(() => {
    refreshHistory();
  }, []);

  return (
    <div className="card">
      <h3 className="section-title">评测控制</h3>
      <p className="subtitle">填写本地模型路径与分类后启动 BFCL 评测</p>
      <div className="grid grid-2">
        <div>
          <label className="label">模型路径</label>
          <input
            className="input"
            value={modelPath}
            onChange={(e) => setModelPath(e.target.value)}
            placeholder="/root/merged_model/merged_gemma2-2b"
          />
        </div>
        <div>
          <label className="label">评测分类 (逗号分隔)</label>
          <input
            className="input"
            value={categories}
            onChange={(e) => setCategories(e.target.value)}
            placeholder="simple,multiple"
          />
        </div>
      </div>
      <div style={{ marginTop: 12, display: "flex", gap: 8 }}>
        <button className="btn" onClick={startEval} disabled={isLoading}>
          {isLoading ? "启动中..." : "开始评测"}
        </button>
        {jobId && (
          <div className="badge" style={{ background: "#1d4ed8", color: "#fff" }}>
            {status ? `${status} (${jobId})` : jobId}
          </div>
        )}
      </div>
      <div style={{ marginTop: 12 }}>
        <div className="label">历史评测</div>
        <div className="log-box" style={{ minHeight: 80 }}>
          {history.length === 0 && <div>暂无记录</div>}
          {history.map((h) => (
            <div key={h.job_id}>
              {h.job_id} | {h.status} | {h.result_path || "未完成"}
            </div>
          ))}
        </div>
      </div>
    </div>
  );
};

export default EvalControl;

