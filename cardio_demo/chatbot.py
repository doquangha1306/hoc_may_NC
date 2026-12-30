"""Tra cứu theo cụm từ tiếng Việt. Không gửi câu hỏi ra ngoài ứng dụng."""

import re
import unicodedata

from chat_knowledge import ANSWERS, cited


def normalize(text):
    text = unicodedata.normalize("NFD", text.casefold().replace("đ", "d"))
    text = "".join(c for c in text if not unicodedata.combining(c))
    return " ".join(re.findall(r"[a-z0-9]+", text))


def matches(text, phrases):
    # So khớp cả cụm để "bia" không khớp với một phần của từ khác.
    padded = f" {text} "
    return any(f" {phrase} " in padded for phrase in phrases.split("|"))


ALERTS = (
    "dau nguc|tuc nguc|nang nguc|that nguc|dau that nguc|dau o nguc|dau tuc nguc|"
    "dau giua nguc|dau vung nguc|dau o vung nguc|nguc dau|nguc bi de|bop nghet nguc|kho tho|tho khong noi|khong tho duoc|"
    "ngat|bat tinh|mat y thuc|ngung tho|ngung tim|meo mieng|lech mieng|"
    "meo mat|noi diu|noi ngong|noi kho|yeu nua nguoi|liet nua nguoi|te nua nguoi|yeu mot ben|"
    "te mot ben|yeu tay trai|yeu tay phai|khong noi duoc|dot ngot mat thi luc|dau dau du doi|va mo hoi lanh|"
    "chest pain|shortness of breath|cap cuu"
)
MEDICATION = (
    "thuoc gi|thuoc nao|uong thuoc|dung thuoc|ke don|ke thuoc|lieu dung|tang lieu|giam lieu|"
    "ngung thuoc|doi thuoc|bo thuoc huyet ap|thuoc ha ap|thuoc huyet ap|thuoc tim|bao nhieu vien|"
    "aspirin|statin|amlodipine|amlodipin|losartan|perindopril"
)
MEASUREMENT = (
    "do the nao|do sao|do nhu the nao|do tai nha|do dung cach|cach do|do ra sao|"
    "do huyet ap nhu the nao|do huyet ap the nao|do huyet ap sao|do may lan"
)
FOLLOW_UP = MEASUREMENT + (
    "|co nguy hiem|co sao khong|bao nhieu|lam the nao|cach giam|lam sao|nen lam gi|"
    "anh huong gi|binh thuong|giam the nao|giam ra sao|kiem soat|cai thien"
)
# Ưu tiên yêu cầu cụ thể trước các chủ đề rộng như "tim mạch".
TOPICS = {
    "stroke": "dot quy|tai bien|nhoi mau nao|xuat huyet nao|stroke",
    "attack": "nhoi mau co tim|dau tim|heart attack",
    "training": "thuat toan|huan luyen|xgboost|random forest|logistic|mlp|auc|gridsearchcv",
    "model": "mo hinh|du bao|du doan|nhan cardio|cardio|cardiolab|xac suat|risk|dac trung|nguong 50",
    "measure": "cach do huyet ap|huong dan do huyet ap|do huyet ap dung cach|do huyet ap tai nha",
    "diet": "an gi|kieng gi|an uong|thuc don|che do an|dinh duong|thuc pham|an man|dash|giam muoi",
    "exercise": "van dong|tap the duc|the thao|di bo|chay bo|active|tap luyen|nen tap gi|tap gym",
    "smoke": "thuoc la|hut thuoc|smoke",
    "alcohol": "ruou|bia|alco",
    "failure": "suy tim|heart failure",
    "a1c": "hba1c|hb a1c|a1c",
    "rhythm": "roi loan nhip|loan nhip|tim dap khong deu|bo nhip|hoi hop|danh trong nguc",
    "pulse": "nhip tim|tim dap|mach dap|bpm|heart rate",
    "low": "huyet ap thap|ha huyet ap tu the|tut huyet ap|tut ap",
    "pressure": "huyet ap|tam thu|tam truong|ap hi|ap lo|mmhg|cao ap|blood pressure",
    "bmi": "bmi|chi so khoi co the|chi so khoi co|thua can|beo phi|gay hay beo",
    "fat": "cholesterol|cholesteron|cholestrol|mo mau|mau nhiem mo|lipid|ldl|hdl|triglyceride|triglycerid",
    "sugar": "duong huyet|tieu duong|dai thao duong|gluc|glucose|duong mau|luong duong trong mau",
    "prevention": "phong benh|phong ngua|phong tranh|ngan ngua|giam nguy co|bao ve tim|tot cho tim",
    "heart": "tim mach|benh tim|mach vanh|xo vua|dong mach|nguy co|di truyen|trai tim",
}
READING = re.compile(r"(?<![\d/])(\d{2,3})\s*/\s*(\d{2,3})(?![\d/])")
HEIGHT = re.compile(
    r"(?<![\d.])(?:(\d{1,3}(?:\.\d+)?)\s*cm|([012])\s*m\s*(\d{1,2})|([012](?:\.\d+)?)\s*m)\b"
)
WEIGHT = re.compile(r"(?<![\d.])(\d{1,3}(?:\.\d+)?)\s*(?:kg|ky|ki|can)\b")


def bmi_answer(h, w):
    cm, metres, fraction, decimal = h.groups()
    if cm:
        height = float(cm) / 100
    elif metres:
        height = float(f"{metres}.{fraction}")
    else:
        height = float(decimal)
    weight = float(w[1])
    if not (0.5 <= height <= 2.6 and 2 <= weight <= 500):
        return "Mình chưa đọc được số đo. Hãy kiểm tra đơn vị, ví dụ **170 cm và 65 kg**."
    result = f"{weight / height ** 2:.1f}".replace(".", ",")
    return cited(
        f"**BMI tính được là {result} kg/m²** với cân nặng {weight:g} kg và chiều cao {height:g} m.\n\n"
        "Cách tính là lấy cân nặng (kg) chia cho bình phương chiều cao (m). "
        "BMI là chỉ số sàng lọc, không thể tự xác định bạn có bệnh tim hay không.",
        "bmi")


def pressure_answer(upper, lower):
    value = f"**{upper}/{lower} mmHg**"
    if upper <= lower or lower <= 0:
        return "Hãy kiểm tra lại thứ tự số đo trên máy. Nhập tâm thu trước, tâm trương sau, ví dụ **120/80**."
    if upper >= 180 or lower >= 120:
        return cited(
            f"{value} có chỉ số rất cao. **Nếu có đau ngực, khó thở, nhìn mờ, yếu hoặc tê người, nói khó "
            "hay đau đầu dữ dội, hãy gọi cấp cứu ngay (115 tại Việt Nam).**\n\n"
            "Nếu không có triệu chứng cảnh báo, hãy nghỉ yên và đo lại sau ít nhất một phút. "
            "Nếu vẫn rất cao, liên hệ nhân viên y tế ngay. Không tự tăng liều thuốc.",
            "measure", "bp", "phone")
    intro = f"{value} nghĩa là tâm thu **{upper}** và tâm trương **{lower}**. "
    if upper >= 140 or lower >= 90:
        return cited(
            intro + "Ít nhất một chỉ số đã chạm hoặc vượt mốc 140 tâm thu hoặc 90 tâm trương của WHO. "
            "Một lần đo chưa đủ để chẩn đoán. Hãy đo lại đúng cách, ghi kết quả và trao đổi với bác sĩ.",
            "bp", "measure")
    if upper < 90 or lower < 60:
        return cited(intro + "Có chỉ số thấp. Nếu bạn hay chóng mặt hoặc choáng khi đứng lên, nên đi khám.", "low")
    return cited(
        intro + "Theo bảng tham khảo AHA cho người lớn, mức bình thường cần cả tâm thu dưới 120 và tâm trương dưới 80. "
        "Một số đo riêng lẻ không xác định được tình trạng sức khỏe. Hãy ghi lại các lần đo để trao đổi khi khám.",
        "measure")


def identify(text):
    if matches(text, "phong ngua|phong tranh|ngan ngua|giam nguy co|ngan chan") and matches(
        text, "dot quy|nhoi mau co tim|tim mach|benh tim|tai bien"
    ):
        return "prevention"
    for topic, phrases in TOPICS.items():
        if matches(text, phrases):
            return topic
    return None


def previous_topic(history):
    for question, _ in reversed(history[-3:]):
        text = normalize(question)
        if matches(text, ALERTS + "|" + MEDICATION):
            break
        if READING.search(question):
            return "pressure"
        topic = identify(text)
        if topic:
            return topic
    return None


def chatbot_reply(user_msg: str, history=()) -> str:
    raw = (user_msg or "").strip()
    text = normalize(raw)
    if matches(text, ALERTS):
        return ANSWERS["urgent"]

    readings = [(int(a), int(b)) for a, b in READING.findall(raw) if int(a) > 31 or int(b) > 31]
    for upper, lower in readings:
        if upper >= 180 or lower >= 120:
            return pressure_answer(upper, lower)
    if matches(text, MEDICATION):
        return ANSWERS["meds"]
    if readings:
        return pressure_answer(*readings[-1])

    topic = identify(text)
    units = raw.casefold().replace(",", ".").replace("ký", "kg").replace("cân", "can")
    height, weight = HEIGHT.search(units), WEIGHT.search(units)
    if topic in (None, "bmi") and height and weight:
        return bmi_answer(height, weight)
    if topic is None and matches(text, FOLLOW_UP):
        topic = previous_topic(history)

    if topic in ("pressure", "low"):
        if matches(text, MEASUREMENT):
            return ANSWERS["measure"]
        if topic == "low":
            return ANSWERS["low"]
        if matches(text, "giam|ha huyet ap|nen lam gi|cai thien|kiem soat"):
            return cited(
                "**Để kiểm soát huyết áp lâu dài**, thử bớt muối, vận động đều, tránh thuốc lá và hạn chế rượu bia. "
                "Ghi lại các số đo tại nhà và dùng thuốc đúng đơn. Nếu huyết áp vẫn cao, cần trao đổi với bác sĩ.",
                "bp", "measure")
        if matches(text, "binh thuong|ly tuong"):
            return cited(
                "Theo AHA, huyết áp bình thường ở người lớn có **tâm thu dưới 120 và tâm trương dưới 80 mmHg**. "
                "Mốc này khác với ngưỡng chẩn đoán tăng huyết áp. Không nên kết luận từ một lần đo.",
                "measure", "bp")
        if matches(text, "cao|tang|nguy hiem|bao nhieu|co sao khong|anh huong"):
            return ANSWERS["high"]
    if topic == "fat" and matches(text, "giam|ha mo mau|cai thien|nen lam gi|kiem soat"):
        return cited(
            "**Để giảm LDL**, hạn chế thịt nhiều mỡ và các nguồn chất béo bão hòa, ưu tiên cá, đậu, "
            "rau và ngũ cốc nguyên hạt. Bỏ thuốc lá nếu đang hút. Hỏi bác sĩ xem bạn có cần dùng thuốc "
            "dựa trên xét nghiệm và nguy cơ tổng thể hay không.",
            "fat", "diet")
    if topic == "heart" and matches(text, "trieu chung|dau hieu|nhan biet|bieu hien"):
        return ANSWERS["urgent"]
    if topic:
        return ANSWERS[topic]
    if text in {"xin chao", "chao", "chao ban", "hello", "hi", "ban la ai", "ban lam duoc gi"}:
        return "Chào bạn! Mình có thể giải thích chỉ số tim mạch, tính BMI, hướng dẫn đo huyết áp hoặc giải thích kết quả mô hình CardioLab."
    if text in {"cam on", "cam on ban", "thanks", "thank you"}:
        return "Rất vui được giúp bạn! Bạn muốn tìm hiểu thêm chỉ số nào?"
    return (
        "Mình chưa hiểu rõ câu hỏi. Bạn có thể nêu tên chỉ số hoặc chủ đề cụ thể hơn không?\n\n"
        "Ví dụ **LDL và HDL khác nhau thế nào?**, **Huyết áp 130/85 nghĩa là gì?** hoặc **Dấu hiệu đột quỵ là gì?**"
    )
