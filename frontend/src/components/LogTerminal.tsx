import React from "react";

type Props = {
  logs: any[];
};

const LogTerminal: React.FC<Props> = ({ logs }) => {
  return (
    <div className="card">
      <h3 className="section-title">日志流</h3>
      <div className="log-box">
        {logs.length === 0 && <div>等待日志...</div>}
        {logs.map((log, idx) => (
          <div key={idx}>{JSON.stringify(log)}</div>
        ))}
      </div>
    </div>
  );
};

export default LogTerminal;

