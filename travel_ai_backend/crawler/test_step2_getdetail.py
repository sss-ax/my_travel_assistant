# crawl_with_live_listen.py
import os
import json
import time
import random
from urllib.parse import urljoin, urlparse, parse_qs, unquote, quote

# selenium / selenium-wire imports
from seleniumwire import webdriver   # pip install selenium-wire
from selenium.webdriver.edge.service import Service
from selenium.webdriver.edge.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

# ========== 配置区 ==========
DRIVER_PATH = r"C:/Users/30466/my-travel-assistant/drivers/msedgedriver.exe"
BASE_URL = "https://www.shenzhentour.com/scenicRoad"
DETAIL_API_KEYWORD = "ykzxapi"   # 用于筛选请求
DATA_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "data"))
os.makedirs(DATA_DIR, exist_ok=True)
OUT_JSON = os.path.join(DATA_DIR, "shenzhen_spots_live_listen.json")

# 调试 / 稳定性参数
HEADLESS = False            # 调试时建议 False（可见浏览器）
WAIT_AFTER_OPEN = 3.5       # 打开详情页后等待 JS 发起请求（秒）
REQUEST_WAIT_TIMEOUT = 12   # 等待匹配请求的最长时间（秒）
SAVE_EVERY_N = 5           # 每抓到 N 条保存一次

# selenium-wire 可选配置（例如代理）：
SELENIUMWIRE_OPTS = {
    # "proxy": {
    #     "http": "http://127.0.0.1:7897",
    #     "https": "http://127.0.0.1:7897",
    # }
}

# 浏览器 headers（selenium 会自动带，但我们也设置 Referer later when calling API with requests if needed）
COMMON_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0 Safari/537.36"
    )
}

# ========== 工具函数 ==========
def init_driver():
    opts = Options()
    if HEADLESS:
        opts.add_argument("--headless")
        opts.add_argument("--disable-gpu")
    # 常用稳定选项
    opts.add_argument("--disable-dev-shm-usage")
    opts.add_argument("--no-sandbox")
    service = Service(DRIVER_PATH)
    driver = webdriver.Edge(service=service, options=opts, seleniumwire_options=SELENIUMWIRE_OPTS)
    # 页面加载超时（可按需调整）
    driver.set_page_load_timeout(60)
    return driver

def save_results(results):
    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    print(f"💾 已保存 {len(results)} 条到 {OUT_JSON}")

def get_spot_items_from_main_page(driver):
    """返回 (name, detail_url) 列表 — 解析 current driver.page_source 渲染结果"""
    elems = driver.find_elements(By.CSS_SELECTOR, "a.same-item")
    items = []
    for a in elems:
        try:
            name_el = a.find_element(By.CSS_SELECTOR, ".item-title")
            name = name_el.text.strip()
        except:
            name = "未知"
        href = a.get_attribute("href") or a.get_attribute("data-href") or ""
        # 兼容相对链接
        if href and href.startswith("/"):
            href = urljoin("https://www.shenzhentour.com", href)
        if "scenicDetail" in href:
            items.append((name, href))
    return items

def wait_for_api_response(driver, keyword=DETAIL_API_KEYWORD, timeout=REQUEST_WAIT_TIMEOUT):
    """等待 driver.requests 中出现包含 keyword 的响应并返回第一个成功的 response body (parsed JSON or text)"""
    # 清除之前的 requests（避免捕获到旧的）
    driver.requests.clear()
    start = time.time()
    while time.time() - start < timeout:
        # 遍历已捕获的请求（selenium-wire 会自动填充 driver.requests）
        for req in driver.requests:
            if req.response and keyword in (req.url or ""):
                # 只考虑成功返回
                status = getattr(req.response, "status_code", None)
                if status and 200 <= status < 300:
                    # 尝试解析为 JSON
                    body = None
                    try:
                        body_bytes = req.response.body
                        # body may be bytes or str
                        if isinstance(body_bytes, bytes):
                            text = body_bytes.decode("utf-8", errors="ignore")
                        else:
                            text = str(body_bytes)
                        # try json
                        import json as _json
                        try:
                            body = _json.loads(text)
                        except Exception:
                            body = text
                    except Exception as e:
                        print("⚠️ 读取 response.body 异常：", e)
                        body = None
                    return {"url": req.url, "status": status, "body": body, "request": {"method": req.method, "headers": dict(req.headers)}}
        time.sleep(0.4)
    return None

# ========== 主流程 ==========
def main():
    driver = init_driver()
    results = []
    try:
        print("🌍 打开主页面：", BASE_URL)
        driver.get(BASE_URL)
        # 等待页面上景点元素加载（最长等待）
        WebDriverWait(driver, 20).until(EC.presence_of_all_elements_located((By.CSS_SELECTOR, "a.same-item")))
        time.sleep(1.0)

        # 获取当前页的景点（你会逐页给我，我这里拿当前渲染页）
        spots = get_spot_items_from_main_page(driver)
        print(f"✅ 本页发现 {len(spots)} 个景点")
        if not spots:
            print("❗ 未检测到任何景点元素，请打开浏览器手动检查页面是否已正确渲染。")
            return

        for idx, (name, detail_url) in enumerate(spots, start=1):
            print(f"\n({idx}/{len(spots)}) 正在抓取：{name}")
            try:
                # 打开详情页（像人工点开）
                driver.get(detail_url)
            except Exception as e:
                print(f"❌ 打开详情页异常，尝试直接跳转：{e}")
                driver.execute_script("window.location.href = arguments[0];", detail_url)

            # 等待一会儿让页面的 JS 发起 XHR（播放）
            time.sleep(WAIT_AFTER_OPEN)

            # 等待并读取包含关键字的 network response
            entry = wait_for_api_response(driver, keyword=DETAIL_API_KEYWORD, timeout=REQUEST_WAIT_TIMEOUT)
            if not entry:
                print(f"⚠️ [{name}] 在 {REQUEST_WAIT_TIMEOUT}s 内未捕获到包含 '{DETAIL_API_KEYWORD}' 的请求或响应。")
                # 可把当前 driver.requests 打印一条简要信息帮助调试
                seen = [r.url for r in driver.requests[-20:]]
                print("最近捕获的 request (最多 20 条)：")
                for u in seen:
                    print(" -", u)
                continue

            # 解析并保存
            body = entry["body"]
            if isinstance(body, dict):
                data = body.get("data") if "data" in body else body
            else:
                data = body
            record = {
                "__name": name,
                "__detail_url": detail_url,
                "__api_url": entry["url"],
                "__status": entry["status"],
                "data": data
            }
            results.append(record)
            print(f"✅ [{name}] 抓取到数据，status={entry['status']}.")
            # 持久化中间结果
            if len(results) % SAVE_EVERY_N == 0:
                save_results(results)

            # 随机等待，减轻对服务的压力
            time.sleep(random.uniform(1.2, 2.2))

        # 最终保存
        save_results(results)
        print("🎉 本页抓取完成。")

    finally:
        try:
            driver.quit()
        except:
            pass

if __name__ == "__main__":
    main()
