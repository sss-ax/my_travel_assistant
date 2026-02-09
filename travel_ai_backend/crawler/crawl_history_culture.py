import requests, json, time, random
from bs4 import BeautifulSoup
from tqdm import tqdm


# ===============================
# 🏙️ 深圳著名景点列表
# ===============================
SPOTS = ["南头古城", "世界之窗", "欢乐谷", "锦绣中华", "深圳湾公园", "东部华侨城"]

def get_baike_info(name):
    """从百度百科爬取景点的简介与历史文化信息"""
    url = f"https://baike.baidu.com/item/{name}"
    headers = {"User-Agent": "Mozilla/5.0"}
    res = requests.get(url, headers=headers)
    res.encoding = "utf-8"
    soup = BeautifulSoup(res.text, "html.parser")

    # 简介
    summary = soup.find("div", class_="lemma-summary")
    summary = summary.text.strip().replace("\n", "") if summary else ""

    # 包含“历史”“文化”等关键词的段落
    paragraphs = [p.text.strip() for p in soup.find_all("p") if "历史" in p.text or "文化" in p.text]
    history_text = " ".join(paragraphs[:3])  # 取前三段，防止太长

    return {
        "name": name,
        "summary": summary or "暂无简介",
        "history_culture": history_text or "暂无详细信息"
    }

data = []
for spot in tqdm(SPOTS, desc="爬取历史文化信息"):
    try:
        data.append(get_baike_info(spot))
        time.sleep(random.uniform(1, 2))  # 防止访问太频繁
    except Exception as e:
        print(f"❌ {spot} 爬取失败: {e}")

# 保存文件到 data 文件夹
import os
os.makedirs("../data", exist_ok=True)
output_path = "../data/history_culture.json"
with open(output_path, "w", encoding="utf-8") as f:
    json.dump(data, f, ensure_ascii=False, indent=2)

print(f"\n✅ 爬取完成，共 {len(data)} 个景点。文件已保存至：{output_path}")
