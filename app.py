
import streamlit as st
from datetime import datetime
import pandas as pd

# =========================
# CẤU HÌNH TRANG
# =========================

st.set_page_config(
    page_title="Milk Tea POS",
    page_icon="🧋",
    layout="wide"
)

st.title("🧋 MILK TEA POS")
st.caption("Hệ thống quản lý đơn hàng và tính tiền trà sữa")

# =========================
# MENU
# =========================

MENU = {
    "Trà sữa truyền thống": 30000,
    "Trà sữa trân châu đường đen": 35000,
    "Trà sữa matcha": 35000,
    "Trà sữa ô long": 32000,
    "Trà sữa socola": 35000,
    "Trà sữa khoai môn": 35000,
    "Trà đào": 30000,
    "Trà vải": 30000,
    "Trà chanh": 25000,
    "Trà dâu": 30000
}

SIZE_PRICE = {
    "M": 0,
    "L": 5000,
    "XL": 10000
}

TOPPING_PRICE = {
    "Trân châu đen": 5000,
    "Trân châu trắng": 7000,
    "Pudding": 5000,
    "Thạch phô mai": 7000,
    "Kem cheese": 10000,
    "Flan": 8000
}

# =========================
# SESSION STATE
# =========================

if "cart" not in st.session_state:
    st.session_state.cart = []

if "invoice" not in st.session_state:
    st.session_state.invoice = None

# =========================
# GIAO DIỆN CHỌN MÓN
# =========================

st.subheader("🍹 Chọn món")

col1, col2 = st.columns(2)

with col1:
    drink = st.selectbox(
        "Tên đồ uống",
        list(MENU.keys())
    )

    size = st.selectbox(
        "Kích thước",
        list(SIZE_PRICE.keys())
    )

    quantity = st.number_input(
        "Số lượng",
        min_value=1,
        max_value=100,
        value=1,
        step=1
    )

with col2:
    toppings = st.multiselect(
        "Chọn topping",
        list(TOPPING_PRICE.keys())
    )

    ice = st.selectbox(
        "Lượng đá",
        ["100% đá", "70% đá", "50% đá", "30% đá", "Không đá"]
    )

    sugar = st.selectbox(
        "Lượng đường",
        ["100% đường", "70% đường", "50% đường", "30% đường", "Không đường"]
    )

# Tính tiền món
drink_price = MENU[drink] + SIZE_PRICE[size]

topping_total = sum(
    TOPPING_PRICE[t] for t in toppings
)

unit_price = drink_price + topping_total

st.info(
    f"Giá mỗi ly: {unit_price:,.0f} VNĐ"
)

if st.button("➕ THÊM VÀO ĐƠN HÀNG", use_container_width=True):
    st.session_state.cart.append({
        "Tên món": drink,
        "Size": size,
        "T
