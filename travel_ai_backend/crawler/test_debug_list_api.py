# -*- coding: utf-8 -*-
import os, json, time, urllib.parse as urlparse
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

USE_PROXY = True  # 没有代理就改 False
PROXIES = {"http": "http://127.0.0.1:7897", "https": "http://127.0.0.1:7897"} if USE_PROXY else None

BASE_ORIGIN = "https://www.shenzhentour.com"
LIST_API = "https://webapi.shenzhentour.com/ykzxapi/travelAttractionsShow/getList"
DETAIL_API_TPL = "https://webapi.shenzhentour.com/ykzxapi/travelAttractionsShow/getId/{enc_id}"

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36",
    "Accept": "application/json, text/plain, */*",
    "Origin": BASE_ORIGIN,
    "Referer": f"{BASE_ORIGIN}/scenicRoad",
    "Content-Type": "application/json;charset=UTF-8",
}

DATA_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "data"))
os.makedirs(DATA_DIR, exist_ok=True)
RAW_PATH = os.path.join(DATA_DIR, "all_list_raw.json")
DETAIL_PATH = os.path.join(DATA_DIR, "all_details.json")

MODULES = ["主题公园", "自然生态", "滨海度假", "都市风情", "人文历史"]

def make_session():
    s = requests.Session()
    r = Retry(total=3, backoff_factor=0.6, status_forcelist=[429,500,502,503,504], allowed_methods=["GET","POST"])
    s.mount("https://", HTTPAdapter(max_retries=r))
    s.mount("http://", HTTPAdapter(max_retries=r))
    return s

S = make_session()

def fetch_all_list():
    """拉全量 31 页（后端不按模块分页）。"""
    all_items = []
    page = 1
    pages = 9999
    while page <= pages:
        payload = {"pageNum": page, "pageSize": 12}  # 不传 type，因为无效
        r = S.post(LIST_API, headers=HEADERS, json=payload, proxies=PROXIES, timeout=20)
        r.raise_for_status()
        j = r.json().get("data", {})
        items = j.get("list", []) or []
        pages = j.get("pages", pages)
        print(f"第 {page}/{pages} 页，拿到 {len(items)} 条")
        all_items.extend(items)
        page += 1
        if not items:
            break
        time.sleep(0.6)

    with open(RAW_PATH, "w", encoding="utf-8") as f:
        json.dump(all_items, f, ensure_ascii=False, indent=2)
    print(f"💾 已保存全量列表：{RAW_PATH}（共 {len(all_items)} 条）")
    return all_items

def load_all_list():
    if os.path.exists(RAW_PATH):
        with open(RAW_PATH, "r", encoding="utf-8") as f:
            return json.load(f)
    return []

def name_id(item):
    # 兼容两套字段
    return (item.get("name") or item.get("b01001"),
            item.get("id")   or item.get("guid"))

def split_by_module(items):
    buckets = {m: [] for m in MODULES}
    for it in items:
        m = it.get("tourType")  # 后端返回里就有中文模块
        if m in buckets:
            buckets[m].append(it)
    for m in MODULES:
        print(f"📦 {m}：{len(buckets[m])} 条")
    return buckets

def get_detail(spot_id):
    enc = urlparse.quote("{" + spot_id + "}")
    headers = {
        "User-Agent": HEADERS["User-Agent"],
        "Accept": HEADERS["Accept"],
        "Origin": BASE_ORIGIN,
        "Referer": f"{BASE_ORIGIN}/scenicDetail?id={enc}",
    }
    url = DETAIL_API_TPL.format(enc_id=enc)
    r = S.get(url, headers=headers, proxies=PROXIES, timeout=20)
    if r.status_code != 200:
        return None
    return r.json().get("data", {}) or None

def crawl_details_for_module(items, module_name):
    """给定一个模块的条目列表，抓详情（断点续爬到文件 all_details.json 里）。"""
    done = []
    if os.path.exists(DETAIL_PATH):
        with open(DETAIL_PATH, "r", encoding="utf-8") as f:
            done = json.load(f)
    done_ids = {d.get("__id") for d in done}

    cur = 0
    for it in items:
        nm, sid = name_id(it)
        if not sid or sid in done_ids:
            continue
        cur += 1
        print(f"  ({cur}/{len(items)}) {module_name} 抓详情：{nm}")
        detail = get_detail(sid)
        if not detail:
            print("   ⚠️ 空详情，跳过：", nm)
            continue
        detail["__id"] = sid
        detail["__name"] = nm
        detail["__module"] = module_name
        done.append(detail)
        done_ids.add(sid)
        if len(done) % 5 == 0:
            with open(DETAIL_PATH, "w", encoding="utf-8") as f:
                json.dump(done, f, ensure_ascii=False, indent=2)
            print("   💾 已保存进度")
        time.sleep(0.8)

    with open(DETAIL_PATH, "w", encoding="utf-8") as f:
        json.dump(done, f, ensure_ascii=False, indent=2)
    print(f"✅ 模块 {module_name} 详情抓取完成，累计 {len(done)} 条写入 {DETAIL_PATH}")

def main():
    items = load_all_list()
    if not items:
        print("🌍 首次运行，开始拉全量列表（31 页）...")
        items = fetch_all_list()
    else:
        print(f"📜 已有全量列表缓存：{len(items)} 条（{RAW_PATH}）")

    buckets = split_by_module(items)

    # 你可以只抓某个模块，先试“主题公园”
    target = "主题公园"
    print(f"\n🧭 只抓模块：{target}")
    crawl_details_for_module(buckets[target], target)

    # 如果要一次抓 5 个模块，取消下面这段注释即可：
    # for m in MODULES:
    #     print(f"\n🧭 抓模块：{m}")
    #     crawl_details_for_module(buckets[m], m)

if __name__ == "__main__":
    main()
