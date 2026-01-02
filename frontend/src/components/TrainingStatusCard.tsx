import React from "react";
import { TrainingStatus } from "../types";

type Props = {
  jobId?: string;
  status?: TrainingStatus;
};

const colors: Record<TrainingStatus, string> = {
  PENDING: "#fbbf24",
  RUNNING: "#22c55e",
  COMPLETED: "#2563eb",
  FAILED: "#ef4444",
  STOPPED: "#94a3b8",
};

const TrainingStatusCard: React.FC<Props> = ({ jobId, status }) => {
  return (
    <div className="card">
      <h3 className="section-title">训练状态</h3>
      <p className="subtitle">实时查看训练进度</p>
      <div>
        <div className="label">Job ID</div>
        <div>{jobId || "未启动"}</div>
      </div>
      <div style={{ marginTop: 12 }}>
        <div className="label">Status</div>
        <div className="badge" style={{ background: status ? colors[status] : "#e2e8f0", color: "#fff" }}>
          {status || "N/A"}
        </div>
      </div>
    </div>
  );
};

export default TrainingStatusCard;

