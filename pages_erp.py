"""
ПРАКТИЧЕСКИЕ РАБОТЫ №2, №4 и №5
Файл: pages_erp.py
Назначение: Объединенные ERP-разделы (Фасовка и планирование, Склад и логистика)
Уровень архитектуры: ОПЕРАЦИОННЫЙ (ERP) + ПРОГНОЗИРОВАНИЕ
"""

import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import datetime

from config import PRODUCTS, SALES_POINTS
from data import (
    get_pending_orders,
    complete_order,
    format_order_for_display,
    generate_production_plan,
)

VICE_COLORS = ["#FF2E93", "#00F0FF", "#FF8C42", "#9B5DE5", "#FFD166"]


def page_production_and_planning():
    """Раздел ФАСОВКА И ПЛАНИРОВАНИЕ (2 вкладки: Выпуск партий + Прогноз спроса)."""
    st.header("🏭 Фасовка и планирование")
    st.info("**ERP + Стратегия:** Регистрация выпуска новых партий и автоматический прогноз спроса")

    tab_prod, tab_plan = st.tabs(["🔥 Выпуск партий", "🔮 Прогноз спроса и план"])

    with tab_prod:
        col1, col2 = st.columns(2)
        with col1:
            st.subheader("Запустить новую партию")
            with st.form("production_form"):
                product = st.selectbox("Выберите позицию:", options=list(PRODUCTS.keys()))
                quantity = st.number_input("Количество (шт./уп.):", min_value=1, max_value=500, value=15)

                cost = PRODUCTS[product]["cost"] * quantity
                st.write(f"**Себестоимость партии:** {cost:,} ₽".replace(",", " "))

                if st.form_submit_button("✅ Отправить партию на склад", type="primary"):
                    st.session_state.warehouse[product] += quantity
                    st.session_state.production_log.append({
                        "Дата": datetime.now().strftime("%Y-%m-%d %H:%M"),
                        "Продукт": product,
                        "Количество": quantity,
                        "Себестоимость": cost,
                    })
                    st.success(f"✅ На склад поступило: {product} — {quantity} шт.")
                    st.rerun()

        with col2:
            st.subheader("📋 Журнал фасовки")
            if st.session_state.production_log:
                df = pd.DataFrame(st.session_state.production_log[-10:][::-1])
                st.dataframe(df, use_container_width=True, hide_index=True)
                total = sum(p["Количество"] for p in st.session_state.production_log)
                st.metric("Всего выпущено единиц", f"{total} шт.")
            else:
                st.write("Записей пока нет. Запустите первую партию слева.")

    with tab_plan:
        plan = generate_production_plan()
        plan_data = [
            {
                "Продукт": product,
                "Прогноз спроса": data["forecast"],
                "На складе": data["current_stock"],
                "На точках": data["points_stock"],
                "Всего остаток": data["total_stock"],
                "Рекомендуется произвести": data["recommended"],
            }
            for product, data in plan.items()
        ]
        df_plan = pd.DataFrame(plan_data)

        def highlight_production(row):
            if row["Рекомендуется произвести"] > 0:
                return ["background-color: rgba(255, 46, 147, 0.25)"] * len(row)
            return [""] * len(row)

        st.dataframe(df_plan.style.apply(highlight_production, axis=1), use_container_width=True, hide_index=True)

        total_recommended = sum(d["recommended"] for d in plan.values())
        st.metric("🏭 Рекомендуемый объём фасовки", f"{total_recommended} шт.")

        col1, col2 = st.columns(2)
        with col1:
            comparison_data = pd.DataFrame({
                "Продукт": list(plan.keys()),
                "Прогноз спроса": [d["forecast"] for d in plan.values()],
                "Текущий остаток": [d["total_stock"] for d in plan.values()],
            })
            fig = px.bar(
                comparison_data,
                x="Продукт",
                y=["Прогноз спроса", "Текущий остаток"],
                barmode="group",
                title="Прогноз спроса vs Текущие остатки",
                template="plotly_dark",
                color_discrete_sequence=["#FF2E93", "#00F0FF"],
            )
            fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(20,11,34,0.6)")
            st.plotly_chart(fig, use_container_width=True)

        with col2:
            st.subheader("⚡ Быстрый запуск плана")
            if total_recommended > 0:
                for product, data in plan.items():
                    if data["recommended"] > 0:
                        cost = PRODUCTS[product]["cost"] * data["recommended"]
                        st.write(f"• **{product}**: {data['recommended']} шт. ({cost:,} ₽)".replace(",", " "))

                total_cost = sum(PRODUCTS[p]["cost"] * d["recommended"] for p, d in plan.items() if d["recommended"] > 0)
                st.write(f"**Общая себестоимость:** {total_cost:,} ₽".replace(",", " "))

                if st.button("🏭 Произвести всё по плану", type="primary"):
                    for product, data in plan.items():
                        if data["recommended"] > 0:
                            qty = data["recommended"]
                            cost = PRODUCTS[product]["cost"] * qty
                            st.session_state.warehouse[product] += qty
                            st.session_state.production_log.append({
                                "Дата": datetime.now().strftime("%Y-%m-%d %H:%M"),
                                "Продукт": product,
                                "Количество": qty,
                                "Себестоимость": cost,
                            })
                    st.success("✅ План выполнен! Вся партия поступила на склад.")
                    st.balloons()
                    st.rerun()
            else:
                st.success("✅ Запасов хватает, дополнительная фасовка не требуется.")


def page_warehouse_and_logistics():
    """Раздел СКЛАД И ЛОГИСТИКА (3 вкладки: Остатки, Отгрузка по заказам, Групповая отправка)."""
    st.header("📦 Склад и логистика")
    st.info("**ERP-модуль:** Контроль остатков на центральной базе и экспресс-доставка по районам Вайс-Сити")

    tab_stock, tab_ship, tab_group = st.tabs(["📦 Остатки на базе", "🚁 Выполнение заказов и отгрузка", "📦 Групповая отправка"])

    with tab_stock:
        col1, col2 = st.columns(2)
        with col1:
            warehouse_data = []
            for product, quantity in st.session_state.warehouse.items():
                status = "❌ Пусто" if quantity == 0 else ("⚠️ Мало" if quantity < 15 else "✅ В наличии")
                warehouse_data.append({"Продукт": product, "Количество": quantity, "Статус": status})

            st.dataframe(pd.DataFrame(warehouse_data), use_container_width=True, hide_index=True)
            total = sum(st.session_state.warehouse.values())
            st.metric("Всего единиц на базе", f"{total} шт.")

        with col2:
            if total > 0:
                chart_data = pd.DataFrame({
                    "Продукт": list(st.session_state.warehouse.keys()),
                    "Количество": list(st.session_state.warehouse.values()),
                })
                fig = px.bar(
                    chart_data,
                    x="Продукт",
                    y="Количество",
                    color="Продукт",
                    title="Остатки на складе",
                    template="plotly_dark",
                    color_discrete_sequence=VICE_COLORS,
                )
                fig.update_layout(showlegend=False, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(20,11,34,0.6)")
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.warning("⚠️ База пуста! Запустите выпуск в «Фасовка и планирование».")

    with tab_ship:
        pending_orders = get_pending_orders()
        col1, col2 = st.columns(2)

        with col1:
            st.subheader(f"📋 Активные заказы ({len(pending_orders)})")
            if pending_orders:
                with st.form("order_delivery_form"):
                    order_options = {format_order_for_display(order): order for order in pending_orders}
                    selected_order_text = st.selectbox("Выберите миссию:", options=list(order_options.keys()))
                    selected_order = order_options[selected_order_text]

                    st.write(f"**Точка:** {selected_order['Точка']}")
                    st.write(f"**Груз:** {selected_order['Продукт']} ({selected_order['Количество']} шт.)")

                    available = st.session_state.warehouse[selected_order["Продукт"]]
                    needed = selected_order["Количество"]

                    if available >= needed:
                        st.success(f"✅ На базе доступно: {available} шт.")
                    else:
                        st.error(f"❌ На базе: {available} шт. (нужно {needed} шт.)")

                    if st.form_submit_button("🚁 Отгрузить и закрыть заказ", type="primary"):
                        if available >= needed:
                            point = selected_order["Точка"]
                            product = selected_order["Продукт"]
                            quantity = selected_order["Количество"]

                            st.session_state.warehouse[product] -= quantity
                            st.session_state.points_stock[point][product] += quantity
                            st.session_state.delivery_log.append({
                                "Дата": datetime.now().strftime("%Y-%m-%d %H:%M"),
                                "Точка": point,
                                "Продукт": product,
                                "Количество": quantity,
                                "Тип": "По заказу",
                            })
                            complete_order(selected_order["index"])
                            st.success("✅ Заказ отгружен!")
                            st.rerun()
                        else:
                            st.error("❌ Недостаточно товара на складе!")
            else:
                st.info("📭 Все заказы выполнены.")

        with col2:
            st.subheader("🏎️ Ручная отгрузка на точку")
            with st.form("manual_delivery_form"):
                point = st.selectbox("Точка назначения:", options=SALES_POINTS)
                product = st.selectbox("Товар:", options=list(PRODUCTS.keys()))
                available = st.session_state.warehouse[product]
                st.write(f"📦 На базе: **{available} шт.**")

                quantity = st.number_input("Количество:", min_value=1, max_value=max(1, available), value=min(5, max(1, available)))

                if st.form_submit_button("🏎️ Отправить"):
                    if quantity <= available:
                        st.session_state.warehouse[product] -= quantity
                        st.session_state.points_stock[point][product] += quantity
                        st.session_state.delivery_log.append({
                            "Дата": datetime.now().strftime("%Y-%m-%d %H:%M"),
                            "Точка": point,
                            "Продукт": product,
                            "Количество": quantity,
                            "Тип": "Ручная",
                        })
                        st.success(f"✅ Отправлено: {product} ({quantity} шт.) → {point}")
                        st.rerun()
                    else:
                        st.error("❌ Недостаточно товара на базе!")

        st.divider()
        st.subheader("📋 Журнал рейсов")
        if st.session_state.delivery_log:
            st.dataframe(pd.DataFrame(st.session_state.delivery_log[-10:][::-1]), use_container_width=True, hide_index=True)

    with tab_group:
        selected_point = st.selectbox("Выберите точку для полной загрузки:", SALES_POINTS, key="group_point")
        with st.form("group_delivery_form"):
            delivery_quantities = {}
            cols = st.columns(len(PRODUCTS))
            for i, product in enumerate(PRODUCTS.keys()):
                with cols[i]:
                    available = st.session_state.warehouse[product]
                    short_name = product.split("(")[0].strip()
                    delivery_quantities[product] = st.number_input(
                        f"{short_name[:18]}",
                        min_value=0,
                        max_value=max(1, available),
                        value=0,
                        key=f"group_{product}",
                        help=f"На базе: {available} шт.",
                    )

            total_items = sum(delivery_quantities.values())
            st.write(f"**Итого к отправке:** {total_items} шт.")

            if st.form_submit_button("🚁 Отправить всю партию", type="primary") and total_items > 0:
                shortages = [
                    f"{prod} (нужно {qty}, на базе {st.session_state.warehouse[prod]})"
                    for prod, qty in delivery_quantities.items()
                    if qty > st.session_state.warehouse[prod]
                ]
                if shortages:
                    st.error("❌ Недостаточно на базе: " + "; ".join(shortages))
                else:
                    for product, qty in delivery_quantities.items():
                        if qty > 0:
                            st.session_state.warehouse[product] -= qty
                            st.session_state.points_stock[selected_point][product] += qty
                            st.session_state.delivery_log.append({
                                "Дата": datetime.now().strftime("%Y-%m-%d %H:%M"),
                                "Точка": selected_point,
                                "Продукт": product,
                                "Количество": qty,
                                "Тип": "Групповая",
                            })
                    st.success(f"✅ Партия ({total_items} шт.) доставлена на {selected_point}!")
                    st.rerun()
