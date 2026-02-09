def get_spots_by_type(line_type):
    """获取某个模块下所有景点"""
    all_items = []
    page = 1
    while True:
        url = "https://webapi.shenzhentour.com/ykzxapi/travelAttractionsShow/getList"
        payload = {
            "pageNum": page,
            "pageSize": 24,
            "lineType": line_type
        }

        # 加强伪装成真实浏览器
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0 Safari/537.36",
            "Referer": "https://www.shenzhentour.com/scenicRoad",
            "Origin": "https://www.shenzhentour.com",
            "Accept": "application/json, text/plain, */*",
            "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
            "Connection": "keep-alive"
        }

        resp = requests.post(url, json=payload, headers=headers, timeout=15)
        print(f"📡 请求状态码：{resp.status_code}")
        if resp.status_code == 403:
            print("⚠️ 被网站防护拦截，请确认 headers 是否完整或 IP 是否被限制")
            break

        data = resp.json().get("data", {})
        scenic_list = data.get("list", [])
        if not scenic_list:
            break

        for item in scenic_list:
            item_id = item.get("id") or item.get("attractionsId") or item.get("scenicId")
            item_name = item.get("name") or item.get("attractionsName") or item.get("scenicName")
            all_items.append({
                "id": item_id,
                "name": item_name,
                "module": modules[line_type]
            })

        print(f"✅ {modules[line_type]} 第 {page} 页：{len(scenic_list)} 条")
        page += 1
        if page > data.get("pages", 1):
            break
        time.sleep(0.5)

    return all_items
