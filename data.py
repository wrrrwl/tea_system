"""
ПРАКТИЧЕСКИЕ РАБОТЫ №1, №3, №5
Файл: data.py
Назначение: Работа с данными, автозагрузка демо-сценария, заказы, расчет KPI и прогноз спроса
Уровень архитектуры: ИНФОРМАЦИОННЫЙ
"""

import streamlit as st
from config import PRODUCTS, SALES_POINTS


def init_session_state():
    """Инициализация хранилища с автоматической загрузкой стартовых демо-данных."""
    if "demo_initialized" not in st.session_state:
        st.session_state.demo_initialized = True
        load_demo_data()


def get_statistics():
    """Базовая статистика по системе."""
    return {
        "warehouse_total": sum(st.session_state.warehouse.values()),
        "production_count": len(st.session_state.production_log),
        "delivery_count": len(st.session_state.delivery_log),
        "sales_count": len(st.session_state.sales_log),
        "orders_count": len(st.session_state.orders),
    }


def get_pending_orders():
    """Список невыполненных заказов со статусом 'Новый'."""
    pending = []
    for i, order in enumerate(st.session_state.orders):
        if order["Статус"] == "Новый":
            order_copy = order.copy()
            order_copy["index"] = i
            pending.append(order_copy)
    return pending


def complete_order(order_index):
    """Отметить заказ как выполненный."""
    if 0 <= order_index < len(st.session_state.orders):
        st.session_state.orders[order_index]["Статус"] = "✅ Выполнен"


def format_order_for_display(order):
    """Форматирование заказа для выпадающего списка с уникальным номером."""
    order_num = order.get("index", 0) + 1
    return f"#{order_num} | {order['Дата']} | {order['Точка']} | {order['Продукт']} ({order['Количество']} шт.)"


def clear_all_data():
    """Полная очистка данных системы."""
    st.session_state.warehouse = {product: 0 for product in PRODUCTS}
    st.session_state.production_log = []
    st.session_state.delivery_log = []
    st.session_state.sales_log = []
    st.session_state.orders = []
    st.session_state.points_stock = {
        point: {product: 0 for product in PRODUCTS}
        for point in SALES_POINTS
    }


def load_demo_data():
    """Загрузка стартового учебного сценария для VICE TEA."""
    st.session_state.warehouse = {
        "Лунцзин «Пальмовый Рассвет» (100 г)": 48,
        "Дянь Хун «Золото Контрабандиста» (100 г)": 40,
        "Те Гуаньинь «Неоновый Дзен» (100 г)": 55,
        "Купаж «Вайс-Сансет» (100 г)": 62,
        "Чайный сет «Босс Леониды» (Чайник + 3 пиалы)": 16,
    }

    st.session_state.production_log = [
        {"Дата": "2026-12-01 09:30", "Продукт": "Лунцзин «Пальмовый Рассвет» (100 г)", "Количество": 60, "Себестоимость": 33600},
        {"Дата": "2026-12-01 11:15", "Продукт": "Те Гуаньинь «Неоновый Дзен» (100 г)", "Количество": 70, "Себестоимость": 42700},
        {"Дата": "2026-12-02 12:00", "Продукт": "Дянь Хун «Золото Контрабандиста» (100 г)", "Количество": 55, "Себестоимость": 28050},
        {"Дата": "2026-12-02 15:40", "Продукт": "Чайный сет «Босс Леониды» (Чайник + 3 пиалы)", "Количество": 22, "Себестоимость": 40700},
    ]

    st.session_state.points_stock = {
        "Точка 1 — Оушен-Бич (Флагман)": {
            "Лунцзин «Пальмовый Рассвет» (100 г)": 20,
            "Дянь Хун «Золото Контрабандиста» (100 г)": 16,
            "Те Гуаньинь «Неоновый Дзен» (100 г)": 22,
            "Купаж «Вайс-Сансет» (100 г)": 25,
            "Чайный сет «Босс Леониды» (Чайник + 3 пиалы)": 6,
        },
        "Точка 2 — Неоновый Бульвар": {
            "Лунцзин «Пальмовый Рассвет» (100 г)": 14,
            "Дянь Хун «Золото Контрабандиста» (100 г)": 12,
            "Те Гуаньинь «Неоновый Дзен» (100 г)": 15,
            "Купаж «Вайс-Сансет» (100 г)": 18,
            "Чайный сет «Босс Леониды» (Чайник + 3 пиалы)": 4,
        },
        "Точка 3 — ТРЦ Старфиш-Плаза": {
            "Лунцзин «Пальмовый Рассвет» (100 г)": 16,
            "Дянь Хун «Золото Контрабандиста» (100 г)": 14,
            "Те Гуаньинь «Неоновый Дзен» (100 г)": 18,
            "Купаж «Вайс-Сансет» (100 г)": 20,
            "Чайный сет «Босс Леониды» (Чайник + 3 пиалы)": 5,
        },
        "Точка 4 — Пирс Заката": {
            "Лунцзин «Пальмовый Рассвет» (100 г)": 10,
            "Дянь Хун «Золото Контрабандиста» (100 г)": 9,
            "Те Гуаньинь «Неоновый Дзен» (100 г)": 12,
            "Купаж «Вайс-Сансет» (100 г)": 14,
            "Чайный сет «Босс Леониды» (Чайник + 3 пиалы)": 3,
        },
        "Онлайн-синдикат — Экспресс-доставка": {
            "Лунцзин «Пальмовый Рассвет» (100 г)": 24,
            "Дянь Хун «Золото Контрабандиста» (100 г)": 18,
            "Те Гуаньинь «Неоновый Дзен» (100 г)": 20,
            "Купаж «Вайс-Сансет» (100 г)": 26,
            "Чайный сет «Босс Леониды» (Чайник + 3 пиалы)": 7,
        },
    }

    st.session_state.sales_log = [
        {"Дата": "2026-12-01 14:10", "Точка": "Точка 1 — Оушен-Бич (Флагман)", "Продукт": "Лунцзин «Пальмовый Рассвет» (100 г)", "Количество": 10, "Сумма": 13900},
        {"Дата": "2026-12-01 18:45", "Точка": "Точка 3 — ТРЦ Старфиш-Плаза", "Продукт": "Чайный сет «Босс Леониды» (Чайник + 3 пиалы)", "Количество": 3, "Сумма": 13470},
        {"Дата": "2026-12-02 13:30", "Точка": "Точка 2 — Неоновый Бульвар", "Продукт": "Те Гуаньинь «Неоновый Дзен» (100 г)", "Количество": 11, "Сумма": 16390},
        {"Дата": "2026-12-02 20:15", "Точка": "Онлайн-синдикат — Экспресс-доставка", "Продукт": "Дянь Хун «Золото Контрабандиста» (100 г)", "Количество": 10, "Сумма": 12900},
        {"Дата": "2026-12-03 16:20", "Точка": "Точка 1 — Оушен-Бич (Флагман)", "Продукт": "Купаж «Вайс-Сансет» (100 г)", "Количество": 12, "Сумма": 14280},
    ]

    st.session_state.orders = [
        {"Дата": "2026-12-03 17:00", "Точка": "Точка 1 — Оушен-Бич (Флагман)", "Продукт": "Лунцзин «Пальмовый Рассвет» (100 г)", "Количество": 15, "Комментарий": "Срочно на закатную вечеринку", "Статус": "Новый"},
        {"Дата": "2026-12-03 17:45", "Точка": "Точка 4 — Пирс Заката", "Продукт": "Чайный сет «Босс Леониды» (Чайник + 3 пиалы)", "Количество": 4, "Комментарий": "VIP-гостям на яхту", "Статус": "Новый"},
    ]

    st.session_state.delivery_log = [
        {"Дата": "2026-12-01 11:00", "Точка": "Точка 1 — Оушен-Бич (Флагман)", "Продукт": "Лунцзин «Пальмовый Рассвет» (100 г)", "Количество": 20, "Тип": "Ручная"},
        {"Дата": "2026-12-02 10:30", "Точка": "Точка 3 — ТРЦ Старфиш-Плаза", "Продукт": "Те Гуаньинь «Неоновый Дзен» (100 г)", "Количество": 15, "Тип": "По заказу"},
    ]


# === ФУНКЦИИ ДЛЯ СТРАТЕГИЧЕСКОГО УРОВНЯ (ПР №5) ===

def calculate_kpi():
    """Расчет ключевых показателей эффективности (KPI)."""
    production_log = st.session_state.production_log
    sales_log = st.session_state.sales_log
    orders = st.session_state.orders
    warehouse = st.session_state.warehouse

    total_produced = sum(p["Количество"] for p in production_log)
    total_cost = sum(p.get("Себестоимость", 0) for p in production_log)

    total_sold = sum(s["Количество"] for s in sales_log)
    total_revenue = sum(s["Сумма"] for s in sales_log)
    sales_count = len(sales_log)

    total_orders = len(orders)
    completed_orders = len([o for o in orders if o["Статус"] == "✅ Выполнен"])
    pending_orders = total_orders - completed_orders

    margin = ((total_revenue - total_cost) / total_revenue) * 100 if total_revenue > 0 else 0
    turnover = (total_sold / total_produced) * 100 if total_produced > 0 else 0
    order_completion = (completed_orders / total_orders) * 100 if total_orders > 0 else 100
    avg_check = total_revenue / sales_count if sales_count > 0 else 0
    warehouse_total = sum(warehouse.values())
    profit = total_revenue - total_cost

    return {
        "revenue": total_revenue,
        "cost": total_cost,
        "profit": profit,
        "margin": round(margin, 1),
        "avg_check": round(avg_check, 1),
        "produced": total_produced,
        "sold": total_sold,
        "turnover": round(turnover, 1),
        "warehouse": warehouse_total,
        "orders_total": total_orders,
        "orders_completed": completed_orders,
        "orders_pending": pending_orders,
        "order_completion": round(order_completion, 1),
        "production_count": len(production_log),
        "sales_count": sales_count,
    }


def get_sales_by_product():
    """Статистика продаж по сортам чая и сетам."""
    sales_data = {}
    for sale in st.session_state.sales_log:
        product = sale["Продукт"]
        if product not in sales_data:
            sales_data[product] = {"quantity": 0, "revenue": 0, "count": 0}
        sales_data[product]["quantity"] += sale["Количество"]
        sales_data[product]["revenue"] += sale["Сумма"]
        sales_data[product]["count"] += 1
    return sales_data


def get_sales_by_point():
    """Статистика продаж по районам и точкам."""
    sales_data = {}
    for sale in st.session_state.sales_log:
        point = sale["Точка"]
        if point not in sales_data:
            sales_data[point] = {"quantity": 0, "revenue": 0, "count": 0}
        sales_data[point]["quantity"] += sale["Количество"]
        sales_data[point]["revenue"] += sale["Сумма"]
        sales_data[point]["count"] += 1
    return sales_data


def generate_recommendations(kpi):
    """Генерация автоматических рекомендаций в стиле штаба VICE TEA."""
    recommendations = []

    if kpi["margin"] < 30:
        recommendations.append({
            "type": "warning",
            "category": "Финансы",
            "title": "Просадка маржинальности",
            "description": f"Маржинальность ({kpi['margin']}%) ниже целевых 30%.",
            "action": "Продвигайте VIP-сеты «Босс Леониды» и коллекционные улуны.",
        })
    elif kpi["margin"] > 50:
        recommendations.append({
            "type": "success",
            "category": "Финансы",
            "title": "Чистый профит, Босс!",
            "description": f"Маржинальность ({kpi['margin']}%) выше целевой планки.",
            "action": "Держим курс — текущая ценовая политика работает идеально.",
        })

    if kpi["turnover"] < 50 and kpi["produced"] > 0:
        recommendations.append({
            "type": "warning",
            "category": "Операции",
            "title": "Товар залёживается на базе",
            "description": f"Продано только {kpi['turnover']}% от расфасованной партии.",
            "action": "Устройте неоновую дегустацию на Оушен-Бич и снизьте темп фасовки.",
        })

    if kpi["warehouse"] > 150:
        recommendations.append({
            "type": "info",
            "category": "Склад",
            "title": "База забита под завязку",
            "description": f"На складе {kpi['warehouse']} единиц продукции.",
            "action": "Запустите групповую развозку по точкам Вайс-Сити.",
        })
    elif kpi["warehouse"] < 20 and kpi["produced"] > 0:
        recommendations.append({
            "type": "warning",
            "category": "Склад",
            "title": "Запасы на исходе",
            "description": f"На складе всего {kpi['warehouse']} единиц.",
            "action": "Срочно запускайте новую партию в модуле «Фасовка и планирование».",
        })

    if kpi["orders_pending"] > 5:
        recommendations.append({
            "type": "error",
            "category": "Заказы",
            "title": "Затор в логистике",
            "description": f"{kpi['orders_pending']} миссий-заказов ждут отгрузки.",
            "action": "Отправляйте курьеров в модуле «Склад и логистика».",
        })

    if kpi["order_completion"] < 80 and kpi["orders_total"] > 0:
        recommendations.append({
            "type": "warning",
            "category": "Заказы",
            "title": "Низкий процент закрытых миссий",
            "description": f"Выполнено только {kpi['order_completion']}% заявок.",
            "action": "Ускорьте сборку заказов на центральном складе.",
        })
    elif kpi["order_completion"] >= 90 and kpi["orders_total"] > 0:
        recommendations.append({
            "type": "success",
            "category": "Заказы",
            "title": "Миссии выполняются чётко",
            "description": f"Закрыто {kpi['order_completion']}% заказов.",
            "action": "Отличный темп, репутация в городе растёт!",
        })

    if not recommendations:
        recommendations.append({
            "type": "info",
            "category": "Общее",
            "title": "Вайс-Сити под контролем",
            "description": "Все показатели чайного дома в норме.",
            "action": "Продолжайте следить за графиками и спросом.",
        })

    return recommendations


def forecast_demand(product, periods=3):
    """Прогнозирование спроса методом скользящего среднего (+10% страховой запас)."""
    product_sales = [
        s["Количество"]
        for s in st.session_state.sales_log
        if s["Продукт"] == product
    ]
    if not product_sales:
        return 5

    if len(product_sales) >= periods:
        avg = sum(product_sales[-periods:]) / periods
    else:
        avg = sum(product_sales) / len(product_sales)

    return max(1, int(avg * 1.1))


def generate_production_plan():
    """Генерация плана фасовки и комплектации на основе прогноза спроса."""
    plan = {}
    for product in PRODUCTS.keys():
        forecast = forecast_demand(product)
        current_stock = st.session_state.warehouse[product]
        points_stock = sum(
            st.session_state.points_stock[point][product]
            for point in SALES_POINTS
        )
        total_stock = current_stock + points_stock
        recommended = max(0, forecast - current_stock)
        if 0 < recommended < 5:
            recommended = 5

        plan[product] = {
            "forecast": forecast,
            "current_stock": current_stock,
            "points_stock": points_stock,
            "total_stock": total_stock,
            "recommended": recommended,
        }
    return plan
