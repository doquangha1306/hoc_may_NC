from base64 import b64encode
from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st


ROOT = Path(__file__).resolve().parent
ICONS = {
    "patients": '<circle cx="9" cy="7" r="4"/><path d="M2 21v-2a6 6 0 0 1 6-6h2a6 6 0 0 1 6 6v2M16 4a4 4 0 0 1 0 7m2 3q4 1 4 6"/>',
    "heart": '<path d="M20 13c-2 3-8 8-8 8s-6-5-8-8C-2 5 7-1 12 6c5-7 14-1 8 7Z"/><path d="M2 12h6l2-3 3 6 2-3h7"/>',
    "calendar": '<rect x="3" y="5" width="18" height="16" rx="3"/><path d="M7 3v4m10-4v4M3 10h18M8 14h2m4 0h2M8 17h2"/>',
    "scale": '<rect x="3" y="3" width="18" height="18" rx="4"/><path d="M7 8q5-4 10 0l-2 5H9Zm5 5 2-4"/>',
}


def icon(name, color="#ffffff"):
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="26" height="26" viewBox="0 0 24 24"
        fill="none" stroke="{color}" stroke-width="1.8" stroke-linecap="round"
        stroke-linejoin="round">{ICONS[name]}</svg>"""
    encoded = b64encode(svg.encode()).decode("ascii")
    return f'<img class="symbol" src="data:image/svg+xml;base64,{encoded}" alt="">'


def render_header():
    st.html(ROOT / "style.css")
    image = b64encode((ROOT / "pulse.svg").read_bytes()).decode("ascii")
    st.html(f"""
        <div class="hero">
            <div class="art" aria-hidden="true" style="background-image:url(data:image/svg+xml;base64,{image})"></div>
            <div class="wordmark">{icon("heart")} CardioLab <span>Học máy nâng cao</span></div>
            <h1>Dự báo bệnh tim mạch</h1>
        </div>
    """)


@st.cache_data
def load_data():
    df = pd.read_csv(ROOT / "cardio_train_real.csv")
    df["age_year"] = (df["age"] / 365.25).astype(int)
    df["bmi"] = df["weight"] / (df["height"] / 100) ** 2
    return df


def count(value):
    return f"{value:,}".replace(",", ".")


def decimal(value, digits=1):
    return f"{value:.{digits}f}".replace(".", ",")


def render_stats(df):
    stats = [
        ("patients", "#2959d9", "#eaf1ff", "Tổng số hồ sơ", count(len(df)), ""),
        ("heart", "#e8335b", "#ffeaf0", "Tỷ lệ mắc bệnh", decimal(df.cardio.mean() * 100, 2), "%"),
        ("calendar", "#7246da", "#f0ebff", "Tuổi trung bình", decimal(df.age_year.mean()), "tuổi"),
        ("scale", "#028775", "#dff8f1", "BMI trung bình", decimal(df.bmi.mean()), "kg/m²"),
    ]
    cards = "".join(f"""
        <div class="stat">
            <div class="stat-icon" style="background:{bg}">{icon(name, color)}</div>
            <div><div class="stat-label">{label}</div>
                <strong>{value}<small> {unit}</small></strong>
            </div>
        </div>""" for name, color, bg, label, value, unit in stats)
    st.html(f'<div class="stats">{cards}</div>')


def render_distribution(df):
    st.subheader("Tình trạng bệnh tim mạch", anchor=False)
    total = len(df)
    positive = int(df.cardio.sum())
    legend = ""
    for label, n, color in [
        ("Có bệnh", positive, "#f34e70"),
        ("Không có bệnh", total - positive, "#3968ed"),
    ]:
        legend += f"""
            <section>
                <div class="legend-row"><i style="background:{color}"></i>{label}</div>
                <strong>{count(n)}</strong> {decimal(100 * n / total, 2)}%
            </section>"""
    st.html(f"""
        <div class="breakdown">
            <div class="ring" style="--share:{100 * positive / total}%">
                <div><strong>{count(total)}</strong>hồ sơ</div>
            </div>
            <div class="legend">{legend}</div>
        </div>
    """)


def render_ages(df):
    st.subheader("Số hồ sơ theo nhóm tuổi", anchor=False)
    labels = ["< 40", "40–44", "45–49", "50–54", "55–59", "≥ 60"]
    groups = pd.cut(df.age_year, [-1, 40, 45, 50, 55, 60, float("inf")], labels=labels, right=False)
    ages = groups.value_counts(sort=False).rename_axis("group").reset_index(name="n")
    ages["label"] = ages.n.map(count)
    base = alt.Chart(ages).encode(
        x=alt.X("group:N", sort=labels, title=None, axis=alt.Axis(labelAngle=0, labelPadding=10)),
        y=alt.Y("n:Q", title=None, axis=alt.Axis(format="~s", tickCount=4, gridDash=[4, 4])),
        tooltip=[alt.Tooltip("group:N", title="Tuổi"), alt.Tooltip("label:N", title="Số hồ sơ")],
    )
    bars = base.mark_bar(cornerRadiusTopLeft=6, cornerRadiusTopRight=6, width={"band": 0.56}).encode(
        color=alt.condition(alt.datum.n == int(ages.n.max()), alt.value("#2959d9"), alt.value("#85a9fa"))
    )
    text = base.mark_text(dy=-10, fontWeight=600, color="#274164", fontSize=12).encode(text="label:N")
    chart = (bars + text).properties(height=220).configure_view(stroke=None).configure_axis(
        domain=False, ticks=False, labelColor="#566b89", labelFontSize=12, gridColor="#e2e9f4"
    )
    st.altair_chart(chart, theme=None, width="stretch")


def render_dashboard():
    df = load_data()
    with st.container(horizontal=True, vertical_alignment="center", horizontal_alignment="distribute"):
        st.header("Tổng quan dữ liệu", anchor=False, width="content")
        group = st.segmented_control(
            "Giới tính", ["Tất cả", "Nữ", "Nam"], default="Tất cả",
            label_visibility="collapsed", required=True,
        )
    if group != "Tất cả":
        df = df.loc[df.gender == (1 if group == "Nữ" else 2)]
    render_stats(df)
    left, right = st.columns([0.45, 0.55])
    with left.container(key="donut"):
        render_distribution(df)
    with right.container(key="ages"):
        render_ages(df)
    with st.expander("Xem 10 hồ sơ mẫu", icon=":material/table_view:"):
        sample = df.head(10).copy()
        sample["gender"] = sample.gender.map({1: "Nữ", 2: "Nam"})
        sample["bmi"] = sample.bmi.round(1)
        for name in ["smoke", "alco", "active", "cardio"]:
            sample[name] = sample[name].map({0: "Không", 1: "Có"})
        columns = {
            "id": "Mã", "age_year": "Tuổi", "gender": "Giới tính", "cardio": "Bệnh tim mạch",
            "height": "Cao (cm)", "weight": "Nặng (kg)", "bmi": "BMI", "ap_hi": "Tâm thu",
            "ap_lo": "Tâm trương", "cholesterol": "Cholesterol", "gluc": "Đường huyết",
            "smoke": "Hút thuốc", "alco": "Rượu bia", "active": "Vận động", "age": "Tuổi (ngày)",
        }
        st.dataframe(sample[list(columns)].rename(columns=columns), hide_index=True, width="stretch")
