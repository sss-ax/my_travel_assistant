import os
import json
import time
import random
import webbrowser
import requests
from selenium import webdriver
from selenium.webdriver.edge.service import Service
from selenium.webdriver.edge.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from bs4 import BeautifulSoup
from urllib.parse import urlparse, parse_qs, unquote, quote

# ========== 基础配置 ==========
DRIVER_PATH = "C:/Users/30466/my-travel-assistant/drivers/msedgedriver.exe"
BASE_URL = "https://www.shenzhentour.com/scenicRoad"
DETAIL_API_TEMPLATE = "https://webapi.shenzhentour.com/ykzxapi/travelAttractionsShow/getId/{encoded_id}"

PROXIES = {
    "http": "http://127.0.0.1:7897",
    "https": "http://127.0.0.1:7897",
}

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                  "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36",
    "Accept": "application/json, text/plain, */*",
    "Origin": "https://www.shenzhentour.com",
}

MODULES = ["主题公园", "自然生态", "滨海度假", "都市风情", "人文历史"]

# ========== 自动确定数据保存路径 ==========
DATA_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "data"))
os.makedirs(DATA_DIR, exist_ok=True)
DATA_PATH = os.path.join(DATA_DIR, "shenzhen_spots_full.json")
print("📂 数据将保存到：", DATA_PATH)

# ========== 启动浏览器 ==========
def init_driver():
    edge_options = Options()
    # ✅ 可视化模式（避免 headless 出现 JS 未加载）
    # 如果想后台运行可改为 headless 模式
    # edge_options.add_argument("--headless")
    # edge_options.add_argument("--disable-gpu")
    service = Service(DRIVER_PATH)
    driver = webdriver.Edge(service=service, options=edge_options)
    driver.set_page_load_timeout(60)
    return driver

# ========== 提取景点名称和 ID ==========
def extract_spots(driver):
    soup = BeautifulSoup(driver.page_source, "html.parser")
    spots = []
    for a in soup.select("a.same-item"):
        href = a.get("href", "")
        name_tag = a.select_one(".item-title")
        name = name_tag.get_text(strip=True) if name_tag else "未知"
        if "scenicDetail" not in href:
            continue
        q = parse_qs(urlparse(href).query)
        raw_id = q.get("id", [""])[0]
        if not raw_id:
            continue
        raw_id = unquote(raw_id)
        plain_id = raw_id.strip("{}").upper()
        encoded_id = quote("{" + plain_id + "}")
        spots.append({"name": name, "id_plain": plain_id, "id_encoded": encoded_id})
    print(f"✅ 当前页提取 {len(spots)} 个景点")
    return spots

# ========== 通过 ykzxapi 获取详情 ==========
def fetch_detail(spot):
    name = spot["name"]
    encoded_id = spot["id_encoded"]
    url = DETAIL_API_TEMPLATE.format(encoded_id=encoded_id)
    headers = dict(HEADERS)
    headers["Referer"] = f"https://www.shenzhentour.com/scenicDetail?id={encoded_id}"
    try:
        resp = requests.get(url, headers=headers, proxies=PROXIES, timeout=20)
        print(f"📡 [{name}] 状态码：{resp.status_code}")
        if resp.status_code != 200:
            print(f"❌ [{name}] 请求失败：{resp.text[:100]}")
            return None
        data = resp.json().get("data", {})
        if not data:
            print(f"⚠️ [{name}] 返回空数据")
            return None
        data["__name"] = name
        data["__id"] = spot["id_plain"]
        return data
    except Exception as e:
        print(f"❌ [{name}] 异常：{e}")
        return None

# ========== 保存中间进度 ==========
def save_progress(results):
    with open(DATA_PATH, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    print(f"💾 已保存进度，共 {len(results)} 条。")

# ========== 主流程 ==========
def main():
    print("🌍 正在加载深圳文旅页面...")
    results = []
    driver = init_driver()
    driver.get(BASE_URL)
    wait = WebDriverWait(driver, 30)
    time.sleep(5)

    for module in MODULES:
        print(f"\n🧭 正在爬取模块：{module}")

        # 点击模块标签
        try:
            tab = wait.until(EC.element_to_be_clickable((By.XPATH, f"//li[contains(text(), '{module}')]")))
            driver.execute_script("arguments[0].click();", tab)
            time.sleep(5)
        except Exception as e:
            print(f"❌ 模块 {module} 点击失败: {e}")
            continue

        page = 1
        while True:
            print(f"\n📄 模块【{module}】第 {page} 页")
            spots = extract_spots(driver)
            if not spots:
                print("⚠️ 未找到景点，可能页面加载失败或已到末页")
                break

            for idx, spot in enumerate(spots, start=1):
                print(f"({idx}/{len(spots)}) 正在爬取 {spot['name']} ...")
                detail = fetch_detail(spot)
                if detail:
                    results.append(detail)
                    if len(results) % 3 == 0:
                        save_progress(results)
                time.sleep(random.uniform(1.5, 2.5))

            # 检查是否有下一页按钮
            try:
                next_btn = driver.find_element(By.XPATH, "//span[contains(text(),'下一页') and not(contains(@class,'disabled'))]")
                driver.execute_script("arguments[0].click();", next_btn)
                page += 1
                time.sleep(6)
            except Exception:
                print(f"✅ 模块【{module}】爬取完毕，共 {page} 页。")
                break

    driver.quit()

    # 保存最终结果
    save_progress(results)
    print(f"\n🎉 全部模块完成，共 {len(results)} 条数据。")

    # 自动打开文件夹
    folder = os.path.dirname(DATA_PATH)
    webbrowser.open(folder)
    print(f"📂 已打开数据文件夹：{folder}")


if __name__ == "__main__":
    main()
