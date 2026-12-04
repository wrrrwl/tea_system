"""
ПРАКТИЧЕСКАЯ РАБОТА №3
Файл: pages_crm.py
Назначение: CRM-модули (Точки продаж и Заказы)
Уровень архитектуры: ОПЕРАЦИОННЫЙ (CRM)
"""

import streamlit as st
import pandas as pd
from datetime import datetime

from config import PRODUCTS, SALES_POINTS
from data import get_pending_orders


def page_sales_points():
    """Модуль ТОЧКИ ПРОДАЖ — остатки в районах и регистрация розничных продаж."""
    st.header("🌴 Точки продаж Вайс-Сити")
    st.info("**CRM-модуль:** Касса, остатки и розничные продажи в чайных барах")

    selected_point = st.selectbox("Выберите район / точку продаж:", options=SALES_POINTS)
    col1, col2 = st.columns(2)

    with col1:
        st.subheader("📦 Остатки на точке")
        point_stock = st.session_state.points_stock[selected_point]
        stock_data = [
            {
                "Продукт": product,
                "Остаток": qty,
                "Цена": f"{PRODUCTS[product]['price']} ₽",
                "Статус": "✅" if qty > 0 else "❌",
            }
            for product, qty in point_stock.items()
        ]
        st.dataframe(pd.DataFrame(stock_data), use_container_width=True, hide_index=True)
        st.metric("Всего товаров на точке", f"{sum(point_stock.values())} шт.")

    with col2:
        st.subheader("💸 Пробить чек")
        with st.form("sale_form"):
            product = st.selectbox("Товар:", options=list(PRODUCTS.keys()))
            available = st.session_state.points_stock[selected_point][product]
            st.write(f"📦 Доступно на точке: **{available} шт.**")

            quantity = st.number_input("Количество:", min_value=1, max_value=max(1, available), value=1)
            total_sum = PRODUCTS[product]["price"] * quantity
            st.write(f"**Сумма чека:** {total_sum:,} ₽".replace(",", " "))

            if st.form_submit_button("💸 Продать", type="primary"):
                if quantity <= available:
                    st.session_state.points_stock[selected_point][product] -= quantity
                    st.session_state.sales_log.append({
                        "Дата": datetime.now().strftime("%Y-%m-%d %H:%M"),
                        "Точка": selected_point,
                        "Продукт": product,
                        "Количество": quantity,
                        "Сумма": total_sum,
                    })
                    st.success(f"✅ Продано! В кассу поступило: {total_sum:,} ₽".replace(",", " "))
                    st.rerun()
                else:
                    st.error("❌ На точке закончился этот сорт!")

    st.divider()
    st.subheader("📋 Последние продажи на этой точке")
    point_sales = [s for s in st.session_state.sales_log if s["Точка"] == selected_point]
    if point_sales:
        st.dataframe(pd.DataFrame(point_sales[-10:][::-1]), use_container_width=True, hide_index=True)
    else:
        st.write("Продаж на этой точке пока не было.")


def page_orders():
    """Модуль ЗАКАЗЫ — создание заявок от точек и клиентов."""
    st.header("📋 Заказы и миссии на поставку")
    st.info("**CRM-модуль:** Заявки на подвоз чая и VIP-сетов (выполняются в разделе «Склад и логистика»)")

    pending = get_pending_orders()
    total_orders = len(st.session_state.orders)
    completed = total_orders - len(pending)

    col1, col2, col3 = st.columns(3)
    col1.metric("📋 Всего заказов", total_orders)
    col2.metric("⏳ В ожидании", len(pending))
    col3.metric("✅ Выполнено", completed)

    st.divider()
    col1, col2 = st.columns(2)

    with col1:
        st.subheader("➕ Новая заявка")
        with st.form("order_form"):
            point = st.selectbox("Точка / Канал:", SALES_POINTS)
            product = st.selectbox("Товар:", list(PRODUCTS.keys()))
            quantity = st.number_input("Количество:", min_value=1, max_value=200, value=10)
            comment = st.text_input("Комментарий:", placeholder="Срочно на закат")

            if st.form_submit_button("📋 Создать заказ", type="primary"):
                st.session_state.orders.append({
                    "Дата": datetime.now().strftime("%Y-%m-%d %H:%M"),
                    "Точка": point,
                    "Продукт": product,
                    "Количество": quantity,
                    "Комментарий": comment,
                    "Статус": "Новый",
                })
                st.success("✅ Заказ принят! Отправляйтесь в «Склад и логистика» для отгрузки.")
                st.rerun()

    with col2:
        st.subheader("📋 Список заказов")
        if st.session_state.orders:
            st.dataframe(pd.DataFrame(st.session_state.orders[::-1]), use_container_width=True, hide_index=True)
        else:
            st.write("Заказов пока нет.")

        if pending:
            st.warning(f"⚠️ Активных заказов в очереди: {len(pending)}. Выполните их в «Склад и логистика».")
