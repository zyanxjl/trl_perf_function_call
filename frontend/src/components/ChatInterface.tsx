import React, { useState } from "react";
import MessageBubble from "./MessageBubble";
import { chatCompletions } from "../services/api";
import { ChatMessage } from "../types";

type ChatRecord = ChatMessage & { thinking?: string | null };

const ChatInterface: React.FC = () => {
  const [messages, setMessages] = useState<ChatRecord[]>([]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);

  const sendMessage = async () => {
    if (!input.trim()) return;
    const userMsg: ChatRecord = { role: "user", content: input };
    setMessages((prev) => [...prev, userMsg]);
    setInput("");
    setLoading(true);
    try {
      const res = await chatCompletions({
        messages: [...messages, userMsg],
      });
      const choice = res.choices?.[0];
      const assistantMsg: ChatRecord = {
        role: "assistant",
        content: choice?.message?.content || "",
        thinking: choice?.thinking_process || null,
      };
      setMessages((prev) => [...prev, assistantMsg]);
    } catch (e) {
      console.error(e);
      alert("推理失败，请检查后端服务");
    } finally {
      setLoading(false);
    }
  };

  const handleKey = (e: React.KeyboardEvent<HTMLTextAreaElement>) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      sendMessage();
    }
  };

  return (
    <div className="card">
      <h3 className="section-title">推理演练场</h3>
      <p className="subtitle">支持显示模型思考链（Thinking）</p>
      <div className="chat-area">
        {messages.map((m, idx) => (
          <MessageBubble key={idx} role={m.role as any} content={m.content} thinking={m.thinking} />
        ))}
      </div>
      <div style={{ marginTop: 12 }}>
        <label className="label">输入</label>
        <textarea
          className="input"
          rows={3}
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyDown={handleKey}
          placeholder="例如：计算 1+1"
        />
      </div>
      <div style={{ marginTop: 8 }}>
        <button className="btn" onClick={sendMessage} disabled={loading}>
          {loading ? "生成中..." : "发送"}
        </button>
      </div>
    </div>
  );
};

export default ChatInterface;

