import React from "react";
import {
  Radar,
  RadarChart,
  PolarGrid,
  PolarAngleAxis,
  PolarRadiusAxis,
  ResponsiveContainer,
  Tooltip,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Legend,
} from "recharts";
import { EvalResult } from "../types";

type Props = {
  result?: EvalResult | null;
  baselineScores?: Record<string, number>; // 可选：base 模型对比
};

const EvalResultChart: React.FC<Props> = ({ result, baselineScores }) => {
  if (!result) {
    return (
      <div className="card">
        <h3 className="section-title">评测结果</h3>
        <div>尚未获取评测结果</div>
      </div>
    );
  }

  const categories = result.categories;
  const data = categories.map((cat) => ({
    category: cat,
    tuned: result.scores[cat] ?? 0,
    base: baselineScores ? baselineScores[cat] ?? 0 : undefined,
  }));

  return (
    <div className="card">
      <h3 className="section-title">评测结果</h3>
      <p className="subtitle">
        模型: {result.model} | 后端: {result.backend} | GPUs: {result.num_gpus}
      </p>

      <div style={{ width: "100%", height: 260, marginBottom: 12 }}>
        <ResponsiveContainer>
          <RadarChart data={data}>
            <PolarGrid />
            <PolarAngleAxis dataKey="category" />
            <PolarRadiusAxis angle={30} domain={[0, 1]} />
            <Radar name="Tuned" dataKey="tuned" stroke="#2563eb" fill="#2563eb" fillOpacity={0.5} />
            {baselineScores && (
              <Radar name="Base" dataKey="base" stroke="#f97316" fill="#f97316" fillOpacity={0.3} />
            )}
            <Tooltip />
          </RadarChart>
        </ResponsiveContainer>
      </div>

      <div style={{ width: "100%", height: 260 }}>
        <ResponsiveContainer>
          <BarChart data={data}>
            <CartesianGrid strokeDasharray="3 3" />
            <XAxis dataKey="category" />
            <YAxis domain={[0, 1]} />
            <Tooltip />
            <Legend />
            <Bar dataKey="tuned" fill="#2563eb" name="Tuned" />
            {baselineScores && <Bar dataKey="base" fill="#f97316" name="Base" />}
          </BarChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
};

export default EvalResultChart;

