import React, { useCallback, useEffect, useState } from "react";
import TrainingConfigForm from "./components/TrainingConfigForm";
import TrainingStatusCard from "./components/TrainingStatusCard";
import LossChart from "./components/LossChart";
import LogTerminal from "./components/LogTerminal";
import ChatInterface from "./components/ChatInterface";
import ResourceWidget from "./components/ResourceWidget";
import LiveLogs from "./components/LiveLogs";
import EvalControl from "./components/EvalControl";
import EvalResultChart from "./components/EvalResultChart";
import { getTrainingStatus } from "./services/api";
import { TrainingStatus, EvalResult } from "./types";

type LogEntry = { step?: number; loss?: number; status?: string; [k: string]: any };

const App: React.FC = () => {
  const [jobId, setJobId] = useState<string | undefined>(undefined);
  const [status, setStatus] = useState<TrainingStatus | undefined>(undefined);
  const [logs, setLogs] = useState<LogEntry[]>([]);
  const [evalResult, setEvalResult] = useState<EvalResult | null>(null);

  const handleStarted = (id: string) => {
    setJobId(id);
    setStatus("PENDING");
    setLogs([]);
  };

  const handleLog = useCallback((log: LogEntry) => {
    setLogs((prev) => [...prev, log]);
    if (log.status) {
      setStatus(log.status as TrainingStatus);
    }
  }, []);

  // Poll status as a fallback
  useEffect(() => {
    if (!jobId) return;
    let timer: number;
    const poll = async () => {
      try {
        const res = await getTrainingStatus(jobId);
        setStatus(res.status);
      } catch {
        // ignore
      } finally {
        timer = window.setTimeout(poll, 1500);
      }
    };
    poll();
    return () => clearTimeout(timer);
  }, [jobId]);

  return (
    <div className="container">
      <h1 style={{ marginBottom: 16 }}>LLM-FuncTrainer 前端</h1>
      <div className="grid grid-2">
        <TrainingConfigForm onStarted={handleStarted} />
        <TrainingStatusCard jobId={jobId} status={status} />
      </div>

      <div style={{ marginTop: 16 }} className="grid grid-2">
        <LossChart data={logs.filter((l) => l.step && l.loss) as any} />
        <div className="card">
          <h3 className="section-title">实时日志</h3>
          <LiveLogs jobId={jobId} onLog={handleLog} />
          <LogTerminal logs={logs} />
        </div>
      </div>

      <div style={{ marginTop: 16 }} className="grid grid-2">
        <ChatInterface />
        <ResourceWidget />
      </div>

      <div style={{ marginTop: 16 }} className="grid grid-2">
        <EvalControl onResult={(res) => setEvalResult(res)} />
        <EvalResultChart result={evalResult} />
      </div>
    </div>
  );
};

export default App;

