export type TrainingStatus = "PENDING" | "RUNNING" | "COMPLETED" | "FAILED" | "STOPPED";

export type ChatMessage = {
  role: string;
  content: string;
};

export type EvalStatus = TrainingStatus;

export type EvalResult = {
  model: string;
  categories: string[];
  scores: Record<string, number>;
  backend: string;
  num_gpus: number;
  gpu_memory_utilization: number;
  created_at: number;
};

