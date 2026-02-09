import requests
import json
import os

# 创建 data 文件夹
os.makedirs("../data", exist_ok=True)

def fetch_happy_valley():
    url = "https://webapi.shenzhentour.com/ykzxapi/travelAttractionsShow/getId/%7BCB5B2D3A-0000-0000-54DF-66450000001F%7D"

    print("🚀 正在请求深圳欢乐谷详细信息...")
    resp = requests.get(url, headers={
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/118.0 Safari/537.36"
    }, timeout=30)

    print(f"📡 响应状态码：{resp.status_code}")
    if resp.status_code != 200:
        print("❌ 请求失败！")
        return None

    try:
        data = resp.json()
    except Exception:
        print("⚠️ 返回的不是标准 JSON：")
        print(resp.text[:500])
        return None

    # 提取主要字段
    scenic_data = data.get("data", {})
    print("✅ 已获取部分数据示例：")
    print(json.dumps(scenic_data, ensure_ascii=False, indent=2)[:600])

    # 保存结果
    save_path = "../data/happy_valley_detail.json"
    with open(save_path, "w", encoding="utf-8") as f:
        json.dump(scenic_data, f, ensure_ascii=False, indent=2)

    print(f"💾 已保存至 {save_path}")

if __name__ == "__main__":
    fetch_happy_valley()
