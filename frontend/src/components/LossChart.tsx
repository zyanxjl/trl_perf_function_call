import React from "react";
import { LineChart, Line, XAxis, YAxis, Tooltip, ResponsiveContainer, CartesianGrid } from "recharts";

type LogEntry = {
  step: number;
  loss: number;
};

type Props = {
  data: LogEntry[];
};

const LossChart: React.FC<Props> = ({ data }) => {
  return (
    <div className="card">
      <h3 className="section-title">Loss 曲线</h3>
      <p className="subtitle">来自 WebSocket 的实时数据</p>
      <div style={{ width: "100%", height: 260 }}>
        <ResponsiveContainer>
          <LineChart data={data}>
            <CartesianGrid strokeDasharray="3 3" />
            <XAxis dataKey="step" />
            <YAxis />
            <Tooltip />
            <Line type="monotone" dataKey="loss" stroke="#2563eb" strokeWidth={2} dot={false} />
          </LineChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
};

export default LossChart;

