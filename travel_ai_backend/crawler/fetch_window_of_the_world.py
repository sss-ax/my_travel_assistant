import requests
import json
import os

# 确保 data 文件夹存在
os.makedirs("../data", exist_ok=True)

def fetch_single_spot(spot_id, spot_name):
    url = f"https://webapi.shenzhentour.com/ykzxapi/travelAttractionsShow/getId/%7B{spot_id}%7D"
    print(f"🚀 正在请求景点：{spot_name} ...")
    
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36",
        "Referer": "https://www.shenzhentour.com/",
        "Origin": "https://www.shenzhentour.com",
        "Accept": "application/json, text/plain, */*",
        "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
        "Connection": "keep-alive"
    }

    resp = requests.get(url, headers=headers, timeout=20)
    print(f"📡 响应状态码：{resp.status_code}")

    if resp.status_code != 200:
        print("❌ 请求失败！")
        return

    try:
        data = resp.json()
    except Exception as e:
        print("⚠️ 响应不是 JSON 格式，原始内容：")
        print(resp.text[:500])
        return

    scenic_data = data.get("data", {})
    print("✅ 爬取成功，部分数据预览：")
    print(json.dumps(scenic_data, ensure_ascii=False, indent=2)[:800])

    # 保存文件
    save_path = f"../data/{spot_name}_detail.json"
    with open(save_path, "w", encoding="utf-8") as f:
        json.dump(scenic_data, f, ensure_ascii=False, indent=2)
    print(f"💾 已保存至 {save_path}")


if __name__ == "__main__":
    # 世界之窗 ID
    spot_id = "CB5B2D3A-0000-0000-3710-4F73FFFFFFB3"
    fetch_single_spot(spot_id, "世界之窗")
