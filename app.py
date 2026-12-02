
import streamlit as st
import pandas as pd
import os
import uuid
from datetime import datetime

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
# 5. SESSION STATE
# ============================================

if "cart" not in st.session_state:
    st.session_state.cart = []

if "invoices" not in st.session_state:
    st.session_state.invoices = []

if "last_invoice" not in st.session_state:
    st.session_state.last_invoice = None

if "selected_drink" not in st.session_state:
    st.session_state.selected_drink = None

if "selected_toppings" not in st.session_state:
    st.session_state.selected_toppings = []

if "order_counter" not in st.session_state:
    st.session_state.order_counter = 0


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
# 8. SIDEBAR
# ============================================

st.sidebar.title("🧋 HAPPY MILK TEA")

page = st.sidebar.radio(
    "CHỨC NĂNG",
    [
        "🛒 Bán hàng",
        "📊 Doanh thu",
        "📜 Lịch sử hóa đơn"
    ]
)

st.sidebar.divider()

st.sidebar.info(
    "Happy Milk Tea POS\n\n"
    "Phần mềm quản lý đơn hàng và thanh toán."
)

# ============================================
# 9. SALES PAGE
# ============================================

if page == "🛒 Bán hàng":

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

                st.session_state.order_counter += 1

                invoice = {
                    "Mã hóa đơn": (
                        f"HD{st.session_state.order_counter:04d}"
                    ),
                    "Thời gian": datetime.now().strftime(
                        "%d/%m/%Y %H:%M:%S"
                    ),
                    "Khách hàng": customer_name or "Khách lẻ",
                    "Số điện thoại": customer_phone or "Không có",
                    "Phương thức": payment_method,
                    "Sản phẩm": st.session_state.cart.copy(),
                    "Tạm tính": subtotal,
                    "Giảm giá": discount,
                    "VAT": vat,
                    "Tổng tiền": final_total,
                    "Khách đưa": customer_money,
                    "Tiền thối": change
                }

                st.session_state.invoices.append(invoice)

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
# 10. REVENUE PAGE
# ============================================

elif page == "📊 Doanh thu":

    st.title("📊 THỐNG KÊ DOANH THU")

    invoices = st.session_state.invoices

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
# 11. INVOICE HISTORY PAGE
# ============================================

elif page == "📜 Lịch sử hóa đơn":

    st.title("📜 LỊCH SỬ HÓA ĐƠN")

    invoices = st.session_state.invoices

    if invoices:

        history_df = pd.DataFrame([
            {
                "Mã hóa đơn": inv["Mã hóa đơn"],
                "Thời gian": inv["Thời gian"],
                "Khách hàng": inv["Khách hàng"],
                "Phương thức": inv["Phương thức"],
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
# 12. FOOTER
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
