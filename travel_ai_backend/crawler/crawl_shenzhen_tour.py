import requests
from bs4 import BeautifulSoup
import json
import time
import random
import os

# 自动创建 data 文件夹
os.makedirs("../data", exist_ok=True)

BASE_URL = "https://www.shenzhentour.com"

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"
}

def parse_main_page(file_path="scenicRoad.html"):
    """从本地 scenicRoad.html 解析出五个模块及景点链接"""
    with open(file_path, "r", encoding="utf-8") as f:
        html = f.read()
    soup = BeautifulSoup(html, "html.parser")
    
    modules = []
    for module_div in soup.select(".scenicRoadBox"):
        module_name = module_div.select_one(".title").get_text(strip=True)
        scenic_links = module_div.select("a[href*='scenicDetail']")
        scenic_data = []
        for a in scenic_links:
            name = a.get_text(strip=True)
            href = a.get("href")
            full_url = BASE_URL + href if href.startswith("/") else href
            scenic_data.append({"name": name, "url": full_url})
        modules.append({"module": module_name, "scenics": scenic_data})
    return modules


def parse_detail_page(url):
    """访问每个景点详情页，解析景点详情信息"""
    try:
        res = requests.get(url, headers=HEADERS, timeout=10)
        res.encoding = "utf-8"
        soup = BeautifulSoup(res.text, "html.parser")

        def safe_text(selector):
            el = soup.select_one(selector)
            return el.get_text(strip=True) if el else ""

        data = {
            "intro": safe_text(".introBox"),  # 景点简介
            "ticket": safe_text(".ticketBox"),  # 门票信息
            "tips": safe_text(".tipsBox"),  # 出行贴士
            "strategy": safe_text(".strategyBox"),  # 精彩攻略
            "traffic": safe_text(".trafficBox"),  # 交通指南
            "nearby": safe_text(".recommendBox")  # 周边推荐
        }
        print(f"✅ 成功爬取：{url}")
        return data
    except Exception as e:
        print(f"❌ 爬取失败：{url}，原因：{e}")
        return {}


def main():
    modules = parse_main_page()
    all_data = []

    for mod in modules:
        print(f"\n📖 正在爬取模块：{mod['module']}")
        for scenic in mod["scenics"]:
            scenic_info = {"module": mod["module"], "name": scenic["name"], "url": scenic["url"]}
            scenic_info.update(parse_detail_page(scenic["url"]))
            all_data.append(scenic_info)
            time.sleep(random.uniform(1.5, 3))  # 防止被封

    output_path = "../data/shenzhen_tour.json"
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(all_data, f, ensure_ascii=False, indent=2)

    print(f"\n🎉 已保存 {len(all_data)} 条景点数据到 {output_path}")

if __name__ == "__main__":
    main()
