import React, { useEffect, useState } from "react";
import { fetchSystemMetrics } from "../services/api";

type Metrics = {
  cpu_usage: number;
  ram_usage_gb: number;
  ram_total_gb: number;
  gpu_usage_mb: number;
  gpu_total_mb: number;
  gpu_utilization: number;
};

const ResourceWidget: React.FC = () => {
  const [metrics, setMetrics] = useState<Metrics | null>(null);

  useEffect(() => {
    let timer: number;
    const poll = async () => {
      try {
        const res = await fetchSystemMetrics();
        setMetrics(res);
      } catch (e) {
        console.error(e);
      } finally {
        timer = window.setTimeout(poll, 2000);
      }
    };
    poll();
    return () => clearTimeout(timer);
  }, []);

  return (
    <div className="card">
      <h3 className="section-title">系统资源</h3>
      {metrics ? (
        <div>
          <div>CPU: {metrics.cpu_usage.toFixed(1)}%</div>
          <div>
            RAM: {metrics.ram_usage_gb}/{metrics.ram_total_gb} GB
          </div>
          <div>
            GPU Mem: {metrics.gpu_usage_mb}/{metrics.gpu_total_mb} MB
          </div>
          <div>GPU Util: {metrics.gpu_utilization}%</div>
        </div>
      ) : (
        <div>加载中...</div>
      )}
    </div>
  );
};

export default ResourceWidget;

