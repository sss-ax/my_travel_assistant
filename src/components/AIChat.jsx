import { useState } from "react";
import { Input, Button, Spin } from "antd";

export default function AIChat() {
  const [question, setQuestion] = useState("");
  const [answer, setAnswer] = useState("");
  const [loading, setLoading] = useState(false);

  const handleAsk = async () => {
    if (!question.trim()) return;
    setLoading(true);
    setAnswer("");

    try {
      // 向你自己的后端API发请求（后面我们会写）
      const res = await fetch("http://localhost:3001/ask", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ question }),
      });

      const data = await res.json();
      setAnswer(data.answer);
    } catch (err) {
      setAnswer("⚠️ 请求失败，请检查后端连接。");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div style={{ maxWidth: "800px", margin: "0 auto", textAlign: "center" }}>
      <h2 style={{ marginBottom: 20 }}>智能旅游助手 🤖</h2>
      <Input.TextArea
        rows={3}
        placeholder="请输入你的旅游问题（例如：帮我规划深圳两日游）"
        value={question}
        onChange={(e) => setQuestion(e.target.value)}
      />
      <Button
        type="primary"
        onClick={handleAsk}
        style={{ marginTop: 10 }}
        disabled={loading}
      >
        发送
      </Button>
      <div style={{ marginTop: 30, textAlign: "left" }}>
        {loading ? (
          <Spin tip="AI正在思考..." />
        ) : (
          answer && <p style={{ whiteSpace: "pre-wrap" }}>{answer}</p>
        )}
      </div>
    </div>
  );
}
