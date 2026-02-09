from selenium import webdriver
from selenium.webdriver.edge.service import Service
from selenium.webdriver.edge.options import Options
from bs4 import BeautifulSoup
import json
import time
import os

# ======================================
# ✅ 初始化配置
# ======================================

# 创建 data 目录（不存在则自动创建）
os.makedirs("../data", exist_ok=True)

# 保存文件路径
progress_path = "../data/shenzhen_tour_full.json"

# Edge 驱动路径（请根据你电脑的路径修改）
EDGE_DRIVER_PATH = "C:/Users/30466/my-travel-assistant/drivers/msedgedriver.exe"


# ======================================
# ✅ 工具函数：打开网页并返回 HTML
# ======================================
def get_page_source(url, wait_time=6, retries=3):
    """使用 Selenium 打开网页并返回渲染后的 HTML（带重试）"""
    edge_options = Options()
    edge_options.add_argument("--headless")  # 无界面模式
    edge_options.add_argument("--disable-gpu")
    edge_options.add_argument("--log-level=3")
    edge_options.add_experimental_option("excludeSwitches", ["enable-logging"])

    service = Service(EDGE_DRIVER_PATH)

    for i in range(retries):
        try:
            driver = webdriver.Edge(service=service, options=edge_options)
            driver.set_page_load_timeout(60)
            driver.get(url)
            time.sleep(wait_time)
            html = driver.page_source
            driver.quit()
            return html
        except Exception as e:
            print(f"⚠️ 第 {i+1} 次加载 {url} 失败：{e}")
            time.sleep(3)
    print(f"❌ 无法加载 {url}，跳过。")
    return ""


# ======================================
# ✅ 解析景点列表
# ======================================
def parse_scenic_list(html):
    """解析所有景点名称和链接"""
    soup = BeautifulSoup(html, "html.parser")
    items = []
    for a in soup.select("a.same-item"):
        name_tag = a.select_one(".item-title")
        name = name_tag.get_text(strip=True) if name_tag else "未知"
        href = a.get("href")
        if href and "scenicDetail" in href:
            if href.startswith("/"):
                href = "https://www.shenzhentour.com" + href
            items.append({"name": name, "url": href})
    return items


# ======================================
# ✅ 解析详情页内容
# ======================================
def parse_detail_page(url):
    """爬取每个景点详情页内容"""
    html = get_page_source(url)
    if not html:
        return {}

    soup = BeautifulSoup(html, "html.parser")

    def safe_text(selector):
        el = soup.select_one(selector)
        return el.get_text(strip=True) if el else ""

    return {
        "intro": safe_text(".introBox"),      # 景点简介
        "ticket": safe_text(".ticketBox"),    # 门票信息
        "tips": safe_text(".tipsBox"),        # 出行贴士
        "strategy": safe_text(".strategyBox"),# 精彩攻略
        "traffic": safe_text(".trafficBox"),  # 交通指南
        "nearby": safe_text(".recommendBox"), # 周边推荐
    }


# ======================================
# ✅ 主逻辑（支持断点续爬 + 自动保存）
# ======================================
def main():
    base_url = "https://www.shenzhentour.com/scenicRoad"
    print("🌐 正在加载主页面...")
    main_html = get_page_source(base_url)
    scenic_items = parse_scenic_list(main_html)
    print(f"📋 共发现 {len(scenic_items)} 个景点")

    # 如果已有历史数据，则加载
    all_data = []
    done_names = set()
    if os.path.exists(progress_path):
        with open(progress_path, "r", encoding="utf-8") as f:
            all_data = json.load(f)
            done_names = {item["name"] for item in all_data}
        print(f"📂 已加载历史数据，跳过 {len(done_names)} 条已完成的景点")

    # 遍历每个景点
    for idx, item in enumerate(scenic_items, 1):
        if item["name"] in done_names:
            print(f"⏭️ 跳过已爬取：{item['name']}")
            continue

        print(f"🔍 [{idx}/{len(scenic_items)}] 爬取：{item['name']}")
        data = parse_detail_page(item["url"])
        item.update(data)
        all_data.append(item)

        # 每爬3条保存一次
        if len(all_data) % 3 == 0:
            with open(progress_path, "w", encoding="utf-8") as f:
                json.dump(all_data, f, ensure_ascii=False, indent=2)
            print("💾 已保存中间进度")

        time.sleep(2)  # 稍作延时防止封锁

    # 全部完成后再保存一次
    with open(progress_path, "w", encoding="utf-8") as f:
        json.dump(all_data, f, ensure_ascii=False, indent=2)

    print(f"\n✅ 爬取完成，共 {len(all_data)} 条数据。结果已保存至 {progress_path}")


# ======================================
# ✅ 程序入口
# ======================================
if __name__ == "__main__":
    main()
