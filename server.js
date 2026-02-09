import express from "express";
import cors from "cors";
import bodyParser from "body-parser";
import fetch from "node-fetch";

const app = express();
app.use(cors());
app.use(bodyParser.json());

const DASH_SCOPE_API_KEY = "sk-762848248113405dab3e097e135582c9";
const MODEL_ID = "qwen1.5-7b-chat-ft-202511012158-2639";

app.post("/ask", async (req, res) => {
  console.log("✅ 收到前端请求：", req.body);

  const { question } = req.body;
  if (!question) {
    return res.status(400).json({ error: "缺少问题内容" });
  }

  try {
    const response = await fetch(
      "https://dashscope.aliyuncs.com/api/v1/services/aigc/text-generation/generation",
      {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          "Authorization": `Bearer ${DASH_SCOPE_API_KEY}`,
        },
        body: JSON.stringify({
          model: MODEL_ID,
          input: {
            messages: [
              {
                role: "system",
                content: "你是一名深圳旅游规划助手，请用中文回答问题。",
              },
              {
                role: "user",
                content: question,
              },
            ],
          },
        }),
      }
    );

    const data = await response.json();
    console.log("🤖 通义千问返回：", JSON.stringify(data, null, 2));

    // ✅ 修复返回内容提取逻辑
    let answer = "⚠️ 模型没有返回内容，请检查参数。";
    try {
      if (data?.output?.choices?.[0]?.message?.content) {
        answer = data.output.choices[0].message.content;
      } else if (data?.output?.text) {
        answer = data.output.text;
      } else if (data?.output?.choices?.[0]?.content) {
        answer = data.output.choices[0].content;
      }
    } catch (e) {
      console.error("解析返回内容出错：", e);
    }

    res.json({ answer });
  } catch (error) {
    console.error("❌ 通义千问请求错误：", error);
    res.status(500).json({ error: "请求通义千问失败" });
  }
});

app.listen(3001, () =>
  console.log("✅ 智能旅游助手服务器已启动：http://localhost:3001")
);

