import React, { useEffect, useRef, useState } from "react";

type LogEntry = { step?: number; loss?: number; status?: string; [k: string]: any };

type Props = {
  jobId?: string;
  onLog: (log: LogEntry) => void;
};

const LiveLogs: React.FC<Props> = ({ jobId, onLog }) => {
  const [connected, setConnected] = useState(false);
  const wsRef = useRef<WebSocket | null>(null);

  useEffect(() => {
    if (!jobId) return;
    const ws = new WebSocket(`ws://127.0.0.1:8000/api/train/ws/logs/${jobId}`);
    wsRef.current = ws;
    ws.onopen = () => setConnected(true);
    ws.onmessage = (event) => {
      try {
        const data = JSON.parse(event.data);
        onLog(data);
      } catch {
        // ignore parse errors
      }
    };
    ws.onclose = () => setConnected(false);
    return () => ws.close();
  }, [jobId, onLog]);

  return (
    <div style={{ fontSize: 12, color: connected ? "#16a34a" : "#ef4444" }}>
      {connected ? "WebSocket已连接" : "WebSocket未连接"}
    </div>
  );
};

export default LiveLogs;

