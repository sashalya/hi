"""页面样式与可复用的展示组件。

商品页采用宠物用品电商的列表页结构：左侧分类筛选栏 + 右侧结果工具栏 + 白底细边框商品卡。
整体保持克制的电商观感，避免大色块拼贴与图标堆砌。
改配色只需修改 :root 里的颜色值。
"""
import base64
import html
from pathlib import Path

import streamlit as st

ASSET_DIR = Path(__file__).with_name("assets")

FONT_URL = (
    "https://fonts.googleapis.com/css2?"
    "family=Fraunces:opsz,wght@9..144,400;9..144,500;9..144,600;9..144,700"
    "&family=DM+Sans:wght@400;500;600;700"
    "&family=Noto+Serif+SC:wght@500;600;700"
    "&display=swap"
)

CSS = "@import url('" + FONT_URL + "');" + """
:root {
  --cream: #FBFAF7;
  --sand: #F4EFE8;
  --card: #FFFFFF;
  --ink: #26221E;
  --ink-soft: #4A423C;
  --muted: #8A8279;
  --line: #E7E2DA;
  --line-soft: #F1EDE6;

  --accent: #D9542B;
  --accent-deep: #B8431F;
  --accent-soft: #FBEDE6;
  --sage: #74866B;
  --sage-soft: #EFF3E8;
  --sage-bright: #9DB772;
  --blush: #F6D6CE;
  --butter: #FBE9B7;

  --radius: 10px;
  --serif: 'Fraunces', 'Noto Serif SC', 'Songti SC', Georgia, serif;
  --sans: 'DM Sans', 'PingFang SC', 'Microsoft YaHei', system-ui, sans-serif;
}

/* ---------- 全局 ---------- */
html, body, .stApp { font-family: var(--sans); color: var(--ink); }
.stApp p, .stApp label, .stApp li, .stApp input, .stApp textarea,
.stApp button, .stApp [data-baseweb="select"] div { font-family: var(--sans); }
.stApp { background: var(--card); }
[data-testid="stHeader"] { background: transparent; }
[data-testid="stDecoration"], [data-testid="stAppDeployButton"], footer { display: none !important; }
.block-container { max-width: 1240px; padding-top: .6rem; padding-bottom: 4rem; }
h1, h2, h3, h4 { font-family: var(--sans) !important; font-weight: 600 !important; color: var(--ink); letter-spacing: 0; }

/* ---------- 顶部公告条 ---------- */
.topbar {
  display: flex; align-items: center; justify-content: space-between; gap: 16px;
  background: var(--accent); color: #FFF6F1;
  padding: 9px 18px; margin: 0 -1rem 0;
  font-size: 13px; font-weight: 500;
}
.topbar .tb-left { display: flex; align-items: center; gap: 8px; }
.topbar .tb-right { opacity: .92; font-weight: 400; }

/* ---------- 站头导航（可点击按钮组） ---------- */
.site-head {
  display: flex; align-items: center; justify-content: space-between; gap: 24px;
  padding: 18px 0 8px; border-bottom: 1px solid var(--line); margin-bottom: 4px;
}
.site-brand { display: flex; align-items: baseline; gap: 10px; }
.brand { font-family: var(--serif); font-size: 30px; font-weight: 700; line-height: 1; color: var(--ink); }
.brand span { color: var(--accent); }
.brand-sub { font-size: 11px; letter-spacing: .18em; color: var(--muted); text-transform: uppercase; }
.site-nav { display: flex; align-items: center; gap: 26px; flex-wrap: wrap; }
.site-nav span { font-size: 14px; font-weight: 500; color: var(--ink-soft); }
.site-nav span.on { color: var(--accent); font-weight: 600; }

/* 导航按钮：去掉 Streamlit 按钮外观，做成文字导航 */
[data-testid="stMain"] .navbar-wrap .stButton > button {
  background: transparent; border: none; box-shadow: none;
  padding: 9px 4px; border-radius: 0; color: var(--ink-soft);
  font-size: 14px; font-weight: 500; border-bottom: 2px solid transparent;
  justify-content: flex-start;
}
[data-testid="stMain"] .navbar-wrap .stButton > button p { color: inherit; font-weight: inherit; }
[data-testid="stMain"] .navbar-wrap .stButton > button:hover {
  color: var(--accent-deep); border-bottom-color: #EADCD3; background: transparent;
}
[data-testid="stMain"] .navbar-wrap .stButton.nav-on > button {
  color: var(--accent); font-weight: 600; border-bottom-color: var(--accent);
}

/* 顶部导航（分段控件改造成文字导航） */
/* 关键：把承载导航的整块容器推到行尾，导航才不会浮在页面中间 */
[data-testid="stMain"] [data-testid="stElementContainer"]:has([data-testid="stButtonGroup"]),
[data-testid="stMain"] [data-testid="stVerticalBlock"] > div:has(> [data-testid="stButtonGroup"]) {
  display: flex; justify-content: flex-end; width: 100%;
}
[data-testid="stMain"] [data-testid="stButtonGroup"] {
  background: transparent; border: none; padding: 0;
}
/* 项间距：直接给每个按钮留左间距，不依赖容器 gap */
[data-testid="stMain"] [data-testid="stButtonGroup"] button {
  background: transparent !important; border: none !important; box-shadow: none !important;
  border-radius: 0 !important; padding: 0 0 3px !important;
  margin-left: 32px !important;
  color: var(--ink-soft) !important; font-size: 14px !important; font-weight: 500 !important;
  border-bottom: 2px solid transparent !important; min-height: 0;
  white-space: nowrap;
}
[data-testid="stMain"] [data-testid="stButtonGroup"] button:first-child { margin-left: 0 !important; }
[data-testid="stMain"] [data-testid="stButtonGroup"] button:hover { color: var(--accent-deep) !important; }
[data-testid="stMain"] [data-testid="stButtonGroup"] button[aria-checked="true"],
[data-testid="stMain"] [data-testid="stButtonGroup"] button[aria-pressed="true"],
[data-testid="stMain"] [data-testid="stButtonGroup"] button[data-selected="true"] {
  color: var(--accent) !important; font-weight: 600 !important;
  border-bottom: 2px solid var(--accent) !important; background: transparent !important;
}
[data-testid="stMain"] [data-testid="stButtonGroup"] button p { font-size: inherit !important; font-weight: inherit !important; }

/* 题头行：品牌与导航同一行 */
.brand-inline { display: flex; align-items: baseline; gap: 10px; white-space: nowrap; padding-top: 4px; }
[data-testid="stMain"] .headline-row [data-testid="stHorizontalBlock"] { align-items: center; }
.headline-rule { height: 1px; background: var(--line); margin: 2px 0 6px; }

/* ---------- 侧边栏 ---------- */
[data-testid="stSidebar"] { background: var(--card); border-right: 1px solid var(--line); }
[data-testid="stSidebar"] [role="radiogroup"] { gap: 2px; }
[data-testid="stSidebar"] [role="radiogroup"] label {
  width: 100%; padding: 9px 12px; margin: 0; border-radius: 8px; transition: background .15s ease;
}
[data-testid="stSidebar"] [role="radiogroup"] label:hover { background: var(--sand); }
[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) { background: var(--accent-soft); }
[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) p { color: var(--accent-deep); font-weight: 600; }
[data-testid="stSidebar"] [role="radiogroup"] label p { font-size: 14.5px; font-weight: 500; }
.side-title {
  font-size: 12px; font-weight: 700; letter-spacing: .12em; text-transform: uppercase;
  color: var(--muted); margin: 4px 0 10px;
}
.side-foot { font-size: 12px; line-height: 1.8; color: var(--muted); margin-top: 28px; padding-top: 16px; border-top: 1px solid var(--line); }

/* ---------- 页面标题 ---------- */
.page-head { padding: 26px 0 16px; border-bottom: 1px solid var(--line); margin-bottom: 22px; }
.crumb { font-size: 12.5px; color: var(--muted); margin-bottom: 8px; }
.crumb b { color: var(--ink-soft); font-weight: 500; }
.page-title { font-family: var(--sans); font-size: 30px; font-weight: 600; letter-spacing: -.01em; line-height: 1.25; margin: 0; }
.page-sub { font-size: 14px; color: var(--muted); margin-top: 8px; line-height: 1.7; max-width: 680px; }

/* ---------- 筛选栏 ---------- */
.filter-head {
  display: flex; align-items: center; justify-content: space-between;
  font-size: 15px; font-weight: 700; color: var(--ink);
  padding-bottom: 10px; border-bottom: 1px solid var(--line); margin-bottom: 12px;
}
.filter-group { font-size: 13px; font-weight: 700; color: var(--ink-soft); margin: 18px 0 6px; }
.filter-clear { font-size: 12px; color: var(--accent); font-weight: 500; }

/* Streamlit 复选框在筛选栏里收紧 */
[data-testid="stSidebar"] [data-testid="stCheckbox"] label,
[data-testid="stMain"] [data-testid="stCheckbox"] label { padding: 3px 0; }
[data-testid="stMain"] [data-testid="stCheckbox"] label p { font-size: 14px; color: var(--ink-soft); }

/* ---------- 工具栏 ---------- */
.toolbar {
  display: flex; align-items: center; justify-content: space-between; gap: 16px;
  margin: 0 0 18px;
}
.toolbar .count { font-size: 14px; color: var(--muted); }
.toolbar .count b { color: var(--ink); font-weight: 600; }

/* ---------- 商品卡 ---------- */
.prod-grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 22px; }
.prod {
  background: #fff; border: 1px solid var(--line); border-radius: var(--radius);
  display: flex; flex-direction: column; overflow: hidden;
  transition: border-color .18s ease, box-shadow .18s ease;
}
.prod:hover { border-color: #D9D2C7; box-shadow: 0 3px 14px rgba(38, 34, 30, .06); }
.prod-thumb {
  position: relative; height: 208px; display: grid; place-items: center;
  background: #FBFAF8; border-bottom: 1px solid var(--line-soft);
}
.prod-badge {
  position: absolute; top: 10px; left: 10px;
  background: #fff; border: 1px solid var(--accent); color: var(--accent-deep);
  font-size: 10.5px; font-weight: 700; letter-spacing: .06em; padding: 3px 8px; border-radius: 4px;
}
.prod-info { padding: 14px 16px 16px; display: flex; flex-direction: column; flex: 1; }
.prod-name {
  font-size: 14.5px; font-weight: 500; line-height: 1.5; color: var(--ink);
  display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; overflow: hidden;
  min-height: 44px;
}
.prod-spec { font-size: 12.5px; color: var(--muted); margin-top: 5px; line-height: 1.5; }
.prod-foot {
  margin-top: 12px; display: flex; align-items: flex-end; justify-content: space-between; gap: 10px;
}
.prod-price { font-size: 17px; font-weight: 700; color: var(--accent); line-height: 1.2; }
.prod-price small { font-size: 11px; font-weight: 500; color: var(--muted); margin-left: 3px; }
.prod-stock { font-size: 12px; color: var(--muted); }
.prod-stock.low { color: var(--accent-deep); font-weight: 600; }

/* 包装示意（纯 CSS 绘制，替代图标） */
.pack { position: relative; display: block; }
.pack.bag, .pack.pouch {
  width: 104px; height: 148px; background: #fff;
  border: 1px solid #ECE8E1; border-radius: 4px 4px 10px 10px;
  box-shadow: 0 2px 10px rgba(38, 34, 30, .07);
}
.pack.bag::before, .pack.pouch::before {
  content: ''; position: absolute; left: -1px; right: -1px; top: -1px; height: 34px;
  background: var(--band, #2F3B4A); border-radius: 4px 4px 0 0;
}
.pack.pouch { height: 138px; width: 100px; }
.pack.pouch::before { height: 22px; }
.pack.can {
  width: 97px; height: 116px; border-radius: 7px;
  background: linear-gradient(90deg, #E8E7E4 0%, #FAFAF8 28%, #F2F1EE 62%, #E4E3E0 100%);
  border: 1px solid #E2DFD9; box-shadow: 0 2px 10px rgba(38, 34, 30, .07);
}
.pack.can::before {
  content: ''; position: absolute; left: 0; right: 0; top: 0; height: 13px;
  background: var(--band, #9AA1A7); border-radius: 7px 7px 0 0;
}
.pack .pb {
  position: absolute; top: 9px; left: 0; right: 0; text-align: center;
  font-size: 9px; font-weight: 700; letter-spacing: .1em; color: #fff;
  text-transform: uppercase; padding: 0 6px; white-space: nowrap; overflow: hidden;
}
.pack.can .pb { top: 18px; color: #fff; }
.pack .pk { position: absolute; left: 0; right: 0; bottom: 12px; text-align: center; font-size: 9px; color: #9C948A; letter-spacing: .04em; }

/* ---------- 空状态 ---------- */
.empty {
  border: 1px solid var(--line); border-radius: var(--radius); background: #FBFAF8;
  padding: 44px 24px; text-align: center;
}
.empty-title { font-size: 15px; font-weight: 600; color: var(--ink); }
.empty-body { font-size: 13.5px; color: var(--muted); margin-top: 6px; }

/* ---------- 分页 ---------- */
.pager { display: flex; align-items: center; justify-content: center; gap: 8px; margin: 28px 0 4px; }
.pager .pg {
  min-width: 34px; height: 34px; padding: 0 10px; border: 1px solid var(--line); border-radius: 6px;
  display: grid; place-items: center; font-size: 13.5px; color: var(--ink-soft); background: #fff;
}
.pager .pg.on { background: var(--ink); border-color: var(--ink); color: #fff; font-weight: 600; }
.pager .pg.gap { border: none; background: transparent; color: var(--muted); }

/* ---------- 提示条 ---------- */
.note {
  background: #fff; border: 1px solid var(--line); border-left: 3px solid var(--accent);
  border-radius: 8px; padding: 14px 18px; margin-bottom: 10px;
}
.note.warn { border-left-color: var(--accent); background: #FFFBF9; }
.note.ok { border-left-color: var(--sage); background: #FBFDF8; }
.note-title { font-weight: 600; color: var(--ink); font-size: 14.5px; }
.note-body { font-size: 13.5px; line-height: 1.65; color: var(--muted); margin-top: 3px; }

/* ---------- 按钮 ---------- */
.stButton > button, [data-testid="stFormSubmitButton"] > button {
  background: #fff; color: var(--ink); border: 1px solid #D8D2C8;
  border-radius: 6px; padding: .42rem 1.1rem; font-weight: 500; font-size: 14px;
  transition: all .16s ease;
}
.stButton > button p, [data-testid="stFormSubmitButton"] > button p { color: inherit; font-weight: inherit; font-size: inherit; }
.stButton > button:hover, [data-testid="stFormSubmitButton"] > button:hover {
  border-color: var(--accent); color: var(--accent-deep); background: #fff;
}
.stButton > button:disabled { background: #F5F3EF; border-color: var(--line); color: #B5AEA4; }
[data-testid="stFormSubmitButton"] > button { background: var(--accent); border-color: var(--accent); color: #fff; }
[data-testid="stFormSubmitButton"] > button:hover { background: var(--accent-deep); border-color: var(--accent-deep); color: #fff; }

/* ---------- 输入框 ---------- */
[data-baseweb="input"], [data-baseweb="base-input"],
[data-baseweb="select"] > div, [data-baseweb="textarea"] {
  background: #fff !important; border-color: #DCD6CC !important; border-radius: 6px !important;
}
[data-testid="stWidgetLabel"] p { color: var(--ink-soft); font-size: 13px; font-weight: 500; }

/* ---------- 折叠面板 / 表单 ---------- */
[data-testid="stExpander"] details { background: #fff; border: 1px solid var(--line); border-radius: 8px; }
[data-testid="stExpander"] summary { padding: 14px 18px; }
[data-testid="stExpander"] summary p { font-weight: 600; font-size: 14.5px; }
[data-testid="stExpander"] summary:hover { color: var(--accent-deep); }
[data-testid="stForm"] { background: #fff; border: 1px solid var(--line); border-radius: 8px; padding: 18px 20px; }
[data-testid="stExpander"] [data-testid="stForm"] { background: transparent; border: none; padding: 0; }

/* ---------- 标签页 ---------- */
.stTabs [data-baseweb="tab-list"] { gap: 22px; border-bottom: 1px solid var(--line); }
.stTabs [data-baseweb="tab"] { background: transparent; padding: 8px 0; height: auto; }
.stTabs [data-baseweb="tab"] p { font-size: 14.5px; font-weight: 500; color: var(--muted); }
.stTabs [aria-selected="true"] p { color: var(--ink); font-weight: 600; }
.stTabs [data-baseweb="tab-highlight"] { background: var(--ink); height: 2px; }
.stTabs [data-baseweb="tab-border"] { display: none; }

/* ---------- 表格 ---------- */
[data-testid="stDataFrame"] { background: #fff; border: 1px solid var(--line); border-radius: 8px; overflow: hidden; }
[data-testid="stAlert"] { border-radius: 8px; }

/* ---------- 分节标题 ---------- */
.section { display: flex; align-items: baseline; justify-content: space-between; gap: 12px; margin: 34px 0 14px; }
.section-title { font-size: 18px; font-weight: 600; color: var(--ink); }
.section-note { font-size: 13px; color: var(--muted); }

/* ---------- 统计小卡 ---------- */
.stats { display: grid; grid-template-columns: repeat(auto-fit, minmax(180px, 1fr)); gap: 14px; margin-bottom: 8px; }
.stat { background: #fff; border: 1px solid var(--line); border-radius: 8px; padding: 16px 18px; }
.stat-label { font-size: 12.5px; color: var(--muted); }
.stat-value { font-size: 24px; font-weight: 700; line-height: 1.2; margin-top: 6px; color: var(--ink); }
.stat-value small { font-size: 12.5px; color: var(--muted); margin-left: 4px; font-weight: 500; }
.stat-hint { font-size: 12px; color: var(--muted); margin-top: 4px; }
.stat.dark { background: var(--ink); border-color: var(--ink); }
.stat.dark .stat-value { color: #fff; }
.stat.dark .stat-label, .stat.dark .stat-hint, .stat.dark small { color: #BEB6AC; }
.stat.accent { background: var(--accent-soft); border-color: #F0DACF; }
.stat.accent .stat-value { color: var(--accent-deep); }

/* ---------- 主视觉：色块拼贴 + 圆形猫猫照 ---------- */
.hero {
  position: relative; overflow: hidden; margin: 10px 0 26px;
  background: var(--sand); border-radius: 26px;
  padding: 46px 50px 48px; min-height: 372px;
}
.hero .blob { position: absolute; border-radius: 50%; pointer-events: none; }
.hero .blob-sage { width: 560px; height: 560px; right: -150px; top: -180px; background: var(--sage-bright); opacity: .92; }
.hero .blob-blush { width: 380px; height: 380px; right: 130px; bottom: -230px; background: var(--blush); opacity: .95; }
.hero .blob-dot { width: 116px; height: 116px; left: 46%; top: 30%; background: var(--butter); opacity: .5; }
.hero .hero-copy { position: relative; z-index: 2; max-width: 520px; }
.hero .eyebrow {
  display: inline-block; background: var(--accent); color: #fff;
  font-size: 11px; font-weight: 700; letter-spacing: .12em; text-transform: uppercase;
  padding: 6px 14px; border-radius: 999px; margin-bottom: 18px;
}
.hero .hero-title {
  font-family: var(--serif); font-size: 48px; font-weight: 700; line-height: 1.08;
  letter-spacing: -.025em; color: var(--ink);
}
.hero .hero-title .hl { color: var(--accent); }
.hero .hero-sub { font-size: 14.5px; line-height: 1.75; color: var(--ink-soft); max-width: 400px; margin: 14px 0 20px; }
.hero .hero-pills { display: flex; flex-wrap: wrap; gap: 9px; }
.hero .hero-pill {
  background: #fff; border: 1px solid var(--line); border-radius: 999px;
  padding: 8px 15px; font-size: 12.5px; color: var(--ink-soft);
}
.hero .hero-pill b { color: var(--accent-deep); font-weight: 700; }
.hero .hero-photo {
  position: absolute; z-index: 2; right: 34px; bottom: 0;
  width: 372px; height: 372px; border-radius: 50%; overflow: hidden;
  border: 8px solid #FFFDFA; box-shadow: 0 18px 44px rgba(38, 34, 30, .18);
}
.hero .hero-photo img { width: 100%; height: 100%; object-fit: cover; object-position: 58% 42%; display: block; }
.hero .photo-tag {
  position: absolute; z-index: 3; right: 340px; bottom: 38px;
  background: #FFFDFA; border-radius: 14px; padding: 9px 15px;
  box-shadow: 0 6px 18px rgba(38, 34, 30, .08); font-size: 12px; color: var(--ink-soft);
  max-width: 186px; line-height: 1.55;
}
.hero .photo-tag b { display: block; color: var(--ink); font-size: 13px; margin-bottom: 2px; }

@media (max-width: 1080px) {
  .prod-grid { grid-template-columns: repeat(2, 1fr); }
  .hero { padding: 36px 30px; min-height: auto; }
  .hero .hero-title { font-size: 38px; }
  .hero .hero-photo { width: 268px; height: 268px; right: 20px; }
  .hero .hero-copy { max-width: 100%; }
  .hero .photo-tag { display: none; }
  .site-head { flex-direction: column; align-items: flex-start; gap: 6px; }
}
@media (max-width: 720px) {
  .prod-grid { grid-template-columns: 1fr; }
  .hero .hero-photo { display: none; }
  .hero .hero-title { font-size: 30px; }
  .site-nav { gap: 16px; }
  .page-title { font-size: 24px; }
  .topbar { font-size: 12px; }
  .topbar .tb-right { display: none; }
}
"""


def _e(text) -> str:
    return html.escape(str(text))


def _html(markup: str):
    st.markdown(markup, unsafe_allow_html=True)


def image_data(name: str, mime: str = "image/jpeg") -> str:
    """把本地图片转成 data URI，避免静态资源路径差异。"""
    path = ASSET_DIR / name
    if not path.exists():
        return ""
    b64 = base64.b64encode(path.read_bytes()).decode("ascii")
    return f"data:{mime};base64,{b64}"


def apply():
    _html(f"<style>{CSS}</style>")


def brand():
    _html('<div class="brand">Purr<span>.</span>Pantry</div>'
          '<div class="brand-sub">猫咪饮食管理</div>')


def topbar(text: str, right: str = ""):
    right_html = f'<div class="tb-right">{_e(right)}</div>' if right else ""
    _html(f'<div class="topbar"><div class="tb-left">{_e(text)}</div>{right_html}</div>')


def site_head(nav_items=None, active: str = ""):
    """站头：只渲染行内品牌（放在左列），导航由 app 用分段控件渲染在右列。"""
    _html('<div class="brand-inline">'
          '<div class="brand">Purr<span>.</span>Pantry</div>'
          '<div class="brand-sub">猫咪饮食管理</div></div>')


def side_foot(lines):
    _html('<div class="side-foot">' + "<br>".join(_e(x) for x in lines) + "</div>")


def headline_rule():
    _html('<div class="headline-rule"></div>')


def side_title(text: str):
    _html(f'<div class="side-title">{_e(text)}</div>')


def page_head(title: str, crumb: str = "", sub: str = ""):
    crumb_html = f'<div class="crumb">{crumb}</div>' if crumb else ""
    sub_html = f'<div class="page-sub">{_e(sub)}</div>' if sub else ""
    _html(f'<div class="page-head">{crumb_html}'
          f'<h1 class="page-title">{_e(title)}</h1>{sub_html}</div>')


def filter_head(title: str, note: str = ""):
    note_html = f'<span class="filter-clear">{_e(note)}</span>' if note else ""
    _html(f'<div class="filter-head"><span>{_e(title)}</span>{note_html}</div>')


def filter_group(text: str):
    _html(f'<div class="filter-group">{_e(text)}</div>')


def hero(eyebrow: str, title: str, subtitle: str = "", pills=None, tag=None,
         photo: str = "cat-hero.jpg"):
    """主视觉：左侧文案，右侧圆形猫猫照，背后是柔和绿与柔粉色块。

    title 允许内联 HTML（用 .hl 包住要强调的词），其余参数按纯文本转义。
    """
    pills_html = ""
    if pills:
        pills_html = '<div class="hero-pills">' + "".join(
            f'<div class="hero-pill">{p}</div>' for p in pills) + "</div>"
    # tag 支持两种写法：纯文字，或 (标题, 说明) 二元组
    tag_html = ""
    if tag:
        if isinstance(tag, (tuple, list)) and len(tag) >= 2:
            tag_html = f'<div class="photo-tag"><b>{_e(tag[0])}</b>{_e(tag[1])}</div>'
        else:
            tag_html = f'<div class="photo-tag"><b>{_e(tag)}</b></div>'
    uri = image_data(photo) if photo else ""
    photo_html = (f'<div class="hero-photo"><img src="{uri}" alt="猫猫照片"></div>'
                  if uri else "")
    _html('<div class="hero">'
          '<div class="blob blob-sage"></div>'
          '<div class="blob blob-blush"></div>'
          '<div class="blob blob-dot"></div>'
          '<div class="hero-copy">'
          f'<div class="eyebrow">{_e(eyebrow)}</div>'
          f'<div class="hero-title">{title}</div>'
          f'<div class="hero-sub">{_e(subtitle)}</div>'
          f'{pills_html}</div>'
          f'{tag_html}{photo_html}</div>')


def stats(items):
    """items: [(标签, 数值, 单位, 说明), ...]，第一张深色、第二张浅色强调。"""
    cards = []
    for i, (label, value, unit, hint) in enumerate(items):
        unit_html = f"<small>{_e(unit)}</small>" if unit else ""
        hint_html = f'<div class="stat-hint">{_e(hint)}</div>' if hint else ""
        cls = "stat dark" if i == 0 else ("stat accent" if i == 1 else "stat")
        cards.append(f'<div class="{cls}"><div class="stat-label">{_e(label)}</div>'
                     f'<div class="stat-value">{_e(value)}{unit_html}</div>{hint_html}</div>')
    _html('<div class="stats">' + "".join(cards) + "</div>")


BAND = {"干粮": ("bag", "#2F3B4A"), "罐头": ("can", "#9AA1A7"), "餐包": ("pouch", "#6D7A62")}


def product_card(p) -> str:
    shape, band = BAND.get(p["food_type"], ("bag", "#2F3B4A"))
    badge = '<div class="prod-badge">处方粮</div>' if p["category"] == "处方粮" else ""
    spec = " · ".join(x for x in (p["food_type"], p["flavor"], f"{p['unit_weight_g']:g} g") if x)
    low = p["stock_units"] <= p["min_units"]
    return (
        '<div class="prod">'
        f'<div class="prod-thumb">{badge}'
        f'<div class="pack {shape}" style="--band:{band}">'
        f'<span class="pb">{_e(p["brand"])}</span>'
        f'<span class="pk">{_e(p["food_type"])}</span></div>'
        '</div>'
        '<div class="prod-info">'
        f'<div class="prod-name">{_e(p["name"])}</div>'
        f'<div class="prod-spec">{_e(spec)}</div>'
        '<div class="prod-foot">'
        f'<div class="prod-price">{p["kcal_per_100g"]:g}<small>kcal/100g</small></div>'
        f'<div class="prod-stock{" low" if low else ""}">库存 {_e(p["stock_units"])}</div>'
        '</div></div></div>'
    )


def product_grid(rows, columns: int = 3):
    cards = "".join(product_card(p) for p in rows)
    _html(f'<div class="prod-grid" style="grid-template-columns:repeat({columns},1fr)">{cards}</div>')


def empty(title: str, body: str = ""):
    body_html = f'<div class="empty-body">{_e(body)}</div>' if body else ""
    _html(f'<div class="empty"><div class="empty-title">{_e(title)}</div>{body_html}</div>')


def toolbar(count_text: str, total: int = 0):
    _html(f'<div class="toolbar"><div class="count">{count_text}</div></div>')


def section(title: str, note: str = "", kicker: str = ""):
    note_html = f'<div class="section-note">{_e(note)}</div>' if note else ""
    _html(f'<div class="section"><div class="section-title">{_e(title)}</div>{note_html}</div>')


def note(title: str, body: str = "", kind: str = "info"):
    """kind: info（主色）/ warn（橙红）/ ok（灰绿）"""
    body_html = f'<div class="note-body">{_e(body)}</div>' if body else ""
    _html(f'<div class="note {_e(kind)}"><div class="note-title">{_e(title)}</div>{body_html}</div>')