# -*- coding: utf-8 -*-
import requests
import json
import os

# ========== 可选代理（如果你使用 127.0.0.1:7897，例如 Clash / V2Ray） ==========
USE_PROXY = True
PROXIES = {
    "http": "http://127.0.0.1:7897",
    "https": "http://127.0.0.1:7897",
} if USE_PROXY else None

# ========== 景点详情接口 URL ==========
DETAIL_URL = "https://webapi.shenzhentour.com/ykzxapi/travelAttractionsShow/getId/0bd4ceac-fa35-4556-8614-3e51a8d95451"

# ========== 请求头，重点是 Referer 必须为根目录 ==========
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                  "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/141.0.0.0 Safari/537.36 Edg/141.0.0.0",
    "Accept": "application/json, text/plain, */*",
    "Origin": "https://www.shenzhentour.com",
    "Referer": "https://www.shenzhentour.com/",  # ✅ 根目录 Referer，不能是 scenicDetail
}

# ========== 保存文件 ==========
os.makedirs("../data", exist_ok=True)
SAVE_PATH = "../data/test_spot_detail.json"

# ========== 发起请求 ==========
print(f"🔗 正在请求：{DETAIL_URL}")
resp = requests.get(DETAIL_URL, headers=HEADERS, proxies=PROXIES, timeout=20)
print("📡 状态码：", resp.status_code)

if resp.status_code != 200:
    print("❌ 请求失败：", resp.text[:200])
else:
    try:
        data = resp.json().get("data", {})
        print("✅ 抓取成功，字段数：", len(data))
        print("示例字段：", list(data.keys())[:10])

        # 保存
        with open(SAVE_PATH, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        print(f"💾 已保存至：{os.path.abspath(SAVE_PATH)}")

    except Exception as e:
        print("⚠️ 解析 JSON 失败：", e)
        print("响应预览：", resp.text[:500])
