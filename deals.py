"""按 sites.json 的配置抓取处方粮优惠。只抓已启用且 robots.txt 允许的页面。"""
import json
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urljoin, urlparse
from urllib.robotparser import RobotFileParser

import requests
from bs4 import BeautifulSoup

SITES_PATH = Path(__file__).with_name("sites.json")
USER_AGENT = "CatFoodDealsBot/0.1 (personal use)"
TIMEOUT = 15
DELAY_SECONDS = 5


def load_sites():
    return json.loads(SITES_PATH.read_text(encoding="utf-8"))


def _is_http(url: str) -> bool:
    return urlparse(url).scheme in ("http", "https")


def allowed_by_robots(url: str) -> bool:
    parts = urlparse(url)
    rp = RobotFileParser()
    rp.set_url(f"{parts.scheme}://{parts.netloc}/robots.txt")
    try:
        rp.read()
    except Exception:
        return False  # 读不到 robots.txt 就不抓
    return rp.can_fetch(USER_AGENT, url)


def fetch_site(site: dict):
    url = site["url"]
    if not _is_http(url):
        raise ValueError(f"只支持 http/https：{url}")
    if not allowed_by_robots(url):
        raise PermissionError("robots.txt 不允许抓取该页面")

    resp = requests.get(url, headers={"User-Agent": USER_AGENT}, timeout=TIMEOUT)
    resp.raise_for_status()
    soup = BeautifulSoup(resp.text, "html.parser")

    keywords = [k.lower() for k in site.get("keywords", [])]
    now = datetime.now(timezone.utc).isoformat(timespec="seconds")
    price_sel = site.get("price_selector")
    results = []

    for item in soup.select(site["item_selector"]):
        title_el = item.select_one(site["title_selector"])
        if title_el is None:
            continue
        title = title_el.get_text(" ", strip=True)
        if keywords and not any(k in title.lower() for k in keywords):
            continue
        link_el = item.select_one(site.get("link_selector") or "a")
        href = link_el.get("href") if link_el else None
        if not href:
            continue
        link = urljoin(url, href)
        if not _is_http(link):
            continue
        price_el = item.select_one(price_sel) if price_sel else None
        results.append({
            "site": site["name"],
            "region": site["region"],
            "title": title,
            "price": price_el.get_text(" ", strip=True) if price_el else "",
            "url": link,
            "fetched_at": now,
        })
    return results


def collect(sites):
    found, errors = [], []
    enabled = [s for s in sites if s.get("enabled")]
    for i, site in enumerate(enabled):
        if i:
            time.sleep(DELAY_SECONDS)
        try:
            found.extend(fetch_site(site))
        except Exception as exc:
            errors.append(f"{site.get('name', '未命名站点')}：{exc}")
    return found, errors


if __name__ == "__main__":
    # 命令行运行：python deals.py，可配合计划任务每天跑一次
    import core
    core.init_db()
    found, errors = collect(load_sites())
    core.save_deals(found)
    print(f"保存 {len(found)} 条")
    for e in errors:
        print("失败：", e)
