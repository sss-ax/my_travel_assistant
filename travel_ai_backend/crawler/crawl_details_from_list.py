# -*- coding: utf-8 -*-
import os
import json
import time
import random
import webbrowser
import requests
from urllib.parse import quote

# ======================
# ✅ 基础配置
# ======================
PROXIES = {
    "http": "http://127.0.0.1:7897",
    "https": "http://127.0.0.1:7897",
}
USE_PROXY = True
PROXIES = PROXIES if USE_PROXY else None

LIST_API = "https://webapi.shenzhentour.com/ykzxapi/travelAttractionsShow/getList"
DETAIL_API_TEMPLATE = "https://webapi.shenzhentour.com/ykzxapi/travelAttractionsShow/getId/{encoded_id}"

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                  "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/141.0.0.0 Safari/537.36 Edg/141.0.0.0",
    "Accept": "application/json, text/plain, */*",
    "Origin": "https://www.shenzhentour.com",
    "Referer": "https://www.shenzhentour.com/",  # ✅ 必须是根目录，否则详情接口返回空
}

# ======================
# ✅ 保存路径
# ======================
DATA_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "data"))
os.makedirs(DATA_DIR, exist_ok=True)
DATA_PATH = os.path.join(DATA_DIR, "shenzhen_spots_full.json")

# ======================
# ✅ 获取列表数据
# ======================
def get_page(type_name, type_code, page_num):
    payload = {
        "pageNum": page_num,
        "pageSize": 12,
        "tourType": type_name,   # ✅ 用中文类型字段更准确
    }
    try:
        resp = requests.post(LIST_API, headers=HEADERS, json=payload, proxies=PROXIES, timeout=20)
        if resp.status_code != 200:
            print(f"❌ [{type_name}] 第 {page_num} 页 请求失败: {resp.status_code}")
            return [], 0
        data = resp.json().get("data", {})
        lst = data.get("list", [])
        pages = data.get("pages", 1)
        return lst, pages
    except Exception as e:
        print(f"❌ [{type_name}] 第 {page_num} 页异常：{e}")
        return [], 0

# ======================
# ✅ 获取详情
# ======================
def fetch_detail(spot):
    name = spot.get("b01001") or spot.get("name") or "未知"
    spot_id = spot.get("guid") or spot.get("id")
    if not spot_id:
        print(f"⚠️ [{name}] 无有效ID")
        return None

    encoded_id = quote("{" + spot_id + "}")
    url = DETAIL_API_TEMPLATE.format(encoded_id=encoded_id)
    headers = dict(HEADERS)

    try:
        resp = requests.get(url, headers=headers, proxies=PROXIES, timeout=15)
        print(f"📡 [{name}] 状态码：{resp.status_code}")
        if resp.status_code != 200:
            print(f"❌ [{name}] 请求失败：{resp.text[:80]}")
            return None

        j = resp.json()
        if not j.get("data"):
            print(f"⚠️ [{name}] 返回空数据：{j.get('message')}")
            return None

        data = j["data"]
        data["__name"] = name
        data["__id"] = spot_id
        return data

    except Exception as e:
        print(f"❌ [{name}] 异常：{e}")
        return None

# ======================
# ✅ 读取/保存进度
# ======================
def load_progress():
    if not os.path.exists(DATA_PATH):
        return []
    with open(DATA_PATH, "r", encoding="utf-8") as f:
        return json.load(f)

def save_progress(data):
    with open(DATA_PATH, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    print(f"💾 已保存进度（共 {len(data)} 条）")

# ======================
# ✅ 主流程
# ======================
def main():
    all_results = load_progress()
    done_ids = {d.get("__id") for d in all_results if d.get("__id")}
    print(f"📜 已加载进度，共 {len(done_ids)} 条")

    modules = [
        ("主题公园", 1),
        ("自然生态", 2),
        ("滨海度假", 3),
        ("都市风情", 4),
        ("人文历史", 5),
    ]

    for type_name, type_code in modules:
        print(f"\n🧭 开始抓取模块：{type_name}")
        page = 1
        seen_total = 0
        while True:
            lst, total_pages = get_page(type_name, type_code, page)
            if not lst:
                print(f"⚠️ 模块 {type_name} 第 {page} 页无数据")
                break

            print(f"📄 模块【{type_name}】第 {page}/{total_pages} 页，抓取 {len(lst)} 条")

            for i, spot in enumerate(lst, start=1):
                spot_id = spot.get("guid") or spot.get("id")
                if spot_id in done_ids:
                    print(f"⏭️ 跳过已爬取：{spot.get('b01001')}")
                    continue

                detail = fetch_detail(spot)
                if detail:
                    all_results.append(detail)
                    done_ids.add(spot_id)
                    seen_total += 1
                    if seen_total % 5 == 0:
                        save_progress(all_results)
                time.sleep(random.uniform(0.8, 1.5))

            page += 1
            if page > total_pages:
                print(f"✅ 模块 {type_name} 抓取完毕，共 {seen_total} 条。")
                break
            time.sleep(random.uniform(1.0, 2.0))

    save_progress(all_results)
    print(f"\n🎉 全部模块抓取完成，共 {len(all_results)} 条数据！")

    folder = os.path.dirname(DATA_PATH)
    webbrowser.open(folder)
    print(f"📂 已打开数据文件夹：{folder}")

# ======================
# ✅ 执行入口
# ======================
if __name__ == "__main__":
    main()
