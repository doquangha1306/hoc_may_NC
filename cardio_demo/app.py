from base64 import b64encode
from html import escape
from pathlib import Path

import streamlit as st

from chatbot import chatbot_reply
from overview import render_dashboard, render_header


st.set_page_config(
    page_title="CardioLab · Dự báo bệnh tim mạch",
    page_icon=":material/cardiology:",
    layout="wide",
)


def group_title(number, title):
    st.html(f'<div class="group-label"><b>{number:02}</b> {title}</div>')


@st.fragment
def render_prediction():
    st.header("Dự báo nguy cơ", anchor=False)
    st.caption("Kiểm tra các giá trị mẫu và thay bằng thông tin bạn muốn phân tích.")
    with st.form("predict_form"):
        profile, measurements, habits = st.columns(3, gap="medium")
        with profile:
            group_title(1, "Thông tin cá nhân")
            age_year = st.number_input("Tuổi (năm)", 18, 90, 45)
            gender = st.selectbox("Giới tính", ["Nữ", "Nam"])
            height_cm = st.number_input("Chiều cao (cm)", 130.0, 210.0, 165.0, 0.5, format="%.1f")
            weight_kg = st.number_input("Cân nặng (kg)", 35.0, 200.0, 65.0, 0.5, format="%.1f")
        with measurements:
            group_title(2, "Chỉ số sức khỏe")
            ap_hi = st.number_input("Huyết áp tâm thu (mmHg)", 80, 250, 130)
            ap_lo = st.number_input("Huyết áp tâm trương (mmHg)", 50, 150, 85)
            levels = {1: "Bình thường", 2: "Cao", 3: "Rất cao"}
            cholesterol = st.selectbox("Cholesterol", list(levels), format_func=levels.get)
            gluc = st.selectbox("Đường huyết", list(levels), format_func=levels.get)
        with habits:
            group_title(3, "Thói quen sinh hoạt")
            choices = {0: "Không", 1: "Có"}
            smoke = st.selectbox("Hút thuốc", list(choices), format_func=choices.get)
            alco = st.selectbox("Uống rượu bia thường xuyên", list(choices), format_func=choices.get)
            active = st.selectbox("Vận động thường xuyên", list(choices), format_func=choices.get)
            st.space("small")
            submitted = st.form_submit_button(
                "Dự báo nguy cơ", icon=":material/monitor_heart:", type="primary", width="stretch"
            )

    if submitted:
        with st.spinner("Đang tính kết quả…"):
            from utils import compute_features_from_input, predict_risk

            features = compute_features_from_input(
                age_year, gender, height_cm, weight_kg, ap_hi, ap_lo,
                cholesterol, gluc, smoke, alco, active,
            )
            st.session_state.prediction = predict_risk(features)

    if "prediction" in st.session_state:
        label, prob, data = st.session_state.prediction
        with st.container(key="result"):
            st.subheader("Kết quả lần dự báo gần nhất", anchor=False)
            score, bmi, pressure = st.columns(3)
            score.metric("Xác suất mô hình dự báo", f"{prob:.2%}".replace(".", ","))
            bmi.metric("BMI (kg/m²)", f"{data.bmi.iloc[0]:.1f}".replace(".", ","))
            pressure.metric("Huyết áp (mmHg)", f"{data.ap_hi.iloc[0]}/{data.ap_lo.iloc[0]}")
            st.progress(float(prob))
            group = "có bệnh" if label else "không có bệnh"
            st.write(f"Với ngưỡng 50%, mô hình chọn nhãn **“{group}”** cho hồ sơ này.")
            st.caption("Kết quả chỉ dùng cho mục đích học tập và không thay thế chẩn đoán của bác sĩ.")
            with st.expander("Xem 18 đặc trưng đầu vào của mô hình"):
                st.dataframe(data.T.rename(columns={0: "Giá trị"}), width="stretch")


def add_message(question=None):
    text = (question or st.session_state.get("chat_prompt") or "").strip()
    if text:
        history = st.session_state.chat_history
        history.append((text, chatbot_reply(text, history)))


def render_messages(history):
    if not history:
        artwork = Path(__file__).with_name("assistant.svg").read_bytes()
        image = b64encode(artwork).decode("ascii")
        st.html(f"""
            <div class="chat-welcome">
                <img width="168" height="101" src="data:image/svg+xml;base64,{image}" alt="">
                <h2>Xin chào, mình là trợ lý CardioLab!</h2>
                <p>Mình có thể giải thích chỉ số tim mạch và tính BMI. Thử nhập “cao 170 cm, nặng 65 kg”.</p>
            </div>
        """)
        return

    with st.container(horizontal=True, horizontal_alignment="distribute", vertical_alignment="center"):
        st.subheader("Trợ lý sức khỏe", anchor=False, width="content")
        st.button("Xóa hội thoại", icon=":material/delete_outline:", type="tertiary", on_click=history.clear)
    with st.container(key="messages", height=300, border=False, autoscroll=True):
        for question, answer in history:
            st.html(f'<div class="user-bubble">{escape(question)}</div>')
            with st.chat_message("assistant", avatar=":material/cardiology:"):
                st.markdown(answer)


@st.fragment
def render_chat():
    history = st.session_state.setdefault("chat_history", [])
    suggestions = [
        ("monitor_weight", "BMI được tính như thế nào?"),
        ("ecg_heart", "Cách đọc chỉ số huyết áp?"),
        ("water_drop", "Cholesterol là gì?"),
        ("glucose", "Các mức đường huyết có ý nghĩa gì?"),
        ("query_stats", "Mô hình dự báo nguy cơ thế nào?"),
    ]
    with st.container(key="chat"):
        conversation, topics = st.columns([1.9, 1], gap=None, vertical_alignment="center")
        with conversation.container(key="conversation"):
            render_messages(history)
            st.chat_input("Hỏi về sức khỏe tim mạch…", key="chat_prompt", on_submit=add_message, max_chars=1000)
            st.caption("Tra cứu kiến thức theo chủ đề. Trợ lý không chẩn đoán hay kê đơn.")
        with topics.container(key="topics"):
            st.html('<h3 class="topic-title">Câu hỏi gợi ý</h3>')
            for symbol, question in suggestions:
                st.button(
                    question, icon=f":material/{symbol}:", key=f"ask_{symbol}",
                    on_click=add_message, args=(question,), width="stretch",
                )


render_header()
dashboard, predict, chat = st.tabs([
    ":material/dashboard: Tổng quan",
    ":material/monitor_heart: Dự báo",
    ":material/forum: Trợ lý sức khỏe",
])
with dashboard:
    render_dashboard()
with predict:
    render_prediction()
with chat:
    render_chat()

st.caption("CardioLab  ·  Đồ án học máy nâng cao  ·  Chỉ dùng cho mục đích học tập.")
