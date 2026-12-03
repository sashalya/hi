"""首次运行（云端空数据库）时写入几条示例数据，让页面不是空的。"""
import core


def ensure_seed():
    core.init_db()
    if core.list_products():
        return
    rows = [
        dict(name="Kitten 幼猫粮", brand="Royal Canin", category="非处方粮", food_type="干粮",
             flavor="鸡肉", purpose="", kcal_per_100g=4060, protein_pct=34, fat_pct=16,
             fiber_pct=3, moisture_pct=8, unit_weight_g=400, stock_units=6, min_units=2),
        dict(name="肾脏处方粮 k/d", brand="Hill's", category="处方粮", food_type="罐头",
             flavor="火鸡", purpose="肾脏", kcal_per_100g=1150, protein_pct=28, fat_pct=22,
             fiber_pct=1, moisture_pct=74, unit_weight_g=156, stock_units=12, min_units=3),
        dict(name="化毛餐包", brand="Wanpy", category="非处方粮", food_type="餐包",
             flavor="金枪鱼", purpose="", kcal_per_100g=960, protein_pct=11, fat_pct=5,
             fiber_pct=1, moisture_pct=82, unit_weight_g=85, stock_units=20, min_units=5),
    ]
    for r in rows:
        try:
            core.add_product(**r)
        except Exception:
            pass
    try:
        core.add_cat("咪咪", 4.0, "绝育成猫")
    except Exception:
        pass