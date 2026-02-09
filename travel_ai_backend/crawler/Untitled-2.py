# -*- coding: utf-8 -*-
import json
import os

# 读取原始文件（你刚爬下的 JSON）
RAW_PATH = "travel_ai_backend/data/shenzhen_spots_click.json"   # 修改成你的文件名
OUT_PATH = "clean_shenzhen_spots.json"

with open(RAW_PATH, "r", encoding="utf-8") as f:
    raw = json.load(f)

cleaned = []

for item in raw:
    spot = item.get("travelAttractions", {})
    guides = item.get("travelViewGuideList", [])
    imgs = item.get("travelAttractionsImgList", [])

    name = spot.get("b01001")
    if not name:
        continue  # 没名字就跳过

    entry = {
        "id": spot.get("guid", "").strip("{}"),
        "name": name,
        "category": spot.get("tourType") or spot.get("b01004"),
        "address": spot.get("b01035"),
        "phone": spot.get("b01020"),
        "description": spot.get("voiceword") or spot.get("b01005"),
        "longitude": spot.get("longitude"),
        "latitude": spot.get("latitude"),
        "image_urls": [
            "https://www.shenzhentour.com" + img.get("b06002img")
            for img in imgs if img.get("b06002img")
        ],
        "guides": [
            {
                "title": g.get("title"),
                "summary": g.get("comment_"),
                "image": "https://www.shenzhentour.com" + g.get("imageUrl", "")
                if g.get("imageUrl") else None
            }
            for g in guides
        ],
    }

    # 拼接“统一问答文本”用于训练或索引
    desc_parts = [
        f"【景点名称】{entry['name']}",
        f"【类别】{entry['category'] or '未知'}",
        f"【地址】{entry['address'] or '暂无'}",
        f"【联系电话】{entry['phone'] or '暂无'}",
        f"【简介】{entry['description'] or '暂无介绍'}"
    ]
    if entry["guides"]:
        desc_parts.append("【相关新闻】" + "；".join([g['title'] for g in entry["guides"] if g.get("title")]))

    entry["text_for_model"] = "\n".join(desc_parts)

    cleaned.append(entry)

# 保存
os.makedirs("data", exist_ok=True)
with open(OUT_PATH, "w", encoding="utf-8") as f:
    json.dump(cleaned, f, ensure_ascii=False, indent=2)

print(f"✅ 清洗完成，共 {len(cleaned)} 条")
print(f"💾 已保存至 {os.path.abspath(OUT_PATH)}")
print("示例：", json.dumps(cleaned[0], ensure_ascii=False, indent=2)[:500])
