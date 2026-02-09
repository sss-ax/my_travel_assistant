# -*- coding: utf-8 -*-
import requests, json

USE_PROXY = True
PROXIES = {"http": "http://127.0.0.1:7897", "https": "http://127.0.0.1:7897"} if USE_PROXY else None

LIST_API = "https://webapi.shenzhentour.com/ykzxapi/travelAttractionsShow/getList"

headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36",
    "Accept": "application/json, text/plain, */*",
    "Origin": "https://www.shenzhentour.com",
    "Referer": "https://www.shenzhentour.com/scenicRoad",
}

payload = {
    "pageNum": 1,
    "pageSize": 12,
    "type": 1
}

resp = requests.post(LIST_API, headers=headers, json=payload, proxies=PROXIES, timeout=20)
print("状态码：", resp.status_code)
data = resp.json()
lst = data.get("data", {}).get("list", [])
print("本页条数：", len(lst))

# ✅ 打印前3个景点的名称和ID
for item in lst[:3]:
    print(" -", item.get("b01001"), "| id:", item.get("guid"))

# ✅ 打印一条完整数据示例
if lst:
    print("\n示例完整字段：")
    print(json.dumps(lst[0], ensure_ascii=False, indent=2))
