import React, { useState } from "react";
import { startTraining } from "../services/api";

type Props = {
  onStarted: (jobId: string) => void;
};

const TrainingConfigForm: React.FC<Props> = ({ onStarted }) => {
  const [datasetPath, setDatasetPath] = useState("");
  const [learningRate, setLearningRate] = useState(5e-5);
  const [numTrainEpochs, setNumTrainEpochs] = useState(1);
  const [batchSize, setBatchSize] = useState(2);
  const [rank, setRank] = useState(8);
  const [alpha, setAlpha] = useState(16);
  const [isSubmitting, setIsSubmitting] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!datasetPath) return;
    setIsSubmitting(true);
    try {
      const payload = {
        dataset_path: datasetPath,
        learning_rate: learningRate,
        num_train_epochs: numTrainEpochs,
        batch_size: batchSize,
        lora_rank: rank,
        lora_alpha: alpha,
      };
      const res = await startTraining(payload);
      onStarted(res.job_id);
    } catch (err) {
      console.error(err);
      alert("启动训练失败，请检查后端是否运行");
    } finally {
      setIsSubmitting(false);
    }
  };

  return (
    <form className="card" onSubmit={handleSubmit}>
      <h3 className="section-title">训练配置</h3>
      <p className="subtitle">填写参数后点击“开始训练”</p>
      <div className="grid grid-2">
        <div>
          <label className="label">数据集路径</label>
          <input
            className="input"
            value={datasetPath}
            onChange={(e) => setDatasetPath(e.target.value)}
            placeholder="/root/data/train.jsonl"
            required
          />
        </div>
        <div>
          <label className="label">Learning Rate</label>
          <input
            className="input"
            type="number"
            step="0.00001"
            value={learningRate}
            onChange={(e) => setLearningRate(Number(e.target.value))}
          />
        </div>
        <div>
          <label className="label">Epochs</label>
          <input
            className="input"
            type="number"
            value={numTrainEpochs}
            onChange={(e) => setNumTrainEpochs(Number(e.target.value))}
          />
        </div>
        <div>
          <label className="label">Batch Size</label>
          <input
            className="input"
            type="number"
            value={batchSize}
            onChange={(e) => setBatchSize(Number(e.target.value))}
          />
        </div>
        <div>
          <label className="label">LoRA Rank</label>
          <input
            className="input"
            type="number"
            value={rank}
            onChange={(e) => setRank(Number(e.target.value))}
          />
        </div>
        <div>
          <label className="label">LoRA Alpha</label>
          <input
            className="input"
            type="number"
            value={alpha}
            onChange={(e) => setAlpha(Number(e.target.value))}
          />
        </div>
      </div>
      <div style={{ marginTop: 12 }}>
        <button className="btn" type="submit" disabled={isSubmitting}>
          {isSubmitting ? "启动中..." : "开始训练"}
        </button>
      </div>
    </form>
  );
};

export default TrainingConfigForm;

