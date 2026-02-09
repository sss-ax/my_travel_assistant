# -*- coding: utf-8 -*-
import requests
import json

API_KEY = "sk-762848248113405dab3e097e135582c9"  # 你的 DashScope Key
MODEL = "qwen1.5-7b-chat-ft-202511012019-a261"   # 你的微调模型 ID
URL = "https://dashscope.aliyuncs.com/api/v1/services/aigc/text-generation/generation"

# 要测试的问题
question = "青青世界是什么类别的景点？"

payload = {
    "model": MODEL,
    "input": {
        "messages": [
            {"role": "system", "content": "你是一名深圳旅游助手，请用中文回答问题。"},
            {"role": "user", "content": question}
        ]
    }
}

headers = {
    "Authorization": f"Bearer {API_KEY}",
    "Content-Type": "application/json"
}

print("🚀 正在调用模型：", MODEL)
resp = requests.post(URL, headers=headers, data=json.dumps(payload))
print("状态码：", resp.status_code)
print("原始返回：", resp.text)

try:
    data = resp.json()
    # 提取回答（根据不同返回结构尝试解析）
    answer = (
        data.get("output", {}).get("choices", [{}])[0]
        .get("message", {})
        .get("content", None)
        or data.get("output", {}).get("text", None)
    )
    print("\n💬 模型回答：", answer)
except Exception as e:
    print("⚠️ 解析返回出错：", e)
