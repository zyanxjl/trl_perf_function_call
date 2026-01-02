import React, { useState } from "react";
import ReactMarkdown from "react-markdown";

type Props = {
  role: "user" | "assistant";
  content: string;
  thinking?: string | null;
};

const MessageBubble: React.FC<Props> = ({ role, content, thinking }) => {
  const [open, setOpen] = useState(false);
  return (
    <div className={`bubble ${role === "user" ? "user" : ""}`}>
      <div style={{ fontWeight: 700, marginBottom: 4 }}>
        {role === "user" ? "User" : "Assistant"}
      </div>
      <ReactMarkdown>{content}</ReactMarkdown>
      {thinking && (
        <div className="accordion">
          <div
            style={{ cursor: "pointer", fontWeight: 600 }}
            onClick={() => setOpen((p) => !p)}
          >
            {open ? "隐藏思考过程 ▲" : "显示思考过程 ▼"}
          </div>
          {open && <pre style={{ whiteSpace: "pre-wrap" }}>{thinking}</pre>}
        </div>
      )}
    </div>
  );
};

export default MessageBubble;

