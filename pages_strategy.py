"""
ПРАКТИЧЕСКИЕ РАБОТЫ №4 и №5
Файл: pages_strategy.py
Назначение: Дашборд и аналитика (KPI, графики, рейтинг точек, CSV) + Финансовый отчет P&L
Уровень архитектуры: АНАЛИТИЧЕСКИЙ + СТРАТЕГИЧЕСКИЙ
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from config import PRODUCTS, SALES_POINTS
from data import (
    calculate_kpi,
    get_sales_by_product,
    get_sales_by_point,
    generate_recommendations,
)

VICE_COLORS = ["#FF2E93", "#00F0FF", "#FF8C42", "#9B5DE5", "#FFD166"]


def page_dashboard_and_analytics():
    """Объединенный раздел: Дашборд KPI + Рейтинг районов + Аналитика продаж и CSV."""
    st.header("📊 Дашборд и аналитика")
    st.info("**Штаб Босса:** Ключевые метрики KPI, рейтинг районов Вайс-Сити и выгрузка отчётов в CSV")

    kpi = calculate_kpi()

    # Верхняя панель KPI
    col1, col2, col3, col4, col5 = st.columns(5)
    col1.metric("💵 Выручка", f"{kpi['revenue']:,} ₽".replace(",", " "))
    margin_delta = kpi["margin"] - 40
    col2.metric("📈 Маржинальность", f"{kpi['margin']}%", delta=f"{margin_delta:+.1f}% от цели")
    col3.metric("💰 Валовая прибыль", f"{kpi['profit']:,} ₽".replace(",", " "))
    turnover_delta = kpi["turnover"] - 60
    col4.metric("🔄 Оборачиваемость", f"{kpi['turnover']}%", delta=f"{turnover_delta:+.1f}% от цели")
    col5.metric("🛒 Средний чек", f"{kpi['avg_check']:,} ₽".replace(",", " "))

    tab_kpi, tab_points, tab_history = st.tabs(["🎯 KPI и рекомендации", "🏆 Рейтинг точек", "📋 История продаж и CSV"])

    with tab_kpi:
        c1, c2 = st.columns(2)
        with c1:
            fig = go.Figure(
                go.Indicator(
                    mode="gauge+number+delta",
                    value=kpi["order_completion"],
                    title={"text": "Выполнение заказов (%)"},
                    delta={"reference": 90, "increasing": {"color": "#00F0FF"}},
                    gauge={
                        "axis": {"range": [0, 100]},
                        "bar": {"color": "#FF2E93"},
                        "steps": [
                            {"range": [0, 60], "color": "rgba(255,46,147,0.2)"},
                            {"range": [60, 85], "color": "rgba(255,140,66,0.25)"},
                            {"range": [85, 100], "color": "rgba(0,240,255,0.25)"},
                        ],
                        "threshold": {"line": {"color": "#FFD166", "width": 4}, "thickness": 0.75, "value": 90},
                    },
                )
            )
            fig.update_layout(height=280, template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)")
            st.plotly_chart(fig, use_container_width=True)

        with c2:
            sales_by_product = get_sales_by_product()
            if sales_by_product:
                fig = px.pie(
                    names=list(sales_by_product.keys()),
                    values=[v["revenue"] for v in sales_by_product.values()],
                    title="Выручка по позициям",
                    hole=0.45,
                    template="plotly_dark",
                    color_discrete_sequence=VICE_COLORS,
                )
                fig.update_layout(height=280, paper_bgcolor="rgba(0,0,0,0)")
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.info("Нет данных о продажах.")

        st.subheader("💡 Рекомендации штаба")
        for rec in generate_recommendations(kpi):
            text = f"**[{rec['category']}] {rec['title']}:** {rec['description']} ➡️ *{rec['action']}*"
            if rec["type"] == "error":
                st.error(text)
            elif rec["type"] == "warning":
                st.warning(text)
            elif rec["type"] == "success":
                st.success(text)
            else:
                st.info(text)

    with tab_points:
        sales_by_point = get_sales_by_point()
        if not sales_by_point:
            st.warning("Нет данных о продажах по точкам.")
        else:
            sorted_points = sorted(sales_by_point.items(), key=lambda x: x[1]["revenue"], reverse=True)
            rating_data = []
            for i, (point, data) in enumerate(sorted_points, 1):
                avg_check = data["revenue"] / data["count"] if data["count"] > 0 else 0
                medal = "🥇" if i == 1 else ("🥈" if i == 2 else ("🥉" if i == 3 else f"#{i}"))
                rating_data.append({
                    "Место": medal,
                    "Точка": point,
                    "Выручка (₽)": data["revenue"],
                    "Продано (шт.)": data["quantity"],
                    "Чеков": data["count"],
                    "Средний чек (₽)": round(avg_check, 1),
                })
            st.dataframe(pd.DataFrame(rating_data), use_container_width=True, hide_index=True)

            c1, c2 = st.columns(2)
            with c1:
                fig = px.bar(
                    x=[p[0] for p in sorted_points],
                    y=[p[1]["revenue"] for p in sorted_points],
                    labels={"x": "Точка", "y": "Выручка (₽)"},
                    color=[p[0] for p in sorted_points],
                    title="Выручка по районам",
                    template="plotly_dark",
                    color_discrete_sequence=VICE_COLORS,
                )
                fig.update_layout(showlegend=False, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(20,11,34,0.6)")
                st.plotly_chart(fig, use_container_width=True)
            with c2:
                fig = px.pie(
                    names=[p[0].split("—")[0].strip() for p in sorted_points],
                    values=[p[1]["revenue"] for p in sorted_points],
                    title="Доля точек в выручке",
                    hole=0.45,
                    template="plotly_dark",
                    color_discrete_sequence=VICE_COLORS,
                )
                fig.update_layout(paper_bgcolor="rgba(0,0,0,0)")
                st.plotly_chart(fig, use_container_width=True)

    with tab_history:
        if st.session_state.sales_log:
            df = pd.DataFrame(st.session_state.sales_log)
            df["Только дата"] = df["Дата"].apply(lambda x: x.split(" ")[0])

            c1, c2, c3 = st.columns(3)
            group_mode = c1.selectbox(
                "Группировка:",
                ["Без группировки", "По дате", "По точке", "По продукту", "По дате и точке", "По точке и продукту"],
            )
            filter_point = c2.selectbox("Фильтр по точке:", ["Все точки"] + SALES_POINTS)
            filter_product = c3.selectbox("Фильтр по товару:", ["Все товары"] + list(PRODUCTS.keys()))

            filtered_df = df.copy()
            if filter_point != "Все точки":
                filtered_df = filtered_df[filtered_df["Точка"] == filter_point]
            if filter_product != "Все товары":
                filtered_df = filtered_df[filtered_df["Продукт"] == filter_product]

            if len(filtered_df) > 0:
                if group_mode == "Без группировки":
                    display_df = filtered_df[["Дата", "Точка", "Продукт", "Количество", "Сумма"]].iloc[::-1]
                elif group_mode == "По дате":
                    display_df = filtered_df.groupby("Только дата").agg({"Количество": "sum", "Сумма": "sum"}).reset_index()
                    display_df.columns = ["Дата", "Продано (шт.)", "Выручка (₽)"]
                elif group_mode == "По точке":
                    display_df = filtered_df.groupby("Точка").agg({"Количество": "sum", "Сумма": "sum"}).reset_index()
                    display_df.columns = ["Точка", "Продано (шт.)", "Выручка (₽)"]
                elif group_mode == "По продукту":
                    display_df = filtered_df.groupby("Продукт").agg({"Количество": "sum", "Сумма": "sum"}).reset_index()
                    display_df.columns = ["Продукт", "Продано (шт.)", "Выручка (₽)"]
                elif group_mode == "По дате и точке":
                    display_df = filtered_df.groupby(["Только дата", "Точка"]).agg({"Количество": "sum", "Сумма": "sum"}).reset_index()
                    display_df.columns = ["Дата", "Точка", "Продано (шт.)", "Выручка (₽)"]
                else:
                    display_df = filtered_df.groupby(["Точка", "Продукт"]).agg({"Количество": "sum", "Сумма": "sum"}).reset_index()
                    display_df.columns = ["Точка", "Продукт", "Продано (шт.)", "Выручка (₽)"]

                st.dataframe(display_df, use_container_width=True, hide_index=True)

                csv = display_df.to_csv(index=False).encode("utf-8-sig")
                st.download_button(
                    "📥 Скачать отчёт (CSV)",
                    data=csv,
                    file_name=f"vice_tea_report_{group_mode.replace(' ', '_')}.csv",
                    mime="text/csv",
                )
            else:
                st.warning("Нет данных по выбранным фильтрам.")
        else:
            st.info("История продаж пока пуста.")


def page_financial_report():
    """Финансовый отчет и P&L (отчет о прибылях и убытках)."""
    st.header("💰 Финансовый отчёт (P&L)")
    st.info("**Стратегический модуль:** Маржинальность ассортимента и отчёт о прибылях и убытках")

    kpi = calculate_kpi()

    c1, c2, c3 = st.columns(3)
    c1.metric("💵 Выручка", f"{kpi['revenue']:,} ₽".replace(",", " "))
    c1.metric("🏭 Себестоимость", f"{kpi['cost']:,} ₽".replace(",", " "))
    c2.metric("💰 Валовая прибыль", f"{kpi['profit']:,} ₽".replace(",", " "))
    c2.metric("📈 Маржинальность", f"{kpi['margin']}%")
    c3.metric("🛒 Средний чек", f"{kpi['avg_check']:,} ₽".replace(",", " "))
    c3.metric("🧾 Количество продаж", kpi["sales_count"])

    st.divider()

    col1, col2 = st.columns(2)
    with col1:
        st.subheader("📊 Маржинальность ассортимента")
        margin_data = [
            {
                "Продукт": product,
                "Цена (₽)": info["price"],
                "Себестоимость (₽)": info["cost"],
                "Маржа (₽)": info["price"] - info["cost"],
                "Маржа (%)": round(((info["price"] - info["cost"]) / info["price"]) * 100, 1),
            }
            for product, info in PRODUCTS.items()
        ]
        st.dataframe(pd.DataFrame(margin_data), use_container_width=True, hide_index=True)

    with col2:
        st.subheader("📋 P&L (Отчёт о прибылях и убытках)")
        ops_expenses = int(kpi["revenue"] * 0.15)
        net_profit = kpi["profit"] - ops_expenses

        pl_data = [
            {"Статья": "💵 Выручка от реализации", "Сумма (₽)": kpi["revenue"]},
            {"Статья": "🏭 Себестоимость продукции", "Сумма (₽)": -kpi["cost"]},
            {"Статья": "💰 ВАЛОВАЯ ПРИБЫЛЬ", "Сумма (₽)": kpi["profit"]},
            {"Статья": "🏢 Операционные расходы (15%)", "Сумма (₽)": -ops_expenses},
            {"Статья": "💎 ЧИСТАЯ ПРИБЫЛЬ", "Сумма (₽)": net_profit},
        ]
        df_pl = pd.DataFrame(pl_data)
        st.dataframe(df_pl, use_container_width=True, hide_index=True)

        if net_profit > 0:
            st.success(f"✅ Бизнес в плюсе! Чистая прибыль: {net_profit:,} ₽".replace(",", " "))
        elif net_profit == 0:
            st.warning("⚠️ Предприятие работает в ноль.")
        else:
            st.error(f"❌ Убыток: {abs(net_profit):,} ₽".replace(",", " "))

        csv = df_pl.to_csv(index=False).encode("utf-8-sig")
        st.download_button(
            "📥 Скачать P&L отчёт (CSV)",
            data=csv,
            file_name="vice_tea_pl_report.csv",
            mime="text/csv",
        )
