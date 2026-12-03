"""猫粮管理 —— 网页界面"""
import math
import sqlite3
from datetime import datetime, timezone

import pandas as pd
import streamlit as st

import core
import deals
import style

try:                      # 云端首次运行写入示例数据；本地有数据库时自动跳过
    import seed
    seed.ensure_seed()
except Exception:
    pass

st.set_page_config(page_title="Purr.Pantry · 猫粮管理", page_icon="🐈", layout="wide")
style.apply()
core.init_db()

NAV = ["商品库", "猫咪与配比", "库存提醒", "处方粮优惠"]
TOP_NAV = ["首页", "猫粮货架", "每日配比", "补货提醒", "优惠情报"]

SORTS = {
    "默认排序": lambda p: (p["brand"], p["name"]),
    "热量从高到低": lambda p: -p["kcal_per_100g"],
    "热量从低到高": lambda p: p["kcal_per_100g"],
    "库存从少到多": lambda p: p["stock_units"],
    "品牌 A–Z": lambda p: (p["brand"], p["name"]),
}


def table(df, **kwargs):
    st.dataframe(df, hide_index=True, use_container_width=True, **kwargs)


ACTIVE = {"商品库": "猫粮货架", "猫咪与配比": "每日配比",
          "库存提醒": "补货提醒", "处方粮优惠": "优惠情报"}

if "page" not in st.session_state:
    st.session_state["page"] = "商品库"
page = st.session_state["page"]

with st.sidebar:
    style.brand()
    style.side_title("导航")
    picked = st.radio("导航", NAV, index=NAV.index(page), label_visibility="collapsed")
    style.side_foot(["数据保存在本地 catfood.db", "处方粮喂食请遵兽医医嘱"])
    if picked != page:
        st.session_state["page"] = picked
        st.rerun()

style.topbar("meme", "华中农业大学·光电2601·刘雨馨·2024307230123")

# 题头行：左边品牌，右边导航，同占一行
TOP_LABELS = ["首页", "猫粮货架", "每日配比", "补货提醒", "优惠情报"]
TOP2PAGE = dict(zip(TOP_LABELS, ["商品库", "商品库", "猫咪与配比", "库存提醒", "处方粮优惠"]))
head_l, head_r = st.columns([1, 1.75], gap="small")
with head_l:
    style.site_head()
with head_r:
    picked_top = st.segmented_control(
        "顶部导航", TOP_LABELS, default=ACTIVE[page],
        label_visibility="collapsed", key="topnav",
    )
if picked_top:
    target = TOP2PAGE.get(str(picked_top).strip())
    if target and target != page:
        st.session_state["page"] = target
        st.rerun()
style.headline_rule()

# ================= 商品库 =================
if page == "商品库":
    all_products = core.list_products()
    n_rx = sum(p["category"] == "处方粮" for p in all_products)
    n_brand = len({p["brand"] for p in all_products})
    n_low = sum(p["stock_units"] <= p["min_units"] for p in all_products)

    style.hero("Cat Food Pantry", '只给猫猫<br><span class="hl">最合适</span>的那一口',
               "处方粮与非处方粮分开陈列，干粮、罐头、餐包的热量与成分一目了然，"
               "按体重与阶段挑选更省心。",
               pills=[f'<b>{len(all_products)}</b> 款在架',
                      f'<b>{n_rx}</b> 款处方粮',
                      f'<b>{n_brand}</b> 个品牌'],
               tag=("MeMecat"),
               photo="cat-hero.jpg")
    style.page_head("猫粮货架", "首页 / 猫粮货架",
                    "处方粮与非处方粮分区陈列，干粮、罐头、餐包按热量与成分标注，"
                    "方便按体重与阶段挑选。")

    left, right = st.columns([1, 3.35], gap="large")

    # ---------- 左侧筛选 ----------
    with left:
        style.filter_head("筛选", f"共 {len(all_products)} 款")
        style.filter_group("品类")
        types = [t for t in core.FOOD_TYPES
                 if st.checkbox(t, value=True, key=f"f_type_{t}")]

        style.filter_group("品牌")
        brands_all = sorted({p["brand"] for p in all_products})
        brand_pick = []
        for b in brands_all:
            if st.checkbox(b, value=True, key=f"f_brand_{b}"):
                brand_pick.append(b)

        style.filter_group("库存状态")
        only_low = st.checkbox("只看需要补货", value=False, key="f_low")
        only_rx = st.checkbox("只看处方粮", value=False, key="f_rx")

    # ---------- 右侧列表 ----------
    with right:
        c1, c2 = st.columns([1.4, 1])
        sort_key = c1.selectbox("排序", list(SORTS), index=0, key="sort_key")
        page_size = c2.selectbox("每页显示", [6, 9, 12, 24], index=1, key="page_size")

        rows = [p for p in all_products
                if p["food_type"] in types
                and (not brand_pick or p["brand"] in brand_pick)
                and (not only_low or p["stock_units"] <= p["min_units"])
                and (not only_rx or p["category"] == "处方粮")]
        rows.sort(key=SORTS[sort_key])

        total = len(rows)
        pages = max(1, math.ceil(total / page_size))
        cur = min(st.session_state.get("pg", 1), pages)
        start = (cur - 1) * page_size
        shown = rows[start:start + page_size]

        # 工具栏：结果计数
        style.toolbar(
            f'显示第 <b>{start + 1 if total else 0}–{start + len(shown)}</b> 款，'
            f'共 <b>{total}</b> 款' if total else "没有符合条件的商品"
        )

        if shown:
            style.product_grid(shown, columns=3)
        else:
            style.empty("没有符合条件的商品", "试着放宽左侧的品类或品牌筛选。")

        # 分页
        if pages > 1:
            p1, p2, p3 = st.columns([1, 2, 1])
            if p1.button("上一页", disabled=cur <= 1, use_container_width=True):
                st.session_state["pg"] = cur - 1
                st.rerun()
            p2.markdown(
                f'<div class="pager">' +
                "".join(
                    f'<span class="pg{" on" if i == cur else ""}">{i}</span>'
                    for i in range(1, pages + 1)
                ) + "</div>",
                unsafe_allow_html=True,
            )
            if p3.button("下一页", disabled=cur >= pages, use_container_width=True):
                st.session_state["pg"] = cur + 1
                st.rerun()

        with st.expander("查看成分明细表"):
            df = pd.DataFrame(rows)
            if df.empty:
                style.note("暂无数据", "先添加商品。")
            else:
                df["dm_protein"] = df.apply(
                    lambda r: core.dry_matter(r.protein_pct, r.moisture_pct), axis=1).round(1)
                df["dm_fat"] = df.apply(
                    lambda r: core.dry_matter(r.fat_pct, r.moisture_pct), axis=1).round(1)
                columns = {
                    "brand": "品牌", "name": "名称", "category": "分类", "food_type": "品类",
                    "flavor": "口味", "purpose": "处方用途", "kcal_per_100g": "kcal/100g",
                    "protein_pct": "蛋白%", "fat_pct": "脂肪%", "fiber_pct": "纤维%",
                    "moisture_pct": "水分%", "dm_protein": "干物质蛋白%", "dm_fat": "干物质脂肪%",
                    "unit_weight_g": "每件 g", "stock_units": "库存件数",
                }
                table(df[list(columns)].rename(columns=columns))

    # ---------- 管理 ----------
    style.section("管理商品", "添加、改库存、删除")
    with st.expander("＋ 添加商品"):
        with st.form("add_product", clear_on_submit=True):
            c1, c2, c3 = st.columns(3)
            name = c1.text_input("名称")
            brand = c2.text_input("品牌")
            flavor = c3.text_input("口味")
            category = c1.selectbox("大分类", core.CATEGORIES)
            food_type = c2.selectbox("品类", core.FOOD_TYPES)
            purpose = c3.text_input("处方用途（如 泌尿、肾脏、肠胃）")
            kcal = c1.number_input("热量 kcal/100g（标签是 kcal/kg 的除以 10）",
                                   min_value=1.0, value=380.0)
            protein = c2.number_input("粗蛋白 %", min_value=0.0, max_value=100.0, value=0.0)
            fat = c3.number_input("粗脂肪 %", min_value=0.0, max_value=100.0, value=0.0)
            fiber = c1.number_input("粗纤维 %", min_value=0.0, max_value=100.0, value=0.0)
            moisture = c2.number_input("水分 %", min_value=0.0, max_value=99.0, value=10.0)
            unit = c3.number_input("每件净重 g（一袋/一罐/一包）", min_value=1.0, value=85.0)
            stock = c1.number_input("当前库存件数", min_value=0, value=0, step=1)
            min_units = c2.number_input("最低库存件数（到这个数就提醒）", min_value=0, value=2, step=1)
            if st.form_submit_button("保存"):
                if not name.strip() or not brand.strip():
                    st.error("名称和品牌必填。")
                else:
                    core.add_product(
                        name=name.strip(), brand=brand.strip(), category=category,
                        food_type=food_type, flavor=flavor.strip(),
                        purpose=purpose.strip() if category == "处方粮" else "",
                        kcal_per_100g=kcal, protein_pct=protein, fat_pct=fat,
                        fiber_pct=fiber, moisture_pct=moisture, unit_weight_g=unit,
                        stock_units=int(stock), min_units=int(min_units),
                    )
                    st.rerun()

    if all_products:
        with st.expander("调整库存 / 删除商品"):
            p = st.selectbox("商品", all_products, format_func=core.product_label)
            new_stock = st.number_input("库存件数", min_value=0, value=int(p["stock_units"]),
                                        step=1, key=f"stock_{p['id']}")
            c1, c2 = st.columns(2)
            if c1.button("更新库存"):
                core.set_stock(p["id"], int(new_stock))
                st.rerun()
            confirm = c2.checkbox("确认删除（会同时从所有配比中移除）")
            if c2.button("删除商品", disabled=not confirm):
                core.delete_product(p["id"])
                st.rerun()

# ================= 猫咪与配比 =================
elif page == "猫咪与配比":
    cats = core.list_cats()
    style.page_head("每日配比", "首页 / 每日配比",
                    "按体重与生理阶段估算每日热量，再按热量占比分配到每一款猫粮。")

    style.hero("Daily Plan", '今天吃多少，<span class="hl">算给你看</span>',
               "静息能量 RER 乘以阶段系数得到每日所需，再按各商品的热量占比折算成克数。",
               pills=[f'<b>{len(cats)}</b> 只猫', "干物质换算", "多猫分开记"],
               photo="cat-face.jpg")

    with st.expander("＋ 添加猫咪"):
        with st.form("add_cat", clear_on_submit=True):
            name = st.text_input("名字")
            weight = st.number_input("体重 kg（减重期填目标体重）", min_value=0.5,
                                     max_value=15.0, value=4.0, step=0.1)
            stage = st.selectbox("阶段", list(core.STAGE_FACTORS))
            if st.form_submit_button("保存") and name.strip():
                try:
                    core.add_cat(name.strip(), weight, stage)
                except sqlite3.IntegrityError:
                    st.error("这个名字已经存在。")
                else:
                    st.rerun()

    if not cats:
        style.empty("还没有猫咪", "展开上方「添加猫咪」开始。")
        st.stop()

    cat = st.selectbox("选择猫咪", cats,
                       format_func=lambda c: f"{c['name']}（{c['weight_kg']} kg，{c['stage']}）")
    total = core.daily_kcal(cat["weight_kg"], cat["stage"])
    plan = core.get_plan(cat["id"])
    style.stats([
        ("每日建议热量", f"{total:.0f}", "kcal", "起始估算，2–4 周按体况调整"),
        ("静息能量 RER", f"{core.rer(cat['weight_kg']):.0f}", "kcal",
         f"阶段系数 × {core.STAGE_FACTORS[cat['stage']]}"),
        ("体重", cat["weight_kg"], "kg", cat["stage"]),
        ("配比商品", len(plan), "款", ""),
    ])

    style.section("调整配比", "各商品热量占比合计应为 100%")
    products = core.list_products()
    if products:
        with st.form("plan_item"):
            c1, c2 = st.columns([3, 1])
            p = c1.selectbox("加入配比的商品", products, format_func=core.product_label)
            share = c2.number_input("热量占比 %", min_value=1.0, max_value=100.0,
                                    value=50.0, step=5.0)
            if st.form_submit_button("加入 / 更新占比"):
                core.set_plan_item(cat["id"], p["id"], share)
                st.rerun()
    else:
        style.note("商品库为空", "请先到「猫粮货架」添加商品。")

    if plan:
        result = core.compute_plan(total, plan)
        if abs(result["share_sum"] - 100) > 0.01:
            style.note(f"当前热量占比合计 {result['share_sum']:.0f}%",
                       "请调整为 100%，否则下面的克数会偏多或偏少。", "warn")
        kinds = {r["category"] for r in plan}
        if kinds == {"处方粮", "非处方粮"}:
            style.note("处方粮与非处方粮混喂",
                       "混喂会削弱处方粮的效果，多数处方粮要求单独喂食，请先确认兽医是否同意。", "warn")
        elif kinds == {"处方粮"}:
            style.note("处方粮喂食量以兽医医嘱为准", "下表仅供参考。")

        style.section("每日喂食量")
        meals = st.number_input("每天分几餐", min_value=1, max_value=8, value=3, step=1)
        df = pd.DataFrame(result["rows"])
        df["per_meal"] = df["grams"] / meals
        table(
            df[["label", "kcal_share", "kcal", "grams", "per_meal", "units"]]
            .round({"kcal": 0, "grams": 1, "per_meal": 1, "units": 2})
            .rename(columns={"label": "商品", "kcal_share": "热量占比", "kcal": "kcal/天",
                             "grams": "克/天", "per_meal": "克/餐", "units": "件/天"}),
            column_config={"热量占比": st.column_config.ProgressColumn(
                "热量占比", min_value=0, max_value=100, format="%.0f%%")},
        )

        c1, c2 = st.columns(2)
        by_type = df.groupby("food_type").agg(热量占比=("kcal_share", "sum"), 克数=("grams", "sum"))
        by_type["重量占比%"] = by_type["克数"] / by_type["克数"].sum() * 100
        by_type = by_type.round(1).reset_index().rename(columns={"food_type": "品类"})
        by_flavor = (df.groupby("flavor")["kcal_share"].sum().reset_index()
                     .rename(columns={"flavor": "口味", "kcal_share": "热量占比%"}))
        with c1:
            style.section("按品类")
            table(by_type)
        with c2:
            style.section("按口味")
            table(by_flavor)

        style.section("管理")
        with st.expander("移出配比 / 删除猫咪"):
            item = st.selectbox("配比中的商品", plan, format_func=core.product_label)
            if st.button("移出配比"):
                core.remove_plan_item(cat["id"], item["product_id"])
                st.rerun()
            if st.checkbox(f"确认删除 {cat['name']} 及其配比") and st.button("删除猫咪"):
                core.delete_cat(cat["id"])
                st.rerun()

# ================= 库存提醒 =================
elif page == "库存提醒":
    style.page_head("补货提醒", "首页 / 补货提醒",
                    "根据所有猫咪的配比推算每天消耗，在断粮之前提醒补货。")

    style.hero("Stock Alert", '快吃完了，<span class="hl">提前喊你</span>',
               "按天数而不是件数判断，几只猫吃同一款粮会合并计算每天用量。",
               pills=["逐款推算", "阈值可调", "合并多猫消耗"],
               photo="cat-wide.jpg")

    low_days = st.slider("剩余天数少于多少天时提醒", min_value=1, max_value=30, value=7)
    status = core.inventory_status(low_days)
    if not status:
        style.empty("暂无商品", "请先到「猫粮货架」添加商品。")
        st.stop()

    alerts = [s for s in status if s["reasons"]]
    soonest = min((s["days_left"] for s in status if s["days_left"] is not None), default=None)
    style.stats([
        ("需要补货", len(alerts), "款", f"提醒阈值 {low_days} 天"),
        ("商品总数", len(status), "款", ""),
        ("在配比中", sum(s["per_day_g"] > 0 for s in status), "款", ""),
        ("最快吃完", "—" if soonest is None else f"{soonest:.1f}",
         "" if soonest is None else "天", ""),
    ])

    style.section("提醒")
    for s in alerts:
        style.note(s["label"], "；".join(s["reasons"]), "warn")
    if not alerts:
        style.note("库存充足", f"没有到达最低库存、或 {low_days} 天内会吃完的商品。", "ok")

    style.section("全部库存")
    df = pd.DataFrame(status)
    df["days_left"] = df["days_left"].map(lambda d: "未在配比中" if pd.isna(d) else f"{d:.1f}")
    table(
        df[["label", "stock_units", "min_units", "per_day_g", "days_left"]]
        .round({"per_day_g": 1})
        .rename(columns={"label": "商品", "stock_units": "库存件数", "min_units": "最低库存",
                         "per_day_g": "每天消耗 g", "days_left": "预计可吃天数"})
    )

# ================= 处方粮优惠 =================
elif page == "处方粮优惠":
    style.page_head("优惠情报", "首页 / 优惠情报",
                    "从 sites.json 配置的站点抓取，或手动记录看到的优惠，方便比价囤货。")

    style.hero("Deals · US / UK / EU", '同一款处方粮，<span class="hl">哪里更划算</span>',
               "按地区与关键词检索历史记录，保留每次抓取的价格便于横向比较。",
               pills=["按地区筛选", "关键词检索", "保留历史价格"],
               photo="cat-hero.jpg")

    try:
        sites = deals.load_sites()
    except (OSError, ValueError) as exc:
        st.error(f"读取 sites.json 失败：{exc}")
        sites = []
    enabled = [s for s in sites if s.get("enabled")]

    all_deals = core.list_deals()
    latest = all_deals[0]["fetched_at"] if all_deals else ""
    style.stats([
        ("优惠记录", len(all_deals), "条", ""),
        ("已启用站点", len(enabled), f"/ {len(sites)}", "在 sites.json 中设置"),
        ("最近更新", latest[5:10] if latest else "—", "", f"{latest[:4]} · UTC" if latest else ""),
    ])

    if st.button("立即抓取", disabled=not enabled):
        with st.spinner(f"抓取中，站点之间间隔 {deals.DELAY_SECONDS} 秒……"):
            found, errors = deals.collect(sites)
        core.save_deals(found)
        st.success(f"获取 {len(found)} 条。")
        for e in errors:
            st.warning(e)

    style.section("查询")
    c1, c2 = st.columns(2)
    region = c1.selectbox("地区", ["全部", "US", "UK", "EU"])
    keyword = c2.text_input("关键词（如 renal、urinary、k/d）")
    rows = core.list_deals(None if region == "全部" else region, keyword.strip() or None)
    if rows:
        table(
            pd.DataFrame(rows)[["region", "site", "title", "price", "fetched_at", "url"]]
            .rename(columns={"region": "地区", "site": "站点", "title": "商品",
                             "price": "价格", "fetched_at": "抓取时间(UTC)", "url": "链接"}),
            column_config={"链接": st.column_config.LinkColumn()},
        )
    else:
        style.note("暂无优惠记录", "可以在下方手动添加，或在 sites.json 中启用站点后抓取。")

    style.section("手动记录")
    with st.expander("＋ 手动添加优惠"):
        with st.form("manual_deal", clear_on_submit=True):
            c1, c2 = st.columns(2)
            site = c1.text_input("站点")
            reg = c2.selectbox("地区", ["US", "UK", "EU"])
            title = st.text_input("商品与优惠说明")
            price = c1.text_input("价格")
            url = c2.text_input("链接")
            if st.form_submit_button("保存"):
                if not (site.strip() and title.strip() and url.startswith(("http://", "https://"))):
                    st.error("站点、说明必填，链接需以 http:// 或 https:// 开头。")
                else:
                    core.save_deals([{
                        "site": site.strip(), "region": reg, "title": title.strip(),
                        "price": price.strip(), "url": url.strip(),
                        "fetched_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                    }])
                    st.rerun()