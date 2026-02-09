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

DATA_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "data"))
os.makedirs(DATA_DIR, exist_ok=True)
DATA_PATH = os.path.join(DATA_DIR, "shenzhen_spots_click.json")

print("📂 数据将保存到：", DATA_PATH)


# ========== 初始化浏览器 ==========
def init_driver():
    options = Options()
    options.add_argument("--headless")
    options.add_argument("--disable-gpu")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    service = Service(DRIVER_PATH)
    driver = webdriver.Edge(service=service, options=options)
    driver.set_page_load_timeout(60)
    return driver


# ========== 从页面提取景点 ==========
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
    print(f"✅ 本页提取 {len(spots)} 个景点")
    return spots


# ========== 请求景点详情 ==========
def fetch_detail(spot):
    name = spot["name"]
    encoded_id = spot["id_encoded"]
    url = DETAIL_API_TEMPLATE.format(encoded_id=encoded_id)
    headers = dict(HEADERS)
    headers["Referer"] = f"https://www.shenzhentour.com/scenicDetail?id={encoded_id}"
    try:
        resp = requests.get(url, headers=headers, proxies=PROXIES, timeout=15)
        if resp.status_code != 200:
            print(f"❌ [{name}] 请求失败：{resp.status_code}")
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


# ========== 主流程 ==========
def main():
    driver = init_driver()
    driver.get(BASE_URL)
    wait = WebDriverWait(driver, 20)

    all_results = []
    modules = ["主题公园", "自然生态", "滨海度假", "都市风情", "人文历史"]

    for module in modules:
        print(f"\n🧭 正在爬取模块：{module}")
        try:
            tab = wait.until(EC.element_to_be_clickable((By.XPATH, f"//li[contains(text(), '{module}')]")))
            driver.execute_script("arguments[0].click();", tab)
            time.sleep(4)
        except Exception as e:
            print(f"❌ 模块 {module} 点击失败: {e}")
            continue

        page = 1
        while True:
            print(f"\n📄 模块【{module}】第 {page} 页")
            time.sleep(3)

            spots = extract_spots(driver)
            if not spots:
                print("⚠️ 未找到景点，跳过该页。")
                break

            for spot in spots:
                print(f"🔍 正在爬取：{spot['name']}")
                detail = fetch_detail(spot)
                if detail:
                    all_results.append(detail)
                    if len(all_results) % 3 == 0:
                        with open(DATA_PATH, "w", encoding="utf-8") as f:
                            json.dump(all_results, f, ensure_ascii=False, indent=2)
                        print("💾 已保存中间进度。")
                time.sleep(random.uniform(1.0, 2.0))

            # 点击下一页按钮
            try:
                next_btn = driver.find_element(By.XPATH, "//span[contains(text(),'下一页') and not(contains(@class,'disabled'))]")
                driver.execute_script("arguments[0].click();", next_btn)
                page += 1
                time.sleep(4)
            except Exception:
                print(f"✅ 模块【{module}】已爬取完毕，共 {page} 页。")
                break

        time.sleep(2)

    # 保存最终结果
    with open(DATA_PATH, "w", encoding="utf-8") as f:
        json.dump(all_results, f, ensure_ascii=False, indent=2)
    driver.quit()
    print(f"\n🎉 全部模块爬取完成，共 {len(all_results)} 条数据！")

    folder = os.path.dirname(DATA_PATH)
    webbrowser.open(folder)

if __name__ == "__main__":
    main()
