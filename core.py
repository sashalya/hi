"""数据存储、热量配比计算、库存估算。"""
import os
import sqlite3
from contextlib import contextmanager
from pathlib import Path

# 优先用环境变量指定的目录（云端部署时指向可写位置），默认仍放在代码同目录
_DB_DIR = os.environ.get("CATFOOD_DB_DIR")
DB_PATH = (Path(_DB_DIR) / "catfood.db") if _DB_DIR else Path(__file__).with_name("catfood.db")

CATEGORIES = ("处方粮", "非处方粮")
FOOD_TYPES = ("干粮", "罐头", "餐包")

# 每日维持能量 = RER × 系数。这些是兽医营养指南中常用的起始系数，
# 个体差异很大，应每 2–4 周按体重和体况评分调整。
STAGE_FACTORS = {
    "绝育成猫": 1.2,
    "未绝育成猫": 1.4,
    "不爱动/易胖成猫": 1.0,
    "减重（按目标体重）": 0.8,
    "老年猫": 1.1,
    "幼猫（4 月龄以下）": 3.0,
    "幼猫（4–12 月龄）": 2.0,
}

SCHEMA = """
CREATE TABLE IF NOT EXISTS products (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    brand TEXT NOT NULL,
    category TEXT NOT NULL CHECK (category IN ('处方粮', '非处方粮')),
    food_type TEXT NOT NULL CHECK (food_type IN ('干粮', '罐头', '餐包')),
    flavor TEXT NOT NULL DEFAULT '',
    purpose TEXT NOT NULL DEFAULT '',
    kcal_per_100g REAL NOT NULL CHECK (kcal_per_100g > 0),
    protein_pct REAL NOT NULL DEFAULT 0,
    fat_pct REAL NOT NULL DEFAULT 0,
    fiber_pct REAL NOT NULL DEFAULT 0,
    moisture_pct REAL NOT NULL DEFAULT 0 CHECK (moisture_pct >= 0 AND moisture_pct < 100),
    unit_weight_g REAL NOT NULL CHECK (unit_weight_g > 0),
    stock_units INTEGER NOT NULL DEFAULT 0 CHECK (stock_units >= 0),
    min_units INTEGER NOT NULL DEFAULT 1 CHECK (min_units >= 0)
);
CREATE TABLE IF NOT EXISTS cats (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE,
    weight_kg REAL NOT NULL CHECK (weight_kg > 0),
    stage TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS plan_items (
    cat_id INTEGER NOT NULL REFERENCES cats(id) ON DELETE CASCADE,
    product_id INTEGER NOT NULL REFERENCES products(id) ON DELETE CASCADE,
    kcal_share REAL NOT NULL CHECK (kcal_share > 0 AND kcal_share <= 100),
    PRIMARY KEY (cat_id, product_id)
);
CREATE TABLE IF NOT EXISTS deals (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    site TEXT NOT NULL,
    region TEXT NOT NULL,
    title TEXT NOT NULL,
    price TEXT NOT NULL DEFAULT '',
    url TEXT NOT NULL,
    fetched_at TEXT NOT NULL,
    UNIQUE (site, url)
);
"""

PRODUCT_FIELDS = (
    "name", "brand", "category", "food_type", "flavor", "purpose",
    "kcal_per_100g", "protein_pct", "fat_pct", "fiber_pct", "moisture_pct",
    "unit_weight_g", "stock_units", "min_units",
)


@contextmanager
def connect():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


def init_db():
    with connect() as c:
        c.executescript(SCHEMA)


def product_label(p) -> str:
    tag = "【处方】" if p["category"] == "处方粮" else ""
    flavor = f" {p['flavor']}" if p["flavor"] else ""
    return f"{tag}{p['brand']} {p['name']}{flavor}（{p['food_type']}）"


# ---------- 商品 ----------
def add_product(**fields):
    cols = ", ".join(PRODUCT_FIELDS)
    marks = ", ".join("?" for _ in PRODUCT_FIELDS)
    with connect() as c:
        c.execute(f"INSERT INTO products ({cols}) VALUES ({marks})",
                  [fields[k] for k in PRODUCT_FIELDS])


def list_products(category=None):
    sql, params = "SELECT * FROM products", []
    if category:
        sql += " WHERE category = ?"
        params.append(category)
    sql += " ORDER BY brand, food_type, name"
    with connect() as c:
        return [dict(r) for r in c.execute(sql, params)]


def set_stock(product_id: int, units: int):
    with connect() as c:
        c.execute("UPDATE products SET stock_units = ? WHERE id = ?", (units, product_id))


def delete_product(product_id: int):
    with connect() as c:
        c.execute("DELETE FROM products WHERE id = ?", (product_id,))


# ---------- 猫咪 ----------
def add_cat(name: str, weight_kg: float, stage: str):
    if stage not in STAGE_FACTORS:
        raise ValueError(f"未知阶段：{stage}")
    with connect() as c:
        c.execute("INSERT INTO cats (name, weight_kg, stage) VALUES (?, ?, ?)",
                  (name, weight_kg, stage))


def list_cats():
    with connect() as c:
        return [dict(r) for r in c.execute("SELECT * FROM cats ORDER BY name")]


def delete_cat(cat_id: int):
    with connect() as c:
        c.execute("DELETE FROM cats WHERE id = ?", (cat_id,))


# ---------- 配比 ----------
def set_plan_item(cat_id: int, product_id: int, kcal_share: float):
    with connect() as c:
        c.execute(
            """INSERT INTO plan_items (cat_id, product_id, kcal_share) VALUES (?, ?, ?)
               ON CONFLICT (cat_id, product_id) DO UPDATE SET kcal_share = excluded.kcal_share""",
            (cat_id, product_id, kcal_share),
        )


def remove_plan_item(cat_id: int, product_id: int):
    with connect() as c:
        c.execute("DELETE FROM plan_items WHERE cat_id = ? AND product_id = ?",
                  (cat_id, product_id))


def get_plan(cat_id: int):
    with connect() as c:
        rows = c.execute(
            """SELECT p.id AS product_id, p.name, p.brand, p.flavor, p.category,
                      p.food_type, p.kcal_per_100g, p.unit_weight_g, pi.kcal_share
               FROM plan_items pi JOIN products p ON p.id = pi.product_id
               WHERE pi.cat_id = ? ORDER BY pi.kcal_share DESC""",
            (cat_id,),
        )
        return [dict(r) for r in rows]


def rer(weight_kg: float) -> float:
    """静息能量需求 RER = 70 × 体重(kg)^0.75"""
    return 70 * weight_kg ** 0.75


def daily_kcal(weight_kg: float, stage: str) -> float:
    return rer(weight_kg) * STAGE_FACTORS[stage]


def dry_matter(pct: float, moisture_pct: float) -> float:
    """把标签上的成分换算成干物质基础，干粮和湿粮才能直接比较。"""
    return pct * 100 / (100 - moisture_pct)


def compute_plan(total_kcal: float, plan):
    rows = []
    for item in plan:
        kcal = total_kcal * item["kcal_share"] / 100
        grams = kcal / item["kcal_per_100g"] * 100
        rows.append({
            "product_id": item["product_id"],
            "label": product_label(item),
            "category": item["category"],
            "food_type": item["food_type"],
            "flavor": item["flavor"] or "（未填）",
            "kcal_share": item["kcal_share"],
            "kcal": kcal,
            "grams": grams,
            "units": grams / item["unit_weight_g"],
        })
    return {"share_sum": sum(i["kcal_share"] for i in plan), "rows": rows}


# ---------- 库存 ----------
def daily_usage_g():
    """按所有猫的配比，算出每个商品每天消耗多少克。"""
    usage = {}
    for cat in list_cats():
        total = daily_kcal(cat["weight_kg"], cat["stage"])
        for row in compute_plan(total, get_plan(cat["id"]))["rows"]:
            usage[row["product_id"]] = usage.get(row["product_id"], 0) + row["grams"]
    return usage


def inventory_status(low_days: int = 7):
    usage = daily_usage_g()
    result = []
    for p in list_products():
        per_day = usage.get(p["id"], 0)
        on_hand = p["stock_units"] * p["unit_weight_g"]
        days_left = on_hand / per_day if per_day > 0 else None
        reasons = []
        if p["stock_units"] <= p["min_units"]:
            reasons.append(f"库存 {p['stock_units']} 件，已到最低库存 {p['min_units']} 件")
        if days_left is not None and days_left < low_days:
            reasons.append(f"按当前配比约 {days_left:.1f} 天后吃完")
        result.append({**p, "label": product_label(p), "per_day_g": per_day,
                       "days_left": days_left, "reasons": reasons})
    return result


# ---------- 优惠 ----------
def save_deals(deals):
    with connect() as c:
        c.executemany(
            """INSERT INTO deals (site, region, title, price, url, fetched_at)
               VALUES (:site, :region, :title, :price, :url, :fetched_at)
               ON CONFLICT (site, url) DO UPDATE SET
                 title = excluded.title, price = excluded.price, fetched_at = excluded.fetched_at""",
            deals,
        )


def list_deals(region=None, keyword=None):
    sql, params = "SELECT * FROM deals WHERE 1 = 1", []
    if region:
        sql += " AND region = ?"
        params.append(region)
    if keyword:
        sql += " AND title LIKE ?"
        params.append(f"%{keyword}%")
    sql += " ORDER BY fetched_at DESC"
    with connect() as c:
        return [dict(r) for r in c.execute(sql, params)]
