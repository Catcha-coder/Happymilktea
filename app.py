
import streamlit as st
import pandas as pd
from datetime import datetime
import uuid

# ==========================================
# 1. CẤU HÌNH TRANG
# ==========================================

st.set_page_config(
    page_title="Happy Milk Tea POS",
    page_icon="🧋",
    layout="wide"
)

# ==========================================
# 2. CSS GIAO DIỆN
# ==========================================

st.markdown("""
<style>
    .stApp {
        background-color: #FFF9F2;
    }

    h1 {
        color: #8B4513;
        text-align: center;
        font-weight: 800;
    }

    h2, h3 {
        color: #9B5D35;
    }

    div.stButton > button {
        background-color: #B8754D;
        color: white;
        border-radius: 10px;
        border: none;
        font-weight: bold;
        min-height: 42px;
    }

    div.stButton > button:hover {
        background-color: #8B4513;
        color: white;
    }

    [data-testid="stMetric"] {
        background-color: #FFFFFF;
        padding: 15px;
        border-radius: 12px;
        border: 1px solid #EAD7C5;
    }

    .header-box {
        background-color: #F5E2D0;
        padding: 20px;
        border-radius: 15px;
        text-align: center;
        margin-bottom: 20px;
    }
</style>
""", unsafe_allow_html=True)

# ==========================================
# 3. DỮ LIỆU MENU
# ==========================================

MENU = {
    "Trà sữa truyền thống": 30000,
    "Trà sữa trân châu đường đen": 35000,
    "Trà sữa matcha": 35000,
    "Trà sữa socola": 35000,
    "Trà sữa khoai môn": 35000,
    "Trà sữa ô long": 32000,
    "Trà đào": 30000,
    "Trà vải": 30000,
    "Trà chanh": 25000,
    "Trà dâu": 30000,
    "Trà sữa thái xanh": 35000,
    "Trà sữa thái đỏ": 35000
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
    "Flan": 8000,
    "Thạch trái cây": 5000
}

# ==========================================
# 4. KHỞI TẠO SESSION
# ==========================================

if "cart" not in st.session_state:
    st.session_state.cart = []

if "invoices" not in st.session_state:
    st.session_state.invoices = []

if "invoice_counter" not in st.session_state:
    st.session_state.invoice_counter = 0

# ==========================================
# 5. TIÊU ĐỀ
# ==========================================

st.markdown("""
<div class="header-box">
    <h1>🧋 HAPPY MILK TEA</h1>
    <p>Hệ thống quản lý bán hàng và thanh toán</p>
</div>
""", unsafe_allow_html=True)

# ==========================================
# 6. THANH ĐIỀU HƯỚNG
# ==========================================

page = st.sidebar.radio(
    "MENU HỆ THỐNG",
    [
        "🛒 Bán hàng",
        "📊 Thống kê doanh thu",
        "📜 Lịch sử hóa đơn"
    ]
)

# ==========================================
# 7. TRANG BÁN HÀNG
# ==========================================

if page == "🛒 Bán hàng":

    st.subheader("🍹 CHỌN ĐỒ UỐNG")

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
            "Topping",
            list(TOPPING_PRICE.keys())
        )

        ice = st.selectbox(
            "Lượng đá",
            ["100%", "70%", "50%", "30%", "Không đá"]
        )

        sugar = st.selectbox(
            "Lượng đường",
            ["100%", "70%", "50%", "30%", "Không đường"]
        )

    # TÍNH GIÁ
    drink_price = MENU[drink] + SIZE_PRICE[size]

    topping_total = sum(
        TOPPING_PRICE[t] for t in toppings
    )

    unit_price = drink_price + topping_total

    st.info(
        f"Giá mỗi ly: {unit_price:,.0f} VNĐ"
    )

    if st.button("➕ THÊM VÀO GIỎ HÀNG", use_container_width=True):

        st.session_state.cart.append({
            "Mã món": str(uuid.uuid4())[:8],
            "Tên món": drink,
            "Size": size,
            "Topping": ", ".join(toppings) if toppings else "Không",
            "Đá": ice,
            "Đường": sugar,
            "Số lượng": int(quantity),
            "Đơn giá": unit_price,
            "Thành tiền": unit_price * quantity
        })

        st.success("Đã thêm sản phẩm vào giỏ hàng!")

    # ======================================
    # GIỎ HÀNG
    # ======================================

    st.divider()
    st.subheader("🛒 GIỎ HÀNG")

    if st.session_state.cart:

        df = pd.DataFrame(st.session_state.cart)

        st.dataframe(
            df.drop(columns=["Mã món"]),
            use_container_width=True,
            hide_index=True
        )

        # XÓA MÓN
        product_codes = [
            item["Mã món"] for item in st.session_state.cart
        ]

        selected_code = st.selectbox(
            "Chọn món muốn xóa",
            product_codes,
            format_func=lambda code: next(
                item["Tên món"] + " - " + code
                for item in st.session_state.cart
                if item["Mã món"] == code
            )
        )

        if st.button("❌ XÓA MÓN ĐÃ CHỌN"):
            st.session_state.cart = [
                item for item in st.session_state.cart
                if item["Mã món"] != selected_code
            ]
            st.rerun()

        # ==================================
        # TÍNH TIỀN
        # ==================================

        subtotal = sum(
            item["Thành tiền"]
            for item in st.session_state.cart
        )

        st.divider()
        st.subheader("💰 THANH TOÁN")

        col1, col2 = st.columns(2)

        with col1:

            discount = st.number_input(
                "Giảm giá (VNĐ)",
                min_value=0,
                max_value=int(subtotal),
                value=0,
                step=5000
            )

            vat_rate = st.number_input(
                "VAT (%)",
                min_value=0.0,
                max_value=100.0,
                value=0.0,
                step=1.0
            )

        total_before_vat = subtotal - discount

        vat = round(total_before_vat * vat_rate / 100)

        final_total = total_before_vat + vat

        with col2:

            customer_money = st.number_input(
                "Tiền khách đưa (VNĐ)",
                min_value=0,
                value=int(final_total),
                step=10000
            )

        change = customer_money - final_total

        # HIỂN THỊ TỔNG TIỀN

        a, b, c = st.columns(3)

        a.metric(
            "Tạm tính",
            f"{subtotal:,.0f} đ"
        )

        b.metric(
            "Giảm giá",
            f"{discount:,.0f} đ"
        )

        c.metric(
            "TỔNG THANH TOÁN",
            f"{final_total:,.0f} đ"
        )

        if change >= 0:
            st.success(
                f"💵 Tiền thối lại: {change:,.0f} VNĐ"
            )
        else:
            st.warning(
                f"Khách còn thiếu: {-change:,.0f} VNĐ"
            )

        # ==================================
        # HOÀN TẤT THANH TOÁN
        # ==================================

        if st.button(
            "💳 XÁC NHẬN THANH TOÁN",
            use_container_width=True
        ):

            if customer_money < final_total:
                st.error("Khách chưa đưa đủ tiền!")

            else:

                st.session_state.invoice_counter += 1

                invoice = {
                    "Mã hóa đơn": (
                        f"HD{st.session_state.invoice_counter:04d}"
                    ),
                    "Thời gian": datetime.now().strftime(
                        "%d/%m/%Y %H:%M:%S"
                    ),
                    "Sản phẩm": st.session_state.cart.copy(),
                    "Tạm tính": subtotal,
                    "Giảm giá": discount,
                    "VAT": vat,
                    "Tổng tiền": final_total,
                    "Khách đưa": customer_money,
                    "Tiền thối": change
                }

                st.session_state.invoices.append(invoice)

                st.session_state.cart = []

                st.session_state["last_invoice"] = invoice

                st.success("🎉 THANH TOÁN THÀNH CÔNG!")

                st.rerun()

    else:

        st.info("Giỏ hàng đang trống. Hãy chọn đồ uống!")

    # ======================================
    # HIỂN THỊ HÓA ĐƠN VỪA THANH TOÁN
    # ======================================

    if st.session_state.get("last_invoice"):

        inv = st.session_state.last_invoice

        st.divider()
        st.subheader("🧾 HÓA ĐƠN VỪA THANH TOÁN")

        st.markdown(f"""
        **HAPPY MILK TEA**

        Mã hóa đơn: {inv['Mã hóa đơn']}

        Thời gian: {inv['Thời gian']}

        --------------------------------

        **Chi tiết sản phẩm**
        """)

        invoice_df = pd.DataFrame(inv["Sản phẩm"])

        st.dataframe(
            invoice_df.drop(columns=["Mã món"]),
            use_container_width=True,
            hide_index=True
        )

        invoice_text = f"""
HAPPY MILK TEA
====================================
Mã hóa đơn: {inv['Mã hóa đơn']}
Thời gian: {inv['Thời gian']}

CHI TIẾT ĐƠN HÀNG
{invoice_df.drop(columns=["Mã món"]).to_string(index=False)}

====================================
Tạm tính: {inv['Tạm tính']:,.0f} VNĐ
Giảm giá: {inv['Giảm giá']:,.0f} VNĐ
VAT: {inv['VAT']:,.0f} VNĐ

TỔNG THANH TOÁN: {inv['Tổng tiền']:,.0f} VNĐ

Khách đưa: {inv['Khách đưa']:,.0f} VNĐ
Tiền thối: {inv['Tiền thối']:,.0f} VNĐ

====================================
        CAM ON QUY KHACH!
"""

        st.download_button(
            "📥 TẢI HÓA ĐƠN",
            data=invoice_text,
            file_name=f"{inv['Mã hóa đơn']}.txt",
            mime="text/plain",
            use_container_width=True
        )

# ==========================================
# 8. TRANG THỐNG KÊ DOANH THU
# ==========================================

elif page == "📊 Thống kê doanh thu":

    st.subheader("📊 THỐNG KÊ DOANH THU")

    invoices = st.session_state.invoices

    if invoices:

        total_revenue = sum(
            inv["Tổng tiền"] for inv in invoices
        )

        total_orders = len(invoices)

        total_products = sum(
            item["Số lượng"]
            for inv in invoices
            for item in inv["Sản phẩm"]
        )

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Tổng doanh thu",
            f"{total_revenue:,.0f} VNĐ"
        )

        col2.metric(
            "Số hóa đơn",
            total_orders
        )

        col3.metric(
            "Số ly đã bán",
            total_products
        )

        revenue_data = pd.DataFrame([
            {
                "Mã hóa đơn": inv["Mã hóa đơn"],
                "Thời gian": inv["Thời gian"],
                "Tổng tiền": inv["Tổng tiền"]
            }
            for inv in invoices
        ])

        st.subheader("Doanh thu từng hóa đơn")

        st.dataframe(
            revenue_data,
            use_container_width=True,
            hide_index=True
        )

        st.bar_chart(
            revenue_data.set_index("Mã hóa đơn")["Tổng tiền"]
        )

        st.download_button(
            "📥 XUẤT BÁO CÁO EXCEL (CSV)",
            data=revenue_data.to_csv(index=False).encode("utf-8-sig"),
            file_name="bao_cao_doanh_thu.csv",
            mime="text/csv"
        )

    else:

        st.info("Chưa có dữ liệu doanh thu!")

# ==========================================
# 9. TRANG LỊCH SỬ HÓA ĐƠN
# ==========================================

elif page == "📜 Lịch sử hóa đơn":

    st.subheader("📜 LỊCH SỬ HÓA ĐƠN")

    invoices = st.session_state.invoices

    if invoices:

        invoice_table = pd.DataFrame([
            {
                "Mã hóa đơn": inv["Mã hóa đơn"],
                "Thời gian": inv["Thời gian"],
                "Tổng tiền": inv["Tổng tiền"],
                "Số sản phẩm": sum(
                    item["Số lượng"] for item in inv["Sản phẩm"]
                )
            }
            for inv in invoices
        ])

        st.dataframe(
            invoice_table,
            use_container_width=True,
            hide_index=True
        )

        selected_invoice = st.selectbox(
            "Chọn hóa đơn để xem chi tiết",
            [inv["Mã hóa đơn"] for inv in invoices]
        )

        detail = next(
            inv for inv in invoices
            if inv["Mã hóa đơn"] == selected_invoice
        )

        st.divider()

        st.write(f"**Mã hóa đơn:** {detail['Mã hóa đơn']}")
        st.write(f"**Thời gian:** {detail['Thời gian']}")

        st.dataframe(
            pd.DataFrame(detail["Sản phẩm"]).drop(
                columns=["Mã món"]
            ),
            use_container_width=True,
            hide_index=True
        )

        st.metric(
            "Tổng thanh toán",
            f"{detail['Tổng tiền']:,.0f} VNĐ"
        )

    else:

        st.info("Chưa có hóa đơn nào được thanh toán.")

# ==========================================
# 10. FOOTER
# ==========================================

st.divider()

st.markdown(
    "<center>🧋 HAPPY MILK TEA - THANK YOU!</center>",
    unsafe_allow_html=True
)
