# -*- coding: utf-8 -*-
import os
import json
import time
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

USE_PROXY = True
PROXIES = {"http": "http://127.0.0.1:7897", "https": "http://127.0.0.1:7897"} if USE_PROXY else None

LIST_API = "https://webapi.shenzhentour.com/ykzxapi/travelAttractionsShow/getList"

def new_session():
    s = requests.Session()
    r = Retry(total=3, backoff_factor=0.5,
              status_forcelist=[429, 500, 502, 503, 504],
              allowed_methods=["GET", "POST"])
    s.mount("https://", HTTPAdapter(max_retries=r))
    s.mount("http://", HTTPAdapter(max_retries=r))
    return s

def list_headers(type_):
    return {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36",
        "Accept": "application/json, text/plain, */*",
        "Origin": "https://www.shenzhentour.com",
        # 关键：Referer 必须带 type
        "Referer": f"https://www.shenzhentour.com/scenicRoad?type={type_}",
        "Content-Type": "application/json;charset=UTF-8",
    }

def pick_first(d, keys):
    for k in keys:
        if k in d and d[k] not in (None, ""):
            return d[k]
    return None

def normalize_item(item):
    name = pick_first(item, ["name", "b01001", "title", "scenicName"])
    sid  = pick_first(item, ["id", "guid", "b01id", "ID"])
    tour = pick_first(item, ["tourType", "typeName", "category"])
    return {"name": name, "id": sid, "tourType": tour, "raw": item}

def get_page(session, type_, page, size=12):
    payload = {"pageNum": page, "pageSize": size, "type": type_}
    r = session.post(LIST_API, headers=list_headers(type_),
                     json=payload, proxies=PROXIES, timeout=25)
    r.raise_for_status()
    j = r.json().get("data", {}) or {}
    items = j.get("list", []) or []
    pages = int(j.get("pages", 1) or 1)
    return items, pages

def crawl_one_module(type_, out_dir):
    # 独立会话，避免跨模块 Cookie 干扰
    sess = new_session()

    all_norm = []
    page = 1
    total_pages = None

    while True:
        items, pages = get_page(sess, type_, page)
        if total_pages is None:
            total_pages = pages

        # 调试打印：确认每个模块页数是否正确（不应全部 31）
        print(f"📄 模块 {type_} 第 {page}/{total_pages} 页，抓到 {len(items)} 条")

        if not items:
            break

        for it in items:
            all_norm.append(normalize_item(it))

        if page >= total_pages:
            break
        page += 1
        time.sleep(0.6)

    # 输出一个小诊断：看看本模块的 tourType 分布
    tour_types = {it["tourType"] for it in all_norm if it.get("tourType")}
    print(f"🧪 模块 {type_} tourType 分布：{tour_types}")

    # 保存
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, f"module_type{type_}_list.json")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(all_norm, f, ensure_ascii=False, indent=2)
    print(f"✅ 模块 {type_} 完成，共 {len(all_norm)} 条；示例前三个：")
    for it in all_norm[:3]:
        print(f"  - {it['name']} | id: {it['id']} | tourType: {it['tourType']}")
    return all_norm

if __name__ == "__main__":
    OUT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "data"))

    total = 0
    # 先试 1、2 两个；如果页数正常（不是都 31），再跑全部 [1,2,3,4,5]
    for t in [1, 2, 3, 4, 5]:
        print(f"\n🧭 开始抓取模块：{t}")
        items = crawl_one_module(t, OUT_DIR)
        total += len(items)
    print(f"\n🎉 所有模块抓取完成，总计 {total} 条")
