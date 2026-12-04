"""
ПРАКТИЧЕСКИЕ РАБОТЫ №1–№5 (КОМПАКТНАЯ ВЕРСИЯ — 7 РАЗДЕЛОВ, СТИЛЬ GTA 6 / VICE CITY)
Файл: app.py
Назначение: Главный файл приложения «VICE TEA — Чайный дом»
Уровень архитектуры: СЛОЙ ПРЕДСТАВЛЕНИЯ
"""

import base64
import os
from datetime import datetime

import streamlit as st

from config import PAGE_CONFIG, PRODUCTS, COLLECTION_CARDS
from data import init_session_state, load_demo_data, clear_all_data
from pages_erp import page_production_and_planning, page_warehouse_and_logistics
from pages_crm import page_sales_points, page_orders
from pages_strategy import page_dashboard_and_analytics, page_financial_report

BASE_DIR = os.path.dirname(os.path.abspath(__file__))


def inject_vice_theme():
    """Глобальная неоновая тема Vice City для всего интерфейса Streamlit."""
    st.markdown(
        """
        <style>
            @import url('https://fonts.googleapis.com/css2?family=Oswald:wght@500;600;700&family=Montserrat:wght@400;500;600;700&display=swap');

            .stApp {
                background: radial-gradient(circle at top right, #2A0F3D 0%, #12081D 48%, #0B0613 100%);
                color: #F7F2FF;
                font-family: 'Montserrat', sans-serif;
            }
            section[data-testid="stSidebar"] {
                background: linear-gradient(180deg, #190929 0%, #0D0616 100%);
                border-right: 1px solid rgba(255, 46, 147, 0.35);
            }
            section[data-testid="stSidebar"] * {
                color: #F7F2FF !important;
            }
            h1, h2, h3 {
                font-family: 'Oswald', sans-serif !important;
                letter-spacing: 0.04em;
            }
            div[data-testid="stMetric"] {
                background: rgba(34, 15, 53, 0.85);
                border: 1px solid rgba(0, 240, 255, 0.28);
                border-radius: 12px;
                padding: 12px 16px;
                box-shadow: 0 0 18px rgba(255, 46, 147, 0.12);
            }
            div[data-testid="stMetricLabel"] { color: #C9B6E4 !important; }
            div[data-testid="stMetricValue"] { color: #FFFFFF !important; }
            .stButton > button[kind="primary"], .stFormSubmitButton > button[kind="primary"] {
                background: linear-gradient(90deg, #FF2E93 0%, #FF8C42 100%) !important;
                color: #FFFFFF !important;
                border: none !important;
                font-weight: 700 !important;
                letter-spacing: 0.06em;
                text-transform: uppercase;
                box-shadow: 0 0 18px rgba(255, 46, 147, 0.45);
            }
            .stButton > button[kind="primary"]:hover, .stFormSubmitButton > button[kind="primary"]:hover {
                filter: brightness(1.1);
            }
        </style>
        """,
        unsafe_allow_html=True,
    )


def get_image_data_uri(path_without_ext):
    """Загружает локальное изображение (.jpg/.jpeg/.png/.webp) относительно папки app.py."""
    base = os.path.join(BASE_DIR, path_without_ext.rsplit(".", 1)[0])
    for ext in (".jpg", ".jpeg", ".png", ".webp"):
        full_path = base + ext
        if os.path.exists(full_path):
            mime = "image/png" if ext == ".png" else ("image/webp" if ext == ".webp" else "image/jpeg")
            with open(full_path, "rb") as f:
                encoded = base64.b64encode(f.read()).decode("utf-8")
            return f"data:{mime};base64,{encoded}"

    svg = (
        "<svg xmlns='http://www.w3.org/2000/svg' width='800' height='600'>"
        "<defs><linearGradient id='g' x1='0' y1='0' x2='1' y2='1'>"
        "<stop offset='0%' stop-color='%23FF2E93'/><stop offset='100%' stop-color='%23190929'/>"
        "</linearGradient></defs>"
        "<rect width='800' height='600' fill='url(%23g)'/>"
        "<text x='50%' y='50%' dominant-baseline='middle' text-anchor='middle' "
        "fill='#FFFFFF' font-family='sans-serif' font-size='34' font-weight='bold'>VICE TEA</text>"
        "</svg>"
    )
    return "data:image/svg+xml;utf8," + svg


def page_home():
    """Главная страница — чистая неоновая витрина VICE TEA без лишних таблиц + быстрый заказ."""
    hero_uri = get_image_data_uri("static/images/banner.jpg")
    phil_uri = get_image_data_uri("static/images/philosophy.jpg")
    tins_uri = get_image_data_uri("static/images/tins_banner.jpg")
    journal_uri = get_image_data_uri("static/images/journal.jpg")

    cards_html = ""
    for card in COLLECTION_CARDS:
        card_uri = get_image_data_uri(card["image"])
        price = PRODUCTS[card["product_key"]]["price"]
        price_str = f"{price:,}".replace(",", " ")
        bars_html = ""
        for stat_name, stat_val in card["stats"].items():
            bars_html += f"""
            <div class="vt-stat-row">
                <span>{stat_name}</span>
                <div class="vt-bar-bg"><div class="vt-bar-fill" style="width:{stat_val}%;"></div></div>
            </div>
            """
        cards_html += f"""
        <div class="vt-card">
            <div class="vt-card-img-wrap">
                <img src="{card_uri}" alt="{card['title']}">
                <span class="vt-badge">{card['badge']}</span>
            </div>
            <div class="vt-card-body">
                <div class="vt-card-title">{card['title']}</div>
                <div class="vt-card-sub">{card['subtitle']}</div>
                <div class="vt-stats">{bars_html}</div>
                <div class="vt-card-footer">
                    <span class="vt-price">{price_str} ₽</span>
                    <a href="#online-order" class="vt-mini-btn">ЗАБРАТЬ →</a>
                </div>
            </div>
        </div>
        """

    storefront_html = f"""
    <style>
        .vt-wrap {{
            background: #12081D;
            color: #FFFFFF;
            border: 1px solid rgba(255, 46, 147, 0.45);
            border-radius: 18px;
            overflow: hidden;
            box-shadow: 0 0 40px rgba(255, 46, 147, 0.18);
            margin-bottom: 1.8rem;
        }}
        .vt-hero {{
            position: relative;
            min-height: 500px;
            display: flex;
            flex-direction: column;
            justify-content: space-between;
            padding: 26px 40px 38px 40px;
            overflow: hidden;
        }}
        .vt-hero-bg {{ position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; }}
        .vt-hero-overlay {{
            position: absolute; inset: 0;
            background: linear-gradient(90deg, rgba(14, 5, 24, 0.88) 0%, rgba(14, 5, 24, 0.48) 52%, rgba(14, 5, 24, 0.15) 100%);
        }}
        .vt-nav {{ position: relative; z-index: 2; display: flex; align-items: center; justify-content: space-between; }}
        .vt-logo {{
            font-family: 'Oswald', sans-serif; font-size: 28px; font-weight: 700; letter-spacing: 0.12em;
            background: linear-gradient(90deg, #FFD166, #FF2E93, #00F0FF);
            -webkit-background-clip: text; -webkit-text-fill-color: transparent; text-transform: uppercase;
        }}
        .vt-logo-sub {{ font-size: 9px; letter-spacing: 0.3em; color: #00F0FF; text-transform: uppercase; }}
        .vt-stars {{ color: #FFD166; font-size: 14px; letter-spacing: 3px; text-shadow: 0 0 10px rgba(255, 209, 102, 0.8); }}
        .vt-hero-body {{ position: relative; z-index: 2; max-width: 520px; margin-top: 64px; }}
        .vt-pill {{
            display: inline-block; padding: 6px 14px; border-radius: 999px;
            border: 1px solid #00F0FF; background: rgba(0, 240, 255, 0.14);
            color: #00F0FF; font-size: 10px; font-weight: 700; letter-spacing: 0.2em; text-transform: uppercase; margin-bottom: 14px;
        }}
        .vt-hero-title {{
            font-family: 'Oswald', sans-serif; font-size: 54px; font-weight: 700; line-height: 1.03;
            text-transform: uppercase; margin: 0; text-shadow: 0 4px 24px rgba(255, 46, 147, 0.65);
        }}
        .vt-hero-title span {{
            background: linear-gradient(90deg, #FFD166 0%, #FF2E93 100%);
            -webkit-background-clip: text; -webkit-text-fill-color: transparent;
        }}
        .vt-hero-desc {{ font-size: 14px; line-height: 1.65; color: #EFE6FF; margin-top: 14px; text-shadow: 0 2px 8px rgba(0,0,0,0.8); }}
        .vt-cta {{
            display: inline-block; margin-top: 24px; padding: 14px 30px;
            background: linear-gradient(90deg, #FF2E93 0%, #FF8C42 100%);
            color: #FFFFFF; font-family: 'Oswald', sans-serif; font-size: 15px; letter-spacing: 0.16em;
            text-transform: uppercase; text-decoration: none; border-radius: 6px;
            box-shadow: 0 0 24px rgba(255, 46, 147, 0.6);
        }}
        .vt-strip {{
            display: grid; grid-template-columns: repeat(3, 1fr);
            background: linear-gradient(90deg, #1E0B32 0%, #2B0F40 50%, #160A26 100%);
            border-top: 1px solid rgba(0, 240, 255, 0.35); border-bottom: 1px solid rgba(255, 46, 147, 0.35);
            padding: 22px 36px; gap: 20px;
        }}
        .vt-strip-item {{ display: flex; align-items: center; gap: 14px; }}
        .vt-strip-icon {{ font-size: 24px; }}
        .vt-strip-title {{ font-family: 'Oswald', sans-serif; font-size: 15px; letter-spacing: 0.1em; color: #FFD166; text-transform: uppercase; }}
        .vt-strip-sub {{ font-size: 11px; color: #D9C8F0; }}
        .vt-phil {{ display: grid; grid-template-columns: 1.15fr 1fr; background: #160926; }}
        .vt-phil-img img {{ width: 100%; height: 100%; min-height: 340px; object-fit: cover; display: block; }}
        .vt-phil-text {{
            padding: 42px; display: flex; flex-direction: column; justify-content: center;
            background: radial-gradient(circle at bottom right, rgba(255, 46, 147, 0.22), transparent 60%);
        }}
        .vt-kicker {{ font-size: 10px; font-weight: 700; letter-spacing: 0.26em; color: #00F0FF; text-transform: uppercase; }}
        .vt-sec-title {{ font-family: 'Oswald', sans-serif; font-size: 36px; line-height: 1.1; text-transform: uppercase; margin: 10px 0 14px 0; color: #FFFFFF; }}
        .vt-phil-desc {{ font-size: 13px; line-height: 1.7; color: #DFD2F5; }}
        .vt-collection {{ padding: 44px 36px; background: #11071C; }}
        .vt-col-head {{ text-align: center; margin-bottom: 28px; }}
        .vt-grid {{ display: grid; grid-template-columns: repeat(5, 1fr); gap: 18px; }}
        .vt-card {{
            background: #1B0D2E; border: 1px solid rgba(255, 46, 147, 0.35); border-radius: 14px;
            overflow: hidden; display: flex; flex-direction: column; justify-content: space-between;
            transition: transform 0.25s ease, box-shadow 0.25s ease;
        }}
        .vt-card:hover {{ transform: translateY(-5px); box-shadow: 0 12px 28px rgba(0, 240, 255, 0.22); border-color: #00F0FF; }}
        .vt-card-img-wrap {{ position: relative; aspect-ratio: 1 / 1; overflow: hidden; }}
        .vt-card-img-wrap img {{ width: 100%; height: 100%; object-fit: cover; display: block; }}
        .vt-badge {{
            position: absolute; top: 10px; left: 10px; background: rgba(14, 5, 24, 0.82);
            border: 1px solid #FF2E93; color: #FFD166; font-size: 9px; font-weight: 700;
            letter-spacing: 0.14em; padding: 4px 8px; border-radius: 4px;
        }}
        .vt-card-body {{ padding: 14px; display: flex; flex-direction: column; gap: 8px; flex: 1; justify-content: space-between; }}
        .vt-card-title {{ font-family: 'Oswald', sans-serif; font-size: 17px; letter-spacing: 0.06em; color: #FFFFFF; }}
        .vt-card-sub {{ font-size: 11px; color: #CBBCE2; line-height: 1.4; }}
        .vt-stats {{ margin: 4px 0; display: flex; flex-direction: column; gap: 5px; }}
        .vt-stat-row {{ display: flex; align-items: center; justify-content: space-between; gap: 8px; font-size: 10px; color: #00F0FF; text-transform: uppercase; font-weight: 600; }}
        .vt-bar-bg {{ flex: 1; height: 5px; background: rgba(255,255,255,0.12); border-radius: 99px; overflow: hidden; }}
        .vt-bar-fill {{ height: 100%; background: linear-gradient(90deg, #00F0FF 0%, #FF2E93 100%); }}
        .vt-card-footer {{ display: flex; align-items: center; justify-content: space-between; padding-top: 8px; border-top: 1px solid rgba(255,255,255,0.1); }}
        .vt-price {{ font-family: 'Oswald', sans-serif; font-size: 18px; color: #FFD166; }}
        .vt-mini-btn {{ font-size: 10px; font-weight: 700; color: #00F0FF; text-decoration: none; letter-spacing: 0.1em; }}
        .vt-tins-banner, .vt-journal {{
            position: relative; min-height: 260px; display: flex; align-items: center;
            padding: 36px 44px; overflow: hidden; border-top: 1px solid rgba(255, 140, 66, 0.35);
        }}
        .vt-tins-banner img, .vt-journal img {{ position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; }}
        .vt-tins-overlay {{
            position: absolute; inset: 0;
            background: linear-gradient(90deg, rgba(14, 5, 24, 0.9) 0%, rgba(14, 5, 24, 0.55) 48%, rgba(14, 5, 24, 0.15) 100%);
        }}
        .vt-footer {{
            background: #0A0412; padding: 20px 40px; display: flex; align-items: center; justify-content: space-between;
            font-size: 10px; letter-spacing: 0.2em; color: #B49FD4; text-transform: uppercase;
            border-top: 1px solid rgba(255, 46, 147, 0.35);
        }}
        @media (max-width: 1100px) {{
            .vt-grid {{ grid-template-columns: repeat(2, 1fr); }}
            .vt-phil, .vt-strip {{ grid-template-columns: 1fr; }}
        }}
    </style>

    <div class="vt-wrap">
        <div class="vt-hero">
            <img class="vt-hero-bg" src="{hero_uri}" alt="VICE TEA">
            <div class="vt-hero-overlay"></div>
            <div class="vt-nav">
                <div>
                    <div class="vt-logo">VICE TEA</div>
                    <div class="vt-logo-sub">CHINESE TEA SYNDICATE • LEONIDA</div>
                </div>
                <div class="vt-stars" title="Уровень качества: 5 звёзд">★★★★★</div>
            </div>
            <div class="vt-hero-body">
                <div class="vt-pill">🌴 ДОБРО ПОЖАЛОВАТЬ В ЧАЙНЫЙ ВАЙС-СИТИ</div>
                <h1 class="vt-hero-title">НАСТОЯЩИЙ КИТАЙСКИЙ ЧАЙ<br><span>НА МАКСИМАЛЬНОМ ВАЙБЕ</span></h1>
                <p class="vt-hero-desc">
                    Прямые поставки элитного листа из Китая, исинская глина и экспресс-доставка по всему городу — быстрее, чем вертолёт на закате.
                </p>
                <a href="#online-order" class="vt-cta">ВЫБРАТЬ СВОЙ СОРТ →</a>
            </div>
        </div>

        <div class="vt-strip">
            <div class="vt-strip-item">
                <div class="vt-strip-icon">🔥</div>
                <div>
                    <div class="vt-strip-title">100% ЛЕГАЛЬНЫЙ ДРАЙВ</div>
                    <div class="vt-strip-sub">Чистый цельнолистовой чай прямо с плантаций Китая</div>
                </div>
            </div>
            <div class="vt-strip-item">
                <div class="vt-strip-icon">🚁</div>
                <div>
                    <div class="vt-strip-title">ДОСТАВКА НА ЗАКАТЕ</div>
                    <div class="vt-strip-sub">Экспресс-курьер или 4 неоновых чайных бара</div>
                </div>
            </div>
            <div class="vt-strip-item">
                <div class="vt-strip-icon">🏆</div>
                <div>
                    <div class="vt-strip-title">СЕТЫ УРОВНЯ VIP</div>
                    <div class="vt-strip-sub">Коллекционные банки, исинские чайники и купажи</div>
                </div>
            </div>
        </div>

        <div class="vt-phil">
            <div class="vt-phil-img"><img src="{phil_uri}" alt="Философия VICE TEA"></div>
            <div class="vt-phil-text">
                <div class="vt-kicker">КОДЕКС ВАЙС-СИТИ</div>
                <h2 class="vt-sec-title">ЧАЙНАЯ ЦЕРЕМОНИЯ<br>НА КАПОТЕ СПОРТКАРА</h2>
                <p class="vt-phil-desc">
                    В большом городе выигрывает тот, кто умеет вовремя нажать на паузу. Выбирай свой бафф: утренний Лунцзин для фокуса или вечерний Те Гуаньинь для полного дзена.
                </p>
                <a href="#online-order" class="vt-cta" style="width:fit-content; margin-top:20px; padding:11px 24px; font-size:13px;">НАЧАТЬ МИССИЮ</a>
            </div>
        </div>

        <div class="vt-collection">
            <div class="vt-col-head">
                <div class="vt-kicker">АРСЕНАЛ ВКУСОВ</div>
                <h2 class="vt-sec-title" style="margin-bottom:0;">ВЫБЕРИ СВОЙ ЧАЙНЫЙ БАФФ</h2>
            </div>
            <div class="vt-grid">{cards_html}</div>
        </div>

        <div class="vt-tins-banner">
            <img src="{tins_uri}" alt="Лимитированные банки VICE TEA">
            <div class="vt-tins-overlay"></div>
            <div style="position:relative; z-index:2; max-width:480px;">
                <div class="vt-kicker" style="color:#FFD166;">LIMITED EDITION • VICE TINS</div>
                <h2 class="vt-sec-title" style="font-size:32px;">КОЛЛЕКЦИОННЫЕ БАНКИ<br>С ВИДАМИ ПОБЕРЕЖЬЯ</h2>
                <p class="vt-phil-desc">Герметичные банки с артами Оушен-Бич и Неонового Бульвара сохраняют аромат свежего листа.</p>
            </div>
        </div>

        <div class="vt-journal">
            <img src="{journal_uri}" alt="Клуб Чайного Босса" style="object-position:right center;">
            <div class="vt-tins-overlay"></div>
            <div style="position:relative; z-index:2; max-width:450px;">
                <div class="vt-kicker">ЗАКРЫТЫЙ КЛУБ • СЕКРЕТНЫЕ ЛОТЫ</div>
                <h2 class="vt-sec-title" style="font-size:32px;">ВСТУПАЙ В КЛУБ<br>ЧАЙНОГО БОССА</h2>
                <p class="vt-phil-desc">Авторские гиды по завариванию, ночные дегустации и ранний доступ к редким блинам пуэра.</p>
            </div>
        </div>

        <div class="vt-footer">
            <div>🌴 VICE TEA • CHINESE TEA SYNDICATE</div>
            <div>ОУШЕН-БИЧ • НЕОНОВЫЙ БУЛЬВАР • СТАРФИШ-ПЛАЗА • ПИРС ЗАКАТА</div>
            <div>★ 5-STAR TEA QUALITY</div>
        </div>
    </div>
    """

    clean_html = "\n".join(line.lstrip() for line in storefront_html.splitlines() if line.strip())
    st.markdown(clean_html, unsafe_allow_html=True)

    # Единственная интерактивная форма на витрине — быстрый заказ в CRM/Логистику
    st.markdown('<div id="online-order"></div>', unsafe_allow_html=True)
    st.subheader("🛒 Быстрый заказ с витрины")
    with st.form("storefront_order_form"):
        c1, c2, c3 = st.columns([2, 1, 2])
        with c1:
            selected_tea = st.selectbox("Выберите сорт или VIP-сет:", list(PRODUCTS.keys()))
        with c2:
            qty = st.number_input("Количество:", min_value=1, max_value=50, value=1)
        with c3:
            customer_info = st.text_input("Имя и район доставки:", placeholder="Томми, Оушен-Бич, 24")

        total_price = PRODUCTS[selected_tea]["price"] * qty
        st.write(f"**Итого к оплате:** {total_price:,} ₽".replace(",", " "))

        if st.form_submit_button("🔥 Оформить заказ", type="primary"):
            st.session_state.orders.append({
                "Дата": datetime.now().strftime("%Y-%m-%d %H:%M"),
                "Точка": "Онлайн-синдикат — Экспресс-доставка",
                "Продукт": selected_tea,
                "Количество": qty,
                "Комментарий": f"Витрина: {customer_info or 'Самовывоз'}",
                "Статус": "Новый",
            })
            st.success(f"✅ Заказ на «{selected_tea}» ({qty} шт.) создан! Выполните его в «Склад и логистика».")


def main():
    """Главная функция приложения (компактная структура: 7 разделов)."""
    st.set_page_config(**PAGE_CONFIG)
    inject_vice_theme()
    init_session_state()

    st.sidebar.title("🌴 VICE TEA — Штаб")

    menu_options = {
        "🏠 Витрина VICE TEA": page_home,
        "📊 Дашборд и аналитика": page_dashboard_and_analytics,
        "🏭 Фасовка и планирование": page_production_and_planning,
        "📦 Склад и логистика": page_warehouse_and_logistics,
        "🌴 Точки продаж": page_sales_points,
        "📋 Заказы": page_orders,
        "💰 Финансы (P&L)": page_financial_report,
    }

    selection = st.sidebar.radio("Навигация:", list(menu_options.keys()), label_visibility="collapsed")

    st.sidebar.divider()
    st.sidebar.caption("Управление данными")
    c1, c2 = st.sidebar.columns(2)
    if c1.button("🔄 Демо", use_container_width=True, help="Восстановить стартовые демо-данные"):
        load_demo_data()
        st.rerun()
    if c2.button("🗑️ Сброс", use_container_width=True, help="Очистить все данные сессии"):
        clear_all_data()
        st.rerun()

    menu_options[selection]()


if __name__ == "__main__":
    main()
