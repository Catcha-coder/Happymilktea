
import streamlit as st
import pandas as pd
import os
import uuid
import json
import hmac
from google import genai
from google.genai import types
from supabase import create_client, Client
from datetime import datetime
from zoneinfo import ZoneInfo

# Múi giờ Việt Nam (UTC+7)
VN_TZ = ZoneInfo("Asia/Ho_Chi_Minh")
GEMINI_MODEL = "gemini-3.5-flash-lite"

# ============================================
# 1. PAGE CONFIGURATION
# ============================================

st.set_page_config(
    page_title="Happy Milk Tea POS",
    page_icon="🧋",
    layout="wide",
    initial_sidebar_state="expanded"
)

IMAGE_FOLDER = "images"

# ============================================
# 2. CSS DESIGN
# ============================================

st.markdown("""
<style>
.stApp {
    background-color: #FFF9F3;
}

h1, h2, h3 {
    color: #81492D;
}

.main-header {
    background: linear-gradient(120deg, #F5D8B8, #FFF0DF);
    padding: 25px;
    border-radius: 18px;
    text-align: center;
    margin-bottom: 20px;
}

.main-header h1 {
    font-size: 38px;
    color: #754020;
    margin: 0;
}

.main-header p {
    color: #8B5A3C;
    font-size: 16px;
}

.product-card {
    background: white;
    border: 1px solid #EAD6C3;
    border-radius: 14px;
    padding: 12px;
    text-align: center;
    min-height: 90px;
}

.price {
    color: #B74725;
    font-size: 19px;
    font-weight: bold;
}

div.stButton > button {
    background-color: #A96640;
    color: white;
    border-radius: 10px;
    border: none;
    font-weight: bold;
}

div.stButton > button:hover {
    background-color: #754020;
    color: white;
}

[data-testid="stMetric"] {
    background: white;
    border: 1px solid #EAD6C3;
    padding: 15px;
    border-radius: 12px;
}



/* ===== Typography & readability improvements ===== */
html, body, [class*="css"], .stApp,
.stMarkdown, .stText, p, li, label, span, div {
    text-rendering: optimizeLegibility;
}

.stApp,
[data-testid="stAppViewContainer"],
[data-testid="stMain"] {
    color: #29211D !important;
}

/* Main content text */
.stMarkdown p,
.stMarkdown li,
.stText,
[data-testid="stCaptionContainer"],
[data-testid="stMarkdownContainer"] {
    color: #332923;
    font-size: 16px;
    line-height: 1.6;
    font-weight: 450;
}

/* Stronger, clearer headings */
h1, h2, h3, h4,
[data-testid="stHeader"] h1,
[data-testid="stHeader"] h2,
[data-testid="stHeader"] h3 {
    color: #63351F !important;
    font-weight: 700 !important;
    letter-spacing: -0.2px;
}

/* Form labels, widgets and helper text */
[data-testid="stWidgetLabel"] p,
[data-testid="stWidgetLabel"],
.stSelectbox label,
.stTextInput label,
.stNumberInput label,
.stTextArea label,
.stRadio label,
.stCheckbox label,
.stMultiSelect label {
    color: #332923 !important;
    font-weight: 600 !important;
    font-size: 15px !important;
}

[data-testid="stCaptionContainer"] p,
.stMarkdown small,
small {
    color: #62564F !important;
    font-size: 13px;
}

input, textarea,
[data-baseweb="select"] > div,
[data-baseweb="input"] > div {
    color: #29211D !important;
    background-color: #FFFFFF !important;
    border-color: #BDA895 !important;
    font-size: 15px !important;
}

input::placeholder, textarea::placeholder {
    color: #6B625D !important;
    opacity: 1 !important;
}

/* Sidebar contrast */
[data-testid="stSidebar"] {
    background-color: #F5EBDD;
}
[data-testid="stSidebar"] p,
[data-testid="stSidebar"] span,
[data-testid="stSidebar"] label,
[data-testid="stSidebar"] .stMarkdown {
    color: #332923 !important;
}

/* Chatbot readability */
[data-testid="stChatMessage"] {
    border: 1px solid #E2D2C3;
    border-radius: 12px;
}
[data-testid="stChatMessage"] p,
[data-testid="stChatMessage"] li {
    color: #29211D !important;
    font-size: 16px !important;
    line-height: 1.65 !important;
}
[data-testid="stChatInput"] textarea {
    color: #29211D !important;
    font-size: 16px !important;
}

/* Tables and metrics */
[data-testid="stDataFrame"],
[data-testid="stTable"] {
    color: #29211D !important;
}
[data-testid="stMetricLabel"] {
    color: #62564F !important;
    font-weight: 600 !important;
}
[data-testid="stMetricValue"] {
    color: #63351F !important;
    font-weight: 700 !important;
}

/* Buttons: maintain strong contrast */
div.stButton > button,
[data-testid="stDownloadButton"] button {
    color: #FFFFFF !important;
    font-weight: 650 !important;
    font-size: 15px !important;
}

/* ===== Consistent high-contrast controls across all pages ===== */
/* Text inputs, phone/name fields, number inputs and text areas */
[data-testid="stTextInput"] input,
[data-testid="stNumberInput"] input,
[data-testid="stTextArea"] textarea,
[data-testid="stDateInput"] input,
[data-testid="stTimeInput"] input {
    color: #211A16 !important;
    -webkit-text-fill-color: #211A16 !important;
    background: #FFFFFF !important;
    border: 1px solid #8F7664 !important;
    border-radius: 8px !important;
    opacity: 1 !important;
}

[data-testid="stTextInput"] input::placeholder,
[data-testid="stTextArea"] textarea::placeholder {
    color: #65564D !important;
    -webkit-text-fill-color: #65564D !important;
    opacity: 1 !important;
}

/* Select boxes: keep the closed control light with dark readable text */
[data-testid="stSelectbox"] [data-baseweb="select"],
[data-testid="stMultiSelect"] [data-baseweb="select"],
[data-testid="stSelectbox"] [data-baseweb="select"] > div,
[data-testid="stMultiSelect"] [data-baseweb="select"] > div,
[data-testid="stSelectbox"] [role="combobox"],
[data-testid="stMultiSelect"] [role="combobox"] {
    background: #FFFFFF !important;
    background-color: #FFFFFF !important;
    color: #211A16 !important;
    -webkit-text-fill-color: #211A16 !important;
    border-color: #8F7664 !important;
    opacity: 1 !important;
}

[data-testid="stSelectbox"] [data-baseweb="select"] *,
[data-testid="stMultiSelect"] [data-baseweb="select"] * {
    color: #211A16 !important;
    -webkit-text-fill-color: #211A16 !important;
    opacity: 1 !important;
}

/* Dropdown popup: BaseWeb renders this in a portal outside the widget.
   Explicitly override dark menu surfaces and all option states. */
[data-baseweb="popover"],
[data-baseweb="popover"] > div,
[data-baseweb="popover"] [data-baseweb="menu"],
[data-baseweb="menu"],
[role="listbox"] {
    background: #FFFFFF !important;
    background-color: #FFFFFF !important;
    color: #211A16 !important;
    border-color: #D7C4B3 !important;
    opacity: 1 !important;
}

[data-baseweb="popover"] [role="option"],
[data-baseweb="menu"] [role="option"],
[role="listbox"] [role="option"],
[role="option"] {
    background: #FFFFFF !important;
    background-color: #FFFFFF !important;
    color: #211A16 !important;
    -webkit-text-fill-color: #211A16 !important;
    opacity: 1 !important;
}

[data-baseweb="popover"] [role="option"]:hover,
[data-baseweb="popover"] [role="option"][aria-selected="true"],
[data-baseweb="menu"] [role="option"]:hover,
[data-baseweb="menu"] [role="option"][aria-selected="true"],
[role="listbox"] [role="option"]:hover,
[role="listbox"] [role="option"][aria-selected="true"] {
    background: #F3E4D6 !important;
    background-color: #F3E4D6 !important;
    color: #211A16 !important;
    -webkit-text-fill-color: #211A16 !important;
}

[data-baseweb="popover"] *,
[data-baseweb="menu"] *,
[role="listbox"] * {
    color: #211A16 !important;
    -webkit-text-fill-color: #211A16 !important;
}

/* Radio buttons, checkboxes and form instructions */
[data-testid="stRadio"] label,
[data-testid="stCheckbox"] label,
[data-testid="stToggle"] label,
[data-testid="stWidgetLabel"] p,
[data-testid="stForm"] label {
    color: #29211D !important;
    opacity: 1 !important;
}

/* Tabs, expanders and links */
button[data-baseweb="tab"] p,
button[data-baseweb="tab"] span,
[data-testid="stExpander"] summary,
[data-testid="stExpander"] summary p,
.stMarkdown a {
    color: #63351F !important;
    font-weight: 650 !important;
}

.stMarkdown a {
    text-decoration: underline;
}

/* Status messages: force both outer alerts and nested Streamlit containers to use a warm light theme. */
[data-testid="stAlert"],
[data-testid="stAlert"] > div,
[data-testid="stAlert"] [data-testid="stAlertContent"],
[data-testid="stAlert"] [data-testid="stMarkdownContainer"],
[data-testid="stNotification"],
[data-testid="stNotification"] > div {
    background: #FFF1E5 !important;
    background-color: #FFF1E5 !important;
    border-color: #CDA98E !important;
    border-radius: 10px !important;
    box-shadow: none !important;
}
[data-testid="stAlert"] *,
[data-testid="stAlert"] p,
[data-testid="stAlert"] span,
[data-testid="stAlert"] li,
[data-testid="stAlert"] label,
[data-testid="stNotification"] *,
[data-testid="stNotification"] p {
    color: #29211D !important;
    -webkit-text-fill-color: #29211D !important;
    opacity: 1 !important;
}
[data-testid="stAlert"] [data-testid="stMarkdownContainer"] *,
[data-testid="stNotification"] [data-testid="stMarkdownContainer"] * {
    background: transparent !important;
    background-color: transparent !important;
    color: #29211D !important;
    -webkit-text-fill-color: #29211D !important;
}
[data-testid="stAlert"] svg,
[data-testid="stNotification"] svg {
    fill: #81492D !important;
    color: #81492D !important;
}
[data-testid="stSidebar"] [data-testid="stAlert"],
[data-testid="stSidebar"] [data-testid="stAlert"] > div,
[data-testid="stSidebar"] [data-testid="stAlert"] [data-testid="stMarkdownContainer"] {
    background: #FFF7EF !important;
    background-color: #FFF7EF !important;
}
[data-testid="stSidebar"] [data-testid="stAlert"] *,
[data-testid="stSidebar"] [data-testid="stAlert"] p,
[data-testid="stSidebar"] [data-testid="stAlert"] span {
    color: #29211D !important;
    -webkit-text-fill-color: #29211D !important;
}

/* Data editor and dataframe text */
[data-testid="stDataFrame"] *,
[data-testid="stDataEditor"] * {
    color: #29211D !important;
}

/* Disabled controls should remain legible */
input:disabled,
textarea:disabled,
button:disabled {
    color: #5F554F !important;
    -webkit-text-fill-color: #5F554F !important;
    opacity: 0.85 !important;
}

</style>
""", unsafe_allow_html=True)

# ============================================
# 3. MENU DATA
# ============================================

MENU = {
    "Trà sữa truyền thống": {
        "price": 30000,
        "image": "tra_sua_truyen_thong.jpg",
        "emoji": "🧋"
    },
    "Trà sữa trân châu đường đen": {
        "price": 35000,
        "image": "tra_sua_duong_den.jpg",
        "emoji": "🥤"
    },
    "Trà sữa matcha": {
        "price": 35000,
        "image": "tra_sua_matcha.jpg",
        "emoji": "🍵"
    },
    "Trà sữa socola": {
        "price": 35000,
        "image": "tra_sua_socola.jpg",
        "emoji": "🍫"
    },
    "Trà sữa khoai môn": {
        "price": 35000,
        "image": "tra_sua_khoai_mon.jpg",
        "emoji": "🧋"
    },
    "Trà sữa ô long": {
        "price": 32000,
        "image": "tra_sua_o_long.jpg",
        "emoji": "🥤"
    },
    "Trà đào": {
        "price": 30000,
        "image": "tra_dao.jpg",
        "emoji": "🍑"
    },
    "Trà vải": {
        "price": 30000,
        "image": "tra_vai.jpg",
        "emoji": "🍹"
    },
    "Trà chanh": {
        "price": 25000,
        "image": "tra_chanh.jpg",
        "emoji": "🍋"
    },
    "Trà dâu": {
        "price": 30000,
        "image": "tra_dau.jpg",
        "emoji": "🍓"
    }
}

# ============================================
# 4. TOPPING DATA
# ============================================

TOPPINGS = {
    "Trân châu đen": {
        "price": 5000,
        "image": "tran_chau_den.jpg",
        "emoji": "⚫"
    },
    "Trân châu trắng": {
        "price": 7000,
        "image": "tran_chau_trang.jpg",
        "emoji": "⚪"
    },
    "Pudding": {
        "price": 5000,
        "image": "pudding.jpg",
        "emoji": "🍮"
    },
    "Thạch phô mai": {
        "price": 7000,
        "image": "thach_pho_mai.jpg",
        "emoji": "🧀"
    },
    "Kem cheese": {
        "price": 10000,
        "image": "kem_cheese.jpg",
        "emoji": "🥛"
    },
    "Flan": {
        "price": 8000,
        "image": "flan.jpg",
        "emoji": "🍮"
    },
    "Thạch trái cây": {
        "price": 5000,
        "image": "thach_trai_cay.jpg",
        "emoji": "🍬"
    }
}

SIZE_PRICE = {
    "M": 0,
    "L": 5000,
    "XL": 10000
}


# ============================================
# 5. INVENTORY CONFIGURATION
# ============================================

# Supabase is the only persistent database. Configure SUPABASE_URL and
# SUPABASE_KEY (preferably the service_role key) in Streamlit Secrets.


# Initial demo stock. The database is seeded only when an ingredient
# does not already exist, so restarting the app will not reset stock.
INITIAL_INVENTORY = [
    ("Trà đen", 5000, "g", 500, 120),
    ("Bột sữa", 5000, "g", 500, 180),
    ("Đường", 5000, "g", 500, 25),
    ("Trân châu đen", 3000, "phần", 300, 800),
    ("Trân châu trắng", 2000, "phần", 200, 900),
    ("Bột matcha", 1000, "g", 150, 650),
    ("Bột cacao", 1200, "g", 150, 250),
    ("Bột khoai môn", 1500, "g", 200, 220),
    ("Trà ô long", 3000, "g", 300, 160),
    ("Syrup đào", 3000, "ml", 300, 90),
    ("Syrup vải", 3000, "ml", 300, 95),
    ("Syrup chanh", 2500, "ml", 250, 70),
    ("Syrup dâu", 3000, "ml", 300, 100),
    ("Syrup đường đen", 3000, "ml", 300, 110),
    ("Pudding", 300, "phần", 30, 1200),
    ("Thạch phô mai", 300, "phần", 30, 1600),
    ("Kem cheese", 300, "phần", 30, 2200),
    ("Flan", 300, "phần", 30, 1800),
    ("Thạch trái cây", 300, "phần", 30, 1000),
    ("Ly nhựa", 2000, "cái", 200, 700),
]

# Ingredient consumption for one size-M drink. Values are illustrative
# operating assumptions and can be adjusted to match the shop's recipes.
DRINK_RECIPES = {
    "Trà sữa truyền thống": {"Trà đen": 8, "Bột sữa": 25, "Đường": 15},
    "Trà sữa trân châu đường đen": {
        "Trà đen": 8, "Bột sữa": 25, "Đường": 10,
        "Syrup đường đen": 20, "Trân châu đen": 1
    },
    "Trà sữa matcha": {"Bột matcha": 8, "Bột sữa": 25, "Đường": 15},
    "Trà sữa socola": {"Bột cacao": 10, "Bột sữa": 25, "Đường": 15},
    "Trà sữa khoai môn": {"Bột khoai môn": 20, "Bột sữa": 25, "Đường": 15},
    "Trà sữa ô long": {"Trà ô long": 8, "Bột sữa": 25, "Đường": 15},
    "Trà đào": {"Trà đen": 8, "Syrup đào": 25, "Đường": 10},
    "Trà vải": {"Trà đen": 8, "Syrup vải": 25, "Đường": 10},
    "Trà chanh": {"Trà đen": 8, "Syrup chanh": 20, "Đường": 10},
    "Trà dâu": {"Trà đen": 8, "Syrup dâu": 25, "Đường": 10},
}

TOPPING_INVENTORY = {
    "Trân châu đen": "Trân châu đen",
    "Trân châu trắng": "Trân châu trắng",
    "Pudding": "Pudding",
    "Thạch phô mai": "Thạch phô mai",
    "Kem cheese": "Kem cheese",
    "Flan": "Flan",
    "Thạch trái cây": "Thạch trái cây",
}

SIZE_CONSUMPTION_FACTOR = {"M": 1.0, "L": 1.2, "XL": 1.4}


@st.cache_resource
def get_supabase_client() -> Client:
    """Create one reusable Supabase client from Streamlit Secrets or env vars."""
    try:
        supabase_url = st.secrets.get("SUPABASE_URL", os.getenv("SUPABASE_URL", ""))
        supabase_key = st.secrets.get("SUPABASE_KEY", os.getenv("SUPABASE_KEY", ""))
    except Exception:
        supabase_url = os.getenv("SUPABASE_URL", "")
        supabase_key = os.getenv("SUPABASE_KEY", "")

    if not supabase_url or not supabase_key:
        raise RuntimeError(
            "Chưa cấu hình SUPABASE_URL hoặc SUPABASE_KEY. "
            "Hãy thêm hai biến này trong Streamlit Cloud → Settings → Secrets."
        )
    return create_client(supabase_url, supabase_key)


def initialize_inventory_db():
    """Seed initial ingredients without overwriting existing Supabase stock."""
    client = get_supabase_client()
    now = datetime.now(VN_TZ).strftime("%Y-%m-%d %H:%M:%S")
    seed_rows = [
        {
            "ingredient": ingredient,
            "quantity": quantity,
            "unit": unit,
            "min_stock": min_stock,
            "unit_cost": unit_cost,
            "updated_at": now,
        }
        for ingredient, quantity, unit, min_stock, unit_cost in INITIAL_INVENTORY
    ]
    # ignore_duplicates=True means existing stock and costs are never reset.
    client.table("inventory").upsert(
        seed_rows, on_conflict="ingredient", ignore_duplicates=True
    ).execute()


def save_invoice(invoice):
    """Persist an invoice as JSONB in Supabase."""
    get_supabase_client().table("sales_invoices").insert({
        "invoice_code": invoice["Mã hóa đơn"],
        "created_at": invoice["Thời gian"],
        "total": float(invoice["Tổng tiền"]),
        "payload": invoice,
    }).execute()


def load_saved_invoices():
    """Load invoices in chronological insertion order."""
    response = (
        get_supabase_client().table("sales_invoices")
        .select("payload").order("invoice_code", desc=False).execute()
    )
    return [row["payload"] for row in (response.data or []) if row.get("payload")]


def get_latest_invoice_number():
    response = (
        get_supabase_client().table("sales_invoices")
        .select("invoice_code").order("invoice_code", desc=True).limit(1).execute()
    )
    if not response.data:
        return 0
    try:
        return int(response.data[0]["invoice_code"].replace("HD", ""))
    except (TypeError, ValueError, AttributeError):
        return 0


def get_inventory_rows():
    response = (
        get_supabase_client().table("inventory")
        .select("ingredient,quantity,unit,min_stock,unit_cost,updated_at")
        .order("ingredient").execute()
    )
    return response.data or []

def get_unit_cost_map():
    """Return the latest ingredient cost per stock unit, in VND."""
    return {
        row["ingredient"]: float(row["unit_cost"])
        for row in get_inventory_rows()
    }


def update_ingredient_unit_cost(ingredient, unit_cost):
    if unit_cost < 0:
        raise ValueError("Giá vốn không thể âm.")
    now = datetime.now(VN_TZ).strftime("%Y-%m-%d %H:%M:%S")
    response = (
        get_supabase_client().table("inventory")
        .update({"unit_cost": float(unit_cost), "updated_at": now})
        .eq("ingredient", ingredient).execute()
    )
    if not response.data:
        raise ValueError("Không tìm thấy nguyên liệu.")


def calculate_item_cost(item, unit_costs=None):
    """Estimate cost for one cart line using recipe quantities and stock costs."""
    if unit_costs is None:
        unit_costs = get_unit_cost_map()

    drink = item["Tên món"]
    size_factor = SIZE_CONSUMPTION_FACTOR.get(item.get("Size", "M"), 1.0)
    quantity = int(item.get("Số lượng", 1))

    cost_per_cup = sum(
        amount * size_factor * unit_costs.get(ingredient, 0.0)
        for ingredient, amount in DRINK_RECIPES.get(drink, {}).items()
    )
    # One plastic cup per serving.
    cost_per_cup += unit_costs.get("Ly nhựa", 0.0)

    topping_text = item.get("Topping", "Không")
    if topping_text and topping_text != "Không":
        for topping in [x.strip() for x in topping_text.split(",") if x.strip()]:
            ingredient = TOPPING_INVENTORY.get(topping)
            if ingredient:
                cost_per_cup += unit_costs.get(ingredient, 0.0)

    total_cost = round(cost_per_cup * quantity)
    return round(cost_per_cup), total_cost


def build_profit_rows(invoice):
    """Build per-product gross-profit rows; legacy invoices use current-cost estimates."""
    rows = []
    items = invoice.get("Sản phẩm", [])
    subtotal = sum(float(item.get("Thành tiền", 0)) for item in items)
    discount = float(invoice.get("Giảm giá", 0))
    unit_costs = get_unit_cost_map()

    for item in items:
        line_revenue = float(item.get("Thành tiền", 0))
        allocated_discount = (discount * line_revenue / subtotal) if subtotal else 0
        net_revenue = round(line_revenue - allocated_discount)

        if "Tổng giá vốn" in item:
            total_cost = float(item["Tổng giá vốn"])
            cost_per_cup = float(item.get("Giá vốn / ly", 0))
        else:
            cost_per_cup, total_cost = calculate_item_cost(item, unit_costs)

        gross_profit = round(net_revenue - total_cost)
        rows.append({
            "Tên món": item.get("Tên món", ""),
            "Size": item.get("Size", ""),
            "Số lượng": int(item.get("Số lượng", 0)),
            "Doanh thu sau giảm giá": net_revenue,
            "Giá vốn / ly": round(cost_per_cup),
            "Tổng giá vốn": round(total_cost),
            "Lợi nhuận gộp": gross_profit,
            "Biên lợi nhuận (%)": round(gross_profit / net_revenue * 100, 1) if net_revenue else 0,
            "Ghi chú": "" if "Tổng giá vốn" in item else "Ước tính theo giá vốn hiện tại"
        })
    return rows


def calculate_required_stock(cart_items):
    required = {}
    for item in cart_items:
        drink = item["Tên món"]
        size_factor = SIZE_CONSUMPTION_FACTOR.get(item["Size"], 1.0)
        quantity = int(item["Số lượng"])

        for ingredient, amount in DRINK_RECIPES.get(drink, {}).items():
            required[ingredient] = required.get(ingredient, 0) + amount * size_factor * quantity

        # One serving of cup per drink.
        required["Ly nhựa"] = required.get("Ly nhựa", 0) + quantity

        topping_text = item.get("Topping", "Không")
        if topping_text and topping_text != "Không":
            for topping in [x.strip() for x in topping_text.split(",") if x.strip()]:
                ingredient = TOPPING_INVENTORY.get(topping)
                if ingredient:
                    required[ingredient] = required.get(ingredient, 0) + quantity

    return {name: round(amount, 2) for name, amount in required.items()}


def get_stock_shortages(required):
    stock = {row["ingredient"]: row["quantity"] for row in get_inventory_rows()}
    return {
        name: (amount, stock.get(name, 0))
        for name, amount in required.items()
        if stock.get(name, 0) < amount
    }


def deduct_inventory(required, reference):
    """Atomically validate and deduct stock using a PostgreSQL RPC function."""
    get_supabase_client().rpc("deduct_inventory", {
        "p_required": required,
        "p_reference": reference,
    }).execute()


def add_stock_movement(ingredient, amount, movement_type, note):
    """Atomically update stock and append a movement log in PostgreSQL."""
    get_supabase_client().rpc("add_stock_movement", {
        "p_ingredient": ingredient,
        "p_amount": float(amount),
        "p_movement_type": movement_type,
        "p_note": note or "",
    }).execute()


def load_stock_movements(limit=300):
    response = (
        get_supabase_client().table("stock_movements")
        .select("created_at,ingredient,movement_type,quantity_change,note")
        .order("id", desc=True).limit(limit).execute()
    )
    return response.data or []


initialize_inventory_db()

# ============================================
# 5. SESSION STATE
# ============================================

if "cart" not in st.session_state:
    st.session_state.cart = []

# Supabase is the source of truth for completed invoices across sessions.
st.session_state.invoices = load_saved_invoices()
st.session_state.last_invoice = (
    st.session_state.invoices[-1] if st.session_state.invoices else None
)

if "selected_drink" not in st.session_state:
    st.session_state.selected_drink = None

if "selected_toppings" not in st.session_state:
    st.session_state.selected_toppings = []

st.session_state.order_counter = get_latest_invoice_number()


# Add the currently configured drink to the cart.
# This runs as a button callback, before Streamlit recreates the widgets.
def add_selected_drink_to_cart(drink, topping_names):
    selected_toppings = [
        name
        for i, name in enumerate(topping_names)
        if st.session_state.get(f"topping_select_{i}", False)
    ]

    size = st.session_state.get("drink_size", "M")
    quantity = int(st.session_state.get("drink_quantity", 1))
    ice = st.session_state.get("drink_ice", "100%")
    sugar = st.session_state.get("drink_sugar", "100%")

    drink_price = MENU[drink]["price"] + SIZE_PRICE[size]
    topping_total = sum(TOPPINGS[name]["price"] for name in selected_toppings)
    unit_price = drink_price + topping_total
    total_item = unit_price * quantity

    cart_item = {
        "id": str(uuid.uuid4())[:8],
        "Tên món": drink,
        "Size": size,
        "Topping": ", ".join(selected_toppings) if selected_toppings else "Không",
        "Đá": ice,
        "Đường": sugar,
        "Số lượng": quantity,
        "Đơn giá": unit_price,
        "Thành tiền": total_item
    }

    st.session_state.cart.append(cart_item)

    # Safe here: callbacks run before the widgets are instantiated again.
    for i in range(len(topping_names)):
        st.session_state[f"topping_select_{i}"] = False

    st.session_state.cart_item_added = True

# ============================================
# 6. IMAGE FUNCTION
# ============================================

def show_image(filename, emoji, width=180):

    image_path = os.path.join(
        IMAGE_FOLDER,
        filename
    )

    if os.path.isfile(image_path):
        st.image(
            image_path,
            use_container_width=True
        )
    else:
        st.markdown(
            f"<div style='text-align:center;"
            f"font-size:{width // 2}px;"
            f"padding:12px'>{emoji}</div>",
            unsafe_allow_html=True
        )

# ============================================
# 7. HEADER
# ============================================

st.markdown("""
<div class="main-header">
    <h1>🧋 HAPPY MILK TEA</h1>
    <p>Trà sữa ngon - Vị ngọt trao tay</p>
    <p>HỆ THỐNG QUẢN LÝ BÁN HÀNG</p>
</div>
""", unsafe_allow_html=True)

# ============================================
# 8. ROLE-BASED ACCESS
# ============================================

def get_admin_credentials():
    """Read admin credentials from Streamlit secrets or environment variables."""
    username = os.environ.get("HMT_ADMIN_USERNAME")
    password = os.environ.get("HMT_ADMIN_PASSWORD")
    try:
        username = username or st.secrets.get("ADMIN_USERNAME")
        password = password or st.secrets.get("ADMIN_PASSWORD")
    except Exception:
        # Secrets may not be configured during local development.
        pass
    return username, password


if "user_role" not in st.session_state:
    st.session_state.user_role = None

if st.session_state.user_role is None:
    st.subheader("🔐 Đăng nhập Happy Milk Tea")
    role_choice = st.radio(
        "Bạn muốn truy cập với tư cách:",
        ["Khách hàng", "Quản trị viên"],
        horizontal=True,
        key="entry_role_choice"
    )
    if role_choice == "Khách hàng":
        st.write("Xem menu, tùy chỉnh đồ uống và gửi đơn đặt hàng.")
        if st.button("Tiếp tục với tư cách khách hàng", type="primary"):
            st.session_state.user_role = "customer"
            st.rerun()
    else:
        st.write("Khu vực quản trị dành cho chủ cửa hàng và nhân viên được cấp quyền.")
        admin_username, admin_password = get_admin_credentials()
        if not admin_username or not admin_password:
            st.warning(
                "Chưa cấu hình tài khoản quản trị. Thêm ADMIN_USERNAME và "
                "ADMIN_PASSWORD trong Streamlit Cloud → Settings → Secrets, "
                "hoặc đặt biến môi trường HMT_ADMIN_USERNAME và HMT_ADMIN_PASSWORD."
            )
        with st.form("admin_login_form"):
            entered_username = st.text_input("Tên đăng nhập")
            entered_password = st.text_input("Mật khẩu", type="password")
            submitted = st.form_submit_button("Đăng nhập quản trị", type="primary")
        if submitted:
            if (admin_username and admin_password
                    and hmac.compare_digest(entered_username, str(admin_username))
                    and hmac.compare_digest(entered_password, str(admin_password))):
                st.session_state.user_role = "admin"
                st.rerun()
            else:
                st.error("Tên đăng nhập hoặc mật khẩu không chính xác.")
    st.stop()

# ============================================
# 9. ROLE-SPECIFIC NAVIGATION
# ============================================

st.sidebar.title("🧋 HAPPY MILK TEA")
st.sidebar.caption(
    "Đang truy cập: " + ("Quản trị viên" if st.session_state.user_role == "admin" else "Khách hàng")
)

if st.session_state.user_role == "admin":
    page = st.sidebar.radio(
        "CHỨC NĂNG QUẢN TRỊ",
        [
            "🛒 Bán hàng",
            "📦 Quản lý kho",
            "💹 Giá vốn & lợi nhuận",
            "📊 Doanh thu",
            "📜 Lịch sử hóa đơn",
            "🤖 Chatbot Gemini"
        ]
    )
else:
    page = st.sidebar.radio(
        "KHÁCH HÀNG",
        ["🛍️ Menu & đặt hàng", "🤖 Chatbot Gemini"]
    )

if st.sidebar.button("Đăng xuất / Đổi vai trò", use_container_width=True):
    st.session_state.user_role = None
    # Prevent chat history from one role being shown after switching roles.
    st.session_state.pop("gemini_chat_messages", None)
    st.rerun()

st.sidebar.divider()
st.sidebar.info(
    "Happy Milk Tea\n\n" +
    ("Khu vực quản trị: bán hàng và quản lý cửa hàng."
     if st.session_state.user_role == "admin"
     else "Khu vực khách hàng: xem menu và đặt đồ uống.")
)

# ============================================
# 10. GEMINI CHATBOT
# ============================================

def get_gemini_api_key():
    """Get the Gemini API key from Streamlit Secrets or environment."""
    api_key = os.environ.get("GEMINI_API_KEY")
    try:
        api_key = api_key or st.secrets.get("GEMINI_API_KEY")
    except Exception:
        pass
    return api_key


def build_chatbot_context(role):
    """Build a small, role-aware knowledge context from app data."""
    menu_lines = [
        f"- {name}: {data['price']:,} VNĐ (chưa gồm size và topping)."
        for name, data in MENU.items()
    ]
    topping_lines = [
        f"- {name}: +{data['price']:,} VNĐ"
        for name, data in TOPPINGS.items()
    ]
    context = [
        "THÔNG TIN CỬA HÀNG HAPPY MILK TEA:",
        "Menu hiện có:", *menu_lines,
        "Topping và phụ phí:", *topping_lines,
        "Kích thước: M, L, XL. Giá size được tính theo cấu hình hiện tại của ứng dụng.",
        "Khách hàng có thể đặt hàng ở trang Menu & đặt hàng; hiện thanh toán tại cửa hàng.",
        "Không tự bịa món, giá, chương trình khuyến mãi, thời gian giao hàng hoặc chính sách chưa được cung cấp.",
    ]
    if role == "admin":
        try:
            invoices = load_saved_invoices()
            inventory = get_inventory_rows()
            revenue = sum(float(inv.get("Tổng tiền", 0)) for inv in invoices)
            low_stock = [
                f"{row['ingredient']}: còn {row['quantity']:g} {row['unit']} (ngưỡng tối thiểu {row['min_stock']:g})"
                for row in inventory if float(row['quantity']) <= float(row['min_stock'])
            ]
            context.extend([
                "Người đang sử dụng là QUẢN TRỊ VIÊN.",
                f"Dữ liệu hiện tại: {len(invoices)} hóa đơn đã lưu; tổng doanh thu ghi nhận {revenue:,.0f} VNĐ.",
                "Nguyên liệu cần chú ý: " + ("; ".join(low_stock) if low_stock else "không có nguyên liệu ở mức cảnh báo theo ngưỡng hiện tại."),
                "Có thể hướng dẫn sử dụng các trang bán hàng, quản lý kho, giá vốn & lợi nhuận, doanh thu và lịch sử hóa đơn.",
                "Chỉ dùng số liệu tổng hợp ở trên; không tiết lộ thông tin cá nhân khách hàng.",
            ])
        except Exception:
            context.append("Người đang sử dụng là QUẢN TRỊ VIÊN. Có thể hướng dẫn sử dụng các chức năng quản trị của ứng dụng.")
    else:
        context.extend([
            "Người đang sử dụng là KHÁCH HÀNG.",
            "Chỉ hỗ trợ tư vấn menu, giá hiển thị, size, topping và cách đặt hàng.",
            "Không cung cấp số liệu doanh thu, tồn kho chi tiết, giá vốn hoặc dữ liệu quản trị.",
        ])
    return "\n".join(context)


def generate_gemini_reply(chat_messages, role, api_key):
    client = genai.Client(api_key=api_key)
    contents = []
    for message in chat_messages[-16:]:
        contents.append({
            "role": "user" if message["role"] == "user" else "model",
            "parts": [{"text": message["content"]}],
        })
    system_instruction = (
        "Bạn là trợ lý ảo chính thức của cửa hàng Happy Milk Tea. "
        "Trả lời bằng tiếng Việt tự nhiên, lịch sự, rõ ràng và ngắn gọn. "
        "Ưu tiên thông tin trong ngữ cảnh cửa hàng; nếu không có dữ liệu thì nói rõ chưa có thông tin, "
        "không được tự suy đoán. Không yêu cầu người dùng gửi API key, mật khẩu hoặc dữ liệu nhạy cảm.\n\n"
        + build_chatbot_context(role)
    )
    response = client.models.generate_content(
        model=GEMINI_MODEL,
        contents=contents,
        config=types.GenerateContentConfig(
            system_instruction=system_instruction,
            temperature=0.5,
            max_output_tokens=900,
        ),
    )
    answer = getattr(response, "text", None)
    if not answer:
        raise RuntimeError("Gemini không trả về nội dung. Vui lòng thử lại.")
    return answer.strip()


if page == "🤖 Chatbot Gemini":
    st.title("🤖 CHATBOT HAPPY MILK TEA")
    st.caption(f"Trợ lý AI sử dụng Google Gemini · Model: {GEMINI_MODEL}")
    active_role = st.session_state.user_role
    if active_role == "admin":
        st.info("Chế độ quản trị: chatbot có thể hỗ trợ hướng dẫn chức năng và đọc một số số liệu tổng hợp của cửa hàng.")
    else:
        st.info("Xin chào! Bạn có thể hỏi về menu, giá đồ uống, topping và cách đặt hàng.")

    if "gemini_chat_messages" not in st.session_state:
        st.session_state.gemini_chat_messages = []

    top_left, top_right = st.columns([5, 1])
    with top_right:
        if st.button("🗑️ Xóa chat", use_container_width=True):
            st.session_state.gemini_chat_messages = []
            st.rerun()

    for chat_message in st.session_state.gemini_chat_messages:
        with st.chat_message(chat_message["role"]):
            st.markdown(chat_message["content"])

    user_prompt = st.chat_input("Nhập câu hỏi của bạn...")
    if user_prompt:
        st.session_state.gemini_chat_messages.append({"role": "user", "content": user_prompt})
        with st.chat_message("user"):
            st.markdown(user_prompt)

        api_key = get_gemini_api_key()
        if not api_key:
            error_message = (
                "Chưa tìm thấy GEMINI_API_KEY. Hãy thêm API key trong "
                "Streamlit Cloud → Settings → Secrets hoặc biến môi trường GEMINI_API_KEY."
            )
            with st.chat_message("assistant"):
                st.error(error_message)
        else:
            with st.chat_message("assistant"):
                with st.spinner("Gemini đang suy nghĩ..."):
                    try:
                        answer = generate_gemini_reply(
                            st.session_state.gemini_chat_messages, active_role, api_key
                        )
                        st.markdown(answer)
                        st.session_state.gemini_chat_messages.append(
                            {"role": "assistant", "content": answer}
                        )
                    except Exception as error:
                        st.error(
                            "Không thể kết nối Gemini. Hãy kiểm tra API key, quyền truy cập model "
                            f"và hạn mức API. Chi tiết: {error}"
                        )

# ============================================
# 11. CUSTOMER STOREFRONT
# ============================================

if page == "🛍️ Menu & đặt hàng":
    st.title("🧋 MENU HAPPY MILK TEA")
    st.caption("Chọn món yêu thích, tùy chỉnh topping và gửi đơn đặt hàng.")

    product_cols = st.columns(3)
    for index, (drink_name, drink_data) in enumerate(MENU.items()):
        with product_cols[index % 3]:
            with st.container(border=True):
                show_image(drink_data["image"], drink_data["emoji"])
                st.markdown(f"**{drink_name}**")
                st.markdown(f"<div class='price'>{drink_data['price']:,} VNĐ</div>", unsafe_allow_html=True)

    st.divider()
    st.subheader("🛒 Tạo đơn hàng")
    customer_name = st.text_input("Tên khách hàng", key="web_customer_name")
    customer_phone = st.text_input("Số điện thoại", key="web_customer_phone")

    c1, c2, c3 = st.columns(3)
    with c1:
        web_drink = st.selectbox("Chọn đồ uống", list(MENU.keys()), key="web_drink")
        web_size = st.selectbox("Kích thước", ["M", "L", "XL"], key="web_size")
    with c2:
        web_quantity = st.number_input("Số lượng", min_value=1, max_value=50, value=1, key="web_quantity")
        web_ice = st.selectbox("Lượng đá", ["100%", "70%", "50%", "30%", "Không đá"], key="web_ice")
    with c3:
        web_sugar = st.selectbox("Lượng đường", ["100%", "70%", "50%", "30%", "Không đường"], key="web_sugar")
        web_toppings = st.multiselect("Topping thêm", list(TOPPINGS.keys()), key="web_toppings")

    web_unit_price = MENU[web_drink]["price"] + SIZE_PRICE[web_size] + sum(TOPPINGS[t]["price"] for t in web_toppings)
    st.info(f"Đơn giá: {web_unit_price:,} VNĐ · Thành tiền: {web_unit_price * int(web_quantity):,} VNĐ")
    if st.button("➕ Thêm vào giỏ hàng", type="primary", use_container_width=True):
        st.session_state.setdefault("customer_cart", []).append({
            "id": str(uuid.uuid4())[:8], "Tên món": web_drink, "Size": web_size,
            "Topping": ", ".join(web_toppings) if web_toppings else "Không",
            "Đá": web_ice, "Đường": web_sugar, "Số lượng": int(web_quantity),
            "Đơn giá": web_unit_price, "Thành tiền": web_unit_price * int(web_quantity)
        })
        st.success("Đã thêm sản phẩm vào giỏ hàng.")
        st.rerun()

    customer_cart = st.session_state.get("customer_cart", [])
    st.divider()
    st.subheader("🧺 Giỏ hàng của bạn")
    if customer_cart:
        customer_cart_df = pd.DataFrame(customer_cart)
        st.dataframe(customer_cart_df.drop(columns=["id"]), use_container_width=True, hide_index=True)
        remove_customer_item = st.selectbox(
            "Chọn món muốn xóa", [item["id"] for item in customer_cart],
            format_func=lambda item_id: next(x["Tên món"] + " · " + item_id for x in customer_cart if x["id"] == item_id),
            key="remove_customer_cart_item"
        )
        if st.button("Xóa món đã chọn", key="remove_customer_item"):
            st.session_state.customer_cart = [x for x in customer_cart if x["id"] != remove_customer_item]
            st.rerun()

        customer_total = sum(int(item["Thành tiền"]) for item in customer_cart)
        st.metric("Tổng đơn hàng", f"{customer_total:,} VNĐ")
        st.caption("Thanh toán tại cửa hàng khi nhận món. Đơn hàng sẽ được gửi đến quầy để xử lý.")
        if st.button("📩 GỬI ĐƠN ĐẶT HÀNG", type="primary", use_container_width=True):
            if not customer_name.strip():
                st.error("Vui lòng nhập tên khách hàng.")
            elif not customer_phone.strip():
                st.error("Vui lòng nhập số điện thoại.")
            else:
                required_stock = calculate_required_stock(customer_cart)
                shortages = get_stock_shortages(required_stock)
                if shortages:
                    st.error("Một số nguyên liệu hiện không đủ để nhận đơn:")
                    for ingredient, (needed, available) in shortages.items():
                        st.write(f"- **{ingredient}**: cần {needed:g}, hiện còn {available:g}")
                else:
                    next_number = get_latest_invoice_number() + 1
                    invoice_code = f"HD{next_number:04d}"
                    try:
                        deduct_inventory(required_stock, invoice_code)
                        cost_map = get_unit_cost_map()
                        order_items = []
                        for cart_item in customer_cart:
                            saved_item = cart_item.copy()
                            cost_per_cup, total_cost = calculate_item_cost(saved_item, cost_map)
                            saved_item["Giá vốn / ly"] = cost_per_cup
                            saved_item["Tổng giá vốn"] = total_cost
                            order_items.append(saved_item)
                        invoice = {
                            "Mã hóa đơn": invoice_code,
                            "Thời gian": datetime.now(VN_TZ).strftime("%d/%m/%Y %H:%M:%S"),
                            "Khách hàng": customer_name.strip(),
                            "Số điện thoại": customer_phone.strip(),
                            "Phương thức": "Thanh toán tại cửa hàng",
                            "Trạng thái": "Đặt online - thanh toán tại cửa hàng",
                            "Sản phẩm": order_items,
                            "Tạm tính": customer_total, "Giảm giá": 0, "VAT": 0,
                            "Tổng giá vốn": sum(x["Tổng giá vốn"] for x in order_items),
                            "Tổng tiền": customer_total, "Khách đưa": 0, "Tiền thối": 0
                        }
                        save_invoice(invoice)
                        st.session_state.customer_cart = []
                        st.session_state.customer_order_confirmation = invoice_code
                        st.success(f"Đã gửi đơn hàng thành công! Mã đơn: {invoice_code}")
                        st.rerun()
                    except Exception as error:
                        st.error(f"Không thể gửi đơn hàng: {error}")
    else:
        st.info("Giỏ hàng đang trống. Hãy chọn món để bắt đầu đặt hàng.")

    if st.session_state.get("customer_order_confirmation"):
        st.success(f"Mã đơn hàng gần nhất của bạn: **{st.session_state.customer_order_confirmation}**. Vui lòng cung cấp mã này khi nhận món.")

# ============================================
# 11. ADMIN POINT-OF-SALE
# ============================================

# ============================================
# 9. SALES PAGE
# ============================================

elif page == "🛒 Bán hàng":

    st.title("🛒 BÁN HÀNG")

    # ----------------------------------------
    # CUSTOMER INFORMATION
    # ----------------------------------------

    with st.expander("Thông tin khách hàng", expanded=True):

        customer_name = st.text_input(
            "Tên khách hàng",
            placeholder="Nhập tên khách hàng..."
        )

        customer_phone = st.text_input(
            "Số điện thoại",
            placeholder="Nhập số điện thoại..."
        )

    st.divider()

    # ----------------------------------------
    # DRINK MENU
    # ----------------------------------------

    st.subheader("🍹 MENU ĐỒ UỐNG")

    drink_names = list(MENU.keys())

    for start in range(0, len(drink_names), 3):

        cols = st.columns(3)

        for i, col in enumerate(cols):

            index = start + i

            if index >= len(drink_names):
                break

            name = drink_names[index]
            item = MENU[name]

            with col:

                with st.container(border=True):

                    show_image(
                        item["image"],
                        item["emoji"]
                    )

                    st.markdown(
                        f"**{name}**"
                    )

                    st.markdown(
                        f"<div class='price'>"
                        f"{item['price']:,} VNĐ"
                        f"</div>",
                        unsafe_allow_html=True
                    )

                    if st.button(
                        "CHỌN MÓN",
                        key=f"drink_{index}",
                        use_container_width=True
                    ):

                        st.session_state.selected_drink = name

                        st.rerun()

    # ----------------------------------------
    # SELECTED DRINK
    # ----------------------------------------

    st.divider()
    st.subheader("🥤 TÙY CHỈNH ĐỒ UỐNG")

    if st.session_state.selected_drink is None:

        st.info("Vui lòng chọn một loại đồ uống ở menu phía trên.")

    else:

        drink = st.session_state.selected_drink

        st.success(f"Đang chọn: {drink}")

        col1, col2, col3 = st.columns(3)

        with col1:

            size = st.selectbox(
                "Kích thước",
                ["M", "L", "XL"],
                key="drink_size"
            )

            quantity = st.number_input(
                "Số lượng",
                min_value=1,
                max_value=100,
                value=1,
                key="drink_quantity"
            )

        with col2:

            ice = st.selectbox(
                "Lượng đá",
                [
                    "100%",
                    "70%",
                    "50%",
                    "30%",
                    "Không đá"
                ],
                key="drink_ice"
            )

        with col3:

            sugar = st.selectbox(
                "Lượng đường",
                [
                    "100%",
                    "70%",
                    "50%",
                    "30%",
                    "Không đường"
                ],
                key="drink_sugar"
            )

        # ------------------------------------
        # TOPPING MENU
        # ------------------------------------

        st.subheader("⭐ CHỌN TOPPING")

        topping_names = list(TOPPINGS.keys())

        toppings = []

        topping_cols = st.columns(4)

        for i, name in enumerate(topping_names):

            item = TOPPINGS[name]

            with topping_cols[i % 4]:

                with st.container(border=True):

                    show_image(
                        item["image"],
                        item["emoji"],
                        width=130
                    )

                    st.markdown(f"**{name}**")

                    st.write(
                        f"{item['price']:,} VNĐ"
                    )

                    selected = st.checkbox(
                        "Thêm topping",
                        key=f"topping_select_{i}"
                    )

                    if selected:
                        toppings.append(name)

        # ------------------------------------
        # CALCULATE PRODUCT PRICE
        # ------------------------------------

        drink_price = (
            MENU[drink]["price"]
            + SIZE_PRICE[size]
        )

        topping_total = sum(
            TOPPINGS[t]["price"]
            for t in toppings
        )

        unit_price = drink_price + topping_total

        total_item = unit_price * quantity

        st.info(
            f"Giá mỗi ly: {unit_price:,} VNĐ | "
            f"Tổng tiền món: {total_item:,} VNĐ"
        )

        # ------------------------------------
        # ADD TO CART
        # ------------------------------------

        st.button(
            "➕ THÊM VÀO GIỎ HÀNG",
            use_container_width=True,
            on_click=add_selected_drink_to_cart,
            args=(drink, topping_names)
        )

        if st.session_state.pop("cart_item_added", False):
            st.success("Đã thêm món vào giỏ hàng!")

    # ========================================
    # SHOPPING CART
    # ========================================

    st.divider()
    st.subheader("🛒 GIỎ HÀNG")

    if st.session_state.cart:

        cart_df = pd.DataFrame(
            st.session_state.cart
        )

        st.dataframe(
            cart_df.drop(columns=["id"]),
            use_container_width=True,
            hide_index=True
        )

        # REMOVE ITEM

        selected_id = st.selectbox(
            "Chọn món cần xóa",
            options=[
                item["id"]
                for item in st.session_state.cart
            ],
            format_func=lambda x: next(
                item["Tên món"] + " - " + x
                for item in st.session_state.cart
                if item["id"] == x
            )
        )

        if st.button("❌ XÓA MÓN ĐÃ CHỌN"):

            st.session_state.cart = [
                item
                for item in st.session_state.cart
                if item["id"] != selected_id
            ]

            st.rerun()

        # ====================================
        # PAYMENT
        # ====================================

        st.divider()
        st.subheader("💰 THANH TOÁN")

        subtotal = sum(
            item["Thành tiền"]
            for item in st.session_state.cart
        )

        col1, col2 = st.columns(2)

        with col1:

            discount = st.number_input(
                "Giảm giá (VNĐ)",
                min_value=0,
                max_value=int(subtotal),
                value=0,
                step=5000,
                key="discount"
            )

            vat_rate = st.number_input(
                "Thuế VAT (%)",
                min_value=0.0,
                max_value=100.0,
                value=0.0,
                step=1.0,
                key="vat_rate"
            )

        total_before_vat = subtotal - discount

        vat = round(
            total_before_vat * vat_rate / 100
        )

        final_total = total_before_vat + vat

        with col2:

            payment_method = st.selectbox(
                "Phương thức thanh toán",
                [
                    "Tiền mặt",
                    "Chuyển khoản",
                    "Khác"
                ]
            )

            customer_money = st.number_input(
                "Tiền khách đưa (VNĐ)",
                min_value=0,
                value=int(final_total),
                step=10000,
                key="customer_money"
            )

        change = customer_money - final_total

        # TOTAL SUMMARY

        a, b, c = st.columns(3)

        a.metric(
            "Tạm tính",
            f"{subtotal:,} VNĐ"
        )

        b.metric(
            "Giảm giá",
            f"{discount:,} VNĐ"
        )

        c.metric(
            "TỔNG THANH TOÁN",
            f"{final_total:,} VNĐ"
        )

        if change >= 0:

            st.success(
                f"💵 Tiền thối lại: {change:,} VNĐ"
            )

        else:

            st.warning(
                f"Khách còn thiếu: {-change:,} VNĐ"
            )

        # ====================================
        # CHECKOUT
        # ====================================

        if st.button(
            "💳 XÁC NHẬN THANH TOÁN",
            use_container_width=True
        ):

            if customer_money < final_total:

                st.error(
                    "Khách chưa thanh toán đủ tiền!"
                )

            else:

                required_stock = calculate_required_stock(st.session_state.cart)
                shortages = get_stock_shortages(required_stock)

                if shortages:
                    st.error("Không đủ nguyên liệu để hoàn tất đơn hàng:")
                    for ingredient, (needed, available) in shortages.items():
                        st.write(
                            f"- **{ingredient}**: cần {needed:g}, "
                            f"hiện còn {available:g}"
                        )
                else:
                    invoice_code_preview = (
                        f"HD{st.session_state.order_counter + 1:04d}"
                    )
                    try:
                        deduct_inventory(required_stock, invoice_code_preview)
                    except ValueError as error:
                        st.error(f"Không thể xuất kho: {error}")
                        st.stop()

                    st.session_state.order_counter += 1

                    # Snapshot recipe cost at the time of sale so later ingredient
                    # cost changes do not rewrite the profit of old invoices.
                    invoice_items = []
                    cost_map_at_sale = get_unit_cost_map()
                    for cart_item in st.session_state.cart:
                        saved_item = cart_item.copy()
                        cost_per_cup, total_cost = calculate_item_cost(
                            saved_item, cost_map_at_sale
                        )
                        saved_item["Giá vốn / ly"] = cost_per_cup
                        saved_item["Tổng giá vốn"] = total_cost
                        invoice_items.append(saved_item)

                    invoice = {
                        "Mã hóa đơn": (
                            f"HD{st.session_state.order_counter:04d}"
                        ),
                        "Thời gian": datetime.now(VN_TZ).strftime(
                            "%d/%m/%Y %H:%M:%S"
                        ),
                        "Khách hàng": customer_name or "Khách lẻ",
                        "Số điện thoại": customer_phone or "Không có",
                        "Phương thức": payment_method,
                        "Sản phẩm": invoice_items,
                        "Tạm tính": subtotal,
                        "Giảm giá": discount,
                        "VAT": vat,
                        "Tổng giá vốn": sum(item["Tổng giá vốn"] for item in invoice_items),
                        "Tổng tiền": final_total,
                        "Khách đưa": customer_money,
                        "Tiền thối": change
                    }

                    # Save first, so the invoice survives page refreshes and reruns.
                    try:
                        save_invoice(invoice)
                    except Exception as error:
                        st.error(f"Không thể lưu hóa đơn vào cơ sở dữ liệu: {error}")
                        st.stop()

                    st.session_state.invoices = load_saved_invoices()
                    st.session_state.last_invoice = invoice

                    st.session_state.cart = []

                    st.success("Thanh toán thành công!")

                    st.rerun()

    else:

        st.info("Giỏ hàng hiện đang trống.")

    # ========================================
    # LAST INVOICE
    # ========================================

    if st.session_state.last_invoice:

        inv = st.session_state.last_invoice

        st.divider()
        st.subheader("🧾 HÓA ĐƠN VỪA THANH TOÁN")

        st.write(f"**HAPPY MILK TEA**")
        st.write(f"Mã hóa đơn: {inv['Mã hóa đơn']}")
        st.write(f"Thời gian: {inv['Thời gian']}")
        st.write(f"Khách hàng: {inv['Khách hàng']}")
        st.write(f"Thanh toán: {inv['Phương thức']}")

        invoice_df = pd.DataFrame(inv["Sản phẩm"])

        st.dataframe(
            invoice_df.drop(columns=["id"]),
            use_container_width=True,
            hide_index=True
        )

        invoice_text = f"""
HAPPY MILK TEA
====================================
Mã hóa đơn: {inv['Mã hóa đơn']}
Thời gian: {inv['Thời gian']}
Khách hàng: {inv['Khách hàng']}
Số điện thoại: {inv['Số điện thoại']}
Phương thức: {inv['Phương thức']}

CHI TIẾT ĐƠN HÀNG
{invoice_df.drop(columns=["id"]).to_string(index=False)}

====================================
Tạm tính: {inv['Tạm tính']:,} VNĐ
Giảm giá: {inv['Giảm giá']:,} VNĐ
VAT: {inv['VAT']:,} VNĐ
TỔNG TIỀN: {inv['Tổng tiền']:,} VNĐ
Khách đưa: {inv['Khách đưa']:,} VNĐ
Tiền thối: {inv['Tiền thối']:,} VNĐ

====================================
       CAM ON QUY KHACH!
"""

        st.download_button(
            "📥 TẢI HÓA ĐƠN TXT",
            data=invoice_text,
            file_name=f"{inv['Mã hóa đơn']}.txt",
            mime="text/plain",
            use_container_width=True
        )

# ============================================
# 10. INVENTORY MANAGEMENT PAGE
# ============================================

elif page == "📦 Quản lý kho":

    st.title("📦 QUẢN LÝ KHO NGUYÊN LIỆU")
    st.caption(
        "Theo dõi tồn kho, cảnh báo nguyên liệu sắp hết và ghi nhận nhập/xuất kho."
    )

    inventory_rows = get_inventory_rows()
    inventory_df = pd.DataFrame([dict(row) for row in inventory_rows])

    total_skus = len(inventory_df)
    low_stock_df = inventory_df[
        inventory_df["quantity"] <= inventory_df["min_stock"]
    ]
    inventory_value = (
        inventory_df["quantity"] * inventory_df["unit_cost"]
    ).sum()

    metric1, metric2, metric3 = st.columns(3)
    metric1.metric("Mặt hàng nguyên liệu", f"{total_skus}")
    metric2.metric("Cần nhập thêm", f"{len(low_stock_df)}")
    metric3.metric("Giá trị tồn kho ước tính", f"{inventory_value:,.0f} VNĐ")

    st.divider()

    tab_overview, tab_action, tab_history = st.tabs(
        ["📋 Tồn kho hiện tại", "➕ Nhập / điều chỉnh kho", "🔄 Lịch sử kho"]
    )

    with tab_overview:
        st.subheader("Danh sách nguyên liệu")
        display_df = inventory_df.rename(columns={
            "ingredient": "Nguyên liệu",
            "quantity": "Tồn kho",
            "unit": "Đơn vị",
            "min_stock": "Mức tồn tối thiểu",
            "unit_cost": "Giá vốn / đơn vị",
            "updated_at": "Cập nhật lần cuối"
        }).copy()
        display_df["Trạng thái"] = display_df.apply(
            lambda row: "⚠️ Sắp hết" if row["Tồn kho"] <= row["Mức tồn tối thiểu"] else "🟢 Đủ hàng",
            axis=1
        )
        st.dataframe(
            display_df[
                ["Nguyên liệu", "Tồn kho", "Đơn vị", "Mức tồn tối thiểu",
                 "Giá vốn / đơn vị", "Trạng thái", "Cập nhật lần cuối"]
            ],
            use_container_width=True,
            hide_index=True
        )

        if not low_stock_df.empty:
            st.warning("Các nguyên liệu đã chạm hoặc thấp hơn mức tồn tối thiểu:")
            st.dataframe(
                low_stock_df[["ingredient", "quantity", "unit", "min_stock"]]
                .rename(columns={
                    "ingredient": "Nguyên liệu",
                    "quantity": "Tồn kho",
                    "unit": "Đơn vị",
                    "min_stock": "Mức tối thiểu"
                }),
                use_container_width=True,
                hide_index=True
            )
        else:
            st.success("Tất cả nguyên liệu đang trên mức tồn tối thiểu.")

        st.download_button(
            "📥 Xuất báo cáo tồn kho CSV",
            data=display_df.to_csv(index=False).encode("utf-8-sig"),
            file_name="happy_milk_tea_ton_kho.csv",
            mime="text/csv"
        )

    with tab_action:
        st.subheader("Ghi nhận biến động kho")
        ingredient_options = {
            row["ingredient"]: row for row in inventory_rows
        }
        with st.form("inventory_movement_form"):
            selected_ingredient = st.selectbox(
                "Chọn nguyên liệu",
                list(ingredient_options.keys())
            )
            action_type = st.selectbox(
                "Loại giao dịch",
                ["Nhập hàng", "Điều chỉnh tăng", "Điều chỉnh giảm"]
            )
            movement_amount = st.number_input(
                "Số lượng",
                min_value=0.01,
                value=1.0,
                step=1.0
            )
            movement_note = st.text_input(
                "Ghi chú",
                placeholder="Ví dụ: Nhập hàng từ nhà cung cấp..."
            )
            submitted = st.form_submit_button("LƯU GIAO DỊCH KHO")

        if submitted:
            signed_amount = (
                -movement_amount
                if action_type == "Điều chỉnh giảm"
                else movement_amount
            )
            try:
                add_stock_movement(
                    selected_ingredient,
                    signed_amount,
                    action_type,
                    movement_note or "Cập nhật thủ công"
                )
                st.success(
                    f"Đã cập nhật {selected_ingredient}: "
                    f"{signed_amount:+g} {ingredient_options[selected_ingredient]['unit']}."
                )
                st.rerun()
            except ValueError as error:
                st.error(str(error))

        st.info(
            "Ghi chú: 'Nhập hàng' và 'Điều chỉnh tăng' làm tăng tồn kho; "
            "'Điều chỉnh giảm' làm giảm tồn kho."
        )

    with tab_history:
        st.subheader("Lịch sử nhập / xuất / điều chỉnh")
        movements = load_stock_movements(300)

        if movements:
            movement_df = pd.DataFrame(movements)
            movement_df = movement_df.rename(columns={
                "created_at": "Thời gian",
                "ingredient": "Nguyên liệu",
                "movement_type": "Loại giao dịch",
                "quantity_change": "Thay đổi",
                "note": "Ghi chú"
            })
            st.dataframe(
                movement_df,
                use_container_width=True,
                hide_index=True
            )
        else:
            st.info("Chưa có giao dịch kho nào.")

# ============================================
# 11. COST & PROFIT MANAGEMENT PAGE
# ============================================

elif page == "💹 Giá vốn & lợi nhuận":

    st.title("💹 QUẢN LÝ GIÁ VỐN & LỢI NHUẬN")
    st.caption(
        "Giá vốn được tính từ định lượng công thức, topping, ly nhựa và đơn giá nguyên liệu trong kho."
    )

    inventory_rows = get_inventory_rows()
    ingredient_names = [row["ingredient"] for row in inventory_rows]
    current_costs = {row["ingredient"]: float(row["unit_cost"]) for row in inventory_rows}

    st.subheader("⚙️ Cập nhật giá vốn nguyên liệu")
    st.write(
        "Đơn giá bên dưới là giá mua cho một đơn vị tồn kho (g, ml, phần hoặc cái). "
        "Thay đổi sẽ áp dụng cho các đơn hàng phát sinh sau thời điểm cập nhật."
    )
    selected_cost_ingredient = st.selectbox(
        "Chọn nguyên liệu", ingredient_names, key="cost_ingredient_select"
    )
    new_unit_cost = st.number_input(
        "Giá vốn mới / đơn vị (VNĐ)",
        min_value=0.0,
        value=float(current_costs.get(selected_cost_ingredient, 0)),
        step=100.0,
        key=f"cost_value_{selected_cost_ingredient}"
    )
    if st.button("LƯU GIÁ VỐN", key="save_ingredient_cost"):
        try:
            update_ingredient_unit_cost(selected_cost_ingredient, new_unit_cost)
            st.success(f"Đã cập nhật giá vốn {selected_cost_ingredient}.")
            st.rerun()
        except ValueError as error:
            st.error(str(error))

    cost_table = pd.DataFrame([
        {
            "Nguyên liệu": row["ingredient"],
            "Đơn vị": row["unit"],
            "Giá vốn / đơn vị (VNĐ)": row["unit_cost"]
        }
        for row in get_inventory_rows()
    ])
    st.dataframe(cost_table, use_container_width=True, hide_index=True)

    st.divider()
    st.subheader("📈 Lợi nhuận theo từng món")
    saved_invoices = load_saved_invoices()
    if saved_invoices:
        all_profit_rows = []
        for saved_invoice in saved_invoices:
            for profit_row in build_profit_rows(saved_invoice):
                profit_row["Mã hóa đơn"] = saved_invoice["Mã hóa đơn"]
                profit_row["Thời gian"] = saved_invoice["Thời gian"]
                all_profit_rows.append(profit_row)

        profit_df = pd.DataFrame(all_profit_rows)
        if not profit_df.empty:
            product_summary = profit_df.groupby("Tên món", as_index=False).agg(
                {"Số lượng": "sum", "Doanh thu sau giảm giá": "sum",
                 "Tổng giá vốn": "sum", "Lợi nhuận gộp": "sum"}
            )
            revenue_denominator = product_summary["Doanh thu sau giảm giá"].where(
                product_summary["Doanh thu sau giảm giá"] != 0
            )
            product_summary["Biên lợi nhuận (%)"] = (
                product_summary["Lợi nhuận gộp"] / revenue_denominator * 100
            ).fillna(0).round(1)
            product_summary = product_summary.sort_values(
                "Lợi nhuận gộp", ascending=False
            )

            total_net_revenue = int(profit_df["Doanh thu sau giảm giá"].sum())
            total_cogs = int(profit_df["Tổng giá vốn"].sum())
            total_profit = int(profit_df["Lợi nhuận gộp"].sum())
            m1, m2, m3 = st.columns(3)
            m1.metric("Doanh thu sau giảm giá", f"{total_net_revenue:,} VNĐ")
            m2.metric("Tổng giá vốn", f"{total_cogs:,} VNĐ")
            m3.metric("Lợi nhuận gộp", f"{total_profit:,} VNĐ")

            st.dataframe(
                product_summary.rename(columns={
                    "Tên món": "Sản phẩm",
                    "Số lượng": "Số ly bán",
                    "Doanh thu sau giảm giá": "Doanh thu (VNĐ)",
                    "Tổng giá vốn": "Giá vốn (VNĐ)",
                    "Lợi nhuận gộp": "Lợi nhuận (VNĐ)"
                }),
                use_container_width=True,
                hide_index=True
            )
            st.subheader("Chi tiết giá vốn và lợi nhuận theo dòng hóa đơn")
            st.dataframe(
                profit_df[["Mã hóa đơn", "Thời gian", "Tên món", "Size", "Số lượng",
                           "Doanh thu sau giảm giá", "Giá vốn / ly", "Tổng giá vốn",
                           "Lợi nhuận gộp", "Biên lợi nhuận (%)", "Ghi chú"]],
                use_container_width=True,
                hide_index=True
            )
            st.download_button(
                "📥 Xuất báo cáo giá vốn & lợi nhuận CSV",
                data=profit_df.to_csv(index=False).encode("utf-8-sig"),
                file_name="happy_milk_tea_gia_von_loi_nhuan.csv",
                mime="text/csv"
            )
        else:
            st.info("Chưa có dữ liệu sản phẩm để tính lợi nhuận.")
    else:
        st.info("Chưa có hóa đơn. Hãy phát sinh đơn hàng để xem báo cáo lợi nhuận.")


# ============================================
# 12. REVENUE PAGE
# ============================================

elif page == "📊 Doanh thu":

    st.title("📊 THỐNG KÊ DOANH THU")

    invoices = load_saved_invoices()

    if invoices:

        total_revenue = sum(
            inv["Tổng tiền"]
            for inv in invoices
        )

        total_orders = len(invoices)

        total_products = sum(
            item["Số lượng"]
            for inv in invoices
            for item in inv["Sản phẩm"]
        )
        all_profit_rows = [
            row for inv in invoices for row in build_profit_rows(inv)
        ]
        total_cogs = sum(row["Tổng giá vốn"] for row in all_profit_rows)
        total_gross_profit = sum(row["Lợi nhuận gộp"] for row in all_profit_rows)

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Tổng doanh thu",
            f"{total_revenue:,} VNĐ"
        )

        col2.metric(
            "Số hóa đơn",
            total_orders
        )

        col3.metric(
            "Tổng số ly",
            total_products
        )

        profit_col1, profit_col2 = st.columns(2)
        profit_col1.metric("Giá vốn nguyên liệu", f"{total_cogs:,.0f} VNĐ")
        profit_col2.metric("Lợi nhuận gộp ước tính", f"{total_gross_profit:,.0f} VNĐ")

        revenue_df = pd.DataFrame([
            {
                "Mã hóa đơn": inv["Mã hóa đơn"],
                "Thời gian": inv["Thời gian"],
                "Khách hàng": inv["Khách hàng"],
                "Tổng tiền": inv["Tổng tiền"]
            }
            for inv in invoices
        ])

        st.subheader("Doanh thu theo hóa đơn")

        st.dataframe(
            revenue_df,
            use_container_width=True,
            hide_index=True
        )

        st.bar_chart(
            revenue_df.set_index("Mã hóa đơn")["Tổng tiền"]
        )

        csv_data = revenue_df.to_csv(
            index=False
        ).encode("utf-8-sig")

        st.download_button(
            "📥 XUẤT BÁO CÁO CSV",
            data=csv_data,
            file_name="doanh_thu_happy_milk_tea.csv",
            mime="text/csv"
        )

    else:

        st.info("Chưa có dữ liệu doanh thu.")

# ============================================
# 12. INVOICE HISTORY PAGE
# ============================================

elif page == "📜 Lịch sử hóa đơn":

    st.title("📜 LỊCH SỬ HÓA ĐƠN")

    invoices = load_saved_invoices()

    if invoices:

        history_df = pd.DataFrame([
            {
                "Mã hóa đơn": inv["Mã hóa đơn"],
                "Thời gian": inv["Thời gian"],
                "Khách hàng": inv["Khách hàng"],
                "Phương thức": inv["Phương thức"],
                "Trạng thái": inv.get("Trạng thái", "Đã thanh toán tại quầy"),
                "Tổng tiền": inv["Tổng tiền"]
            }
            for inv in invoices
        ])

        st.dataframe(
            history_df,
            use_container_width=True,
            hide_index=True
        )

        selected_invoice = st.selectbox(
            "Chọn hóa đơn cần xem",
            [inv["Mã hóa đơn"] for inv in invoices]
        )

        detail = next(
            inv
            for inv in invoices
            if inv["Mã hóa đơn"] == selected_invoice
        )

        st.divider()

        st.subheader("CHI TIẾT HÓA ĐƠN")

        st.write(f"**Mã:** {detail['Mã hóa đơn']}")
        st.write(f"**Thời gian:** {detail['Thời gian']}")
        st.write(f"**Khách hàng:** {detail['Khách hàng']}")
        st.write(f"**Số điện thoại:** {detail['Số điện thoại']}")
        st.write(f"**Trạng thái:** {detail.get('Trạng thái', 'Đã thanh toán tại quầy')}")

        st.dataframe(
            pd.DataFrame(detail["Sản phẩm"]).drop(
                columns=["id"]
            ),
            use_container_width=True,
            hide_index=True
        )

        st.metric(
            "Tổng thanh toán",
            f"{detail['Tổng tiền']:,} VNĐ"
        )

    else:

        st.info("Chưa có hóa đơn nào được thanh toán.")

# ============================================
# 13. FOOTER
# ============================================

st.divider()

st.markdown(
    """
    <div style="text-align:center;color:#94694D">
        🧋 <b>HAPPY MILK TEA</b><br>
        Cảm ơn quý khách đã ủng hộ!
    </div>
    """,
    unsafe_allow_html=True
)
