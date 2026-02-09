# -*- coding: utf-8 -*-
import json
import random
import os

# 输入输出路径
SOURCE_FILE = "clean_shenzhen_spots.json"   # 你清洗过的JSON文件
OUT_FILE = "train_data.jsonl"
os.makedirs("data", exist_ok=True)

# 读取数据
with open(SOURCE_FILE, "r", encoding="utf-8") as f:
    data = json.load(f)

samples = []

# 定义问题模板
TEMPLATES = {
    "description": [
        "请介绍一下“{name}”这个景点。",
        "帮我详细介绍一下{name}。",
        "说说{name}有什么特色？",
        "{name}值得去玩吗？请介绍一下。"
    ],
    "address": [
        "{name}在哪里？",
        "{name}的地址是哪里？",
        "怎么去{name}？",
        "请告诉我{name}的具体位置。"
    ],
    "category": [
        "{name}属于哪种类型的景点？",
        "{name}是自然景点还是人文景点？",
        "请说明{name}的景点类别。"
    ],
    "phone": [
        "{name}的联系电话是多少？",
        "我要去{name}，联系电话是什么？",
        "请告诉我{name}的咨询电话。"
    ]
}

for spot in data:
    name = spot.get("name")
    desc = spot.get("description", "").strip()
    addr = spot.get("address", "")
    phone = spot.get("phone", "")
    category = spot.get("category", "")
    news_titles = [g["title"] for g in spot.get("guides", []) if g.get("title")]

    # 生成描述类样本
    if desc:
        for q in random.sample(TEMPLATES["description"], 2):
            samples.append({
                "instruction": q.format(name=name),
                "input": "",
                "output": desc
            })

    # 地址
    if addr:
        for q in random.sample(TEMPLATES["address"], 2):
            samples.append({
                "instruction": q.format(name=name),
                "input": "",
                "output": f"{name}位于{addr}。"
            })

    # 联系电话
    if phone:
        for q in random.sample(TEMPLATES["phone"], 1):
            samples.append({
                "instruction": q.format(name=name),
                "input": "",
                "output": f"{name}的联系电话是：{phone}。"
            })

    # 景点类别
    if category:
        for q in random.sample(TEMPLATES["category"], 1):
            samples.append({
                "instruction": q.format(name=name),
                "input": "",
                "output": f"{name}属于{category}类景点。"
            })

    # 如果有相关新闻，也生成Q&A
    if news_titles:
        news_summary = "；".join(news_titles[:3])
        samples.append({
            "instruction": f"最近{name}有哪些相关的旅游新闻？",
            "input": "",
            "output": f"关于{name}的近期新闻包括：{news_summary}。"
        })

# 写入文件
with open(os.path.join("data", OUT_FILE), "w", encoding="utf-8") as f:
    for s in samples:
        f.write(json.dumps(s, ensure_ascii=False) + "\n")

print(f"✅ 已生成训练数据 {len(samples)} 条样本")
print(f"💾 保存路径：data/{OUT_FILE}")
