# utils.py
import joblib
import numpy as np
import pandas as pd

MODEL_PATH = "best_cardio_pipeline.pkl"

# Thứ tự feature phải ĐÚNG như khi train
FEATURE_COLS = [
    "age_year", "gender", "height", "weight",
    "ap_hi", "ap_lo",
    "cholesterol", "gluc", "smoke", "alco", "active",
    "bmi", "bmi_cat",
    "ap_mean", "pulse_pressure", "pressure_ratio",
    "is_hypertension", "is_overweight",
]


def load_model():
    """Load pipeline tốt nhất từ file .pkl"""
    model = joblib.load(MODEL_PATH)
    return model


# Load model 1 lần
model = load_model()


def compute_features_from_input(
    age_year: int,
    gender: str,
    height_cm: float,
    weight_kg: float,
    ap_hi: int,
    ap_lo: int,
    cholesterol_cat: int,
    gluc_cat: int,
    smoke: int,
    alco: int,
    active: int,
):
    """Chuyển input form → toàn bộ feature đúng như file train."""

    # Chuẩn hóa giới tính giống file train
    gender_num = 1 if gender == "Nam" else 0

    # BMI
    bmi = weight_kg / (height_cm / 100) ** 2

    if bmi < 18.5:
        bmi_cat = 0
    elif bmi < 25:
        bmi_cat = 1
    elif bmi < 30:
        bmi_cat = 2
    else:
        bmi_cat = 3

    ap_mean = (ap_hi + 2 * ap_lo) / 3
    pulse_pressure = ap_hi - ap_lo
    pressure_ratio = ap_hi / ap_lo if ap_lo != 0 else 0

    is_hypertension = 1 if ap_hi >= 140 else 0
    is_overweight = 1 if bmi >= 25 else 0

    feature_dict = {
        "age_year": age_year,
        "gender": gender_num,
        "height": height_cm,
        "weight": weight_kg,
        "ap_hi": ap_hi,
        "ap_lo": ap_lo,
        "cholesterol": cholesterol_cat,
        "gluc": gluc_cat,
        "smoke": smoke,
        "alco": alco,
        "active": active,
        "bmi": bmi,
        "bmi_cat": bmi_cat,
        "ap_mean": ap_mean,
        "pulse_pressure": pulse_pressure,
        "pressure_ratio": pressure_ratio,
        "is_hypertension": is_hypertension,
        "is_overweight": is_overweight,
    }

    return feature_dict


def predict_risk(feature_dict: dict):
    """
    Nhận dict feature → trả về (label, prob, feature_df)
    ***
    CHÚ Ý QUAN TRỌNG:
    Pipeline sử dụng ColumnTransformer → bắt buộc phải truyền DataFrame có tên cột.
    """

    # Tạo DataFrame đúng thứ tự cột
    x_df = pd.DataFrame([feature_dict])
    x_df = x_df[FEATURE_COLS]  # đảm bảo đúng thứ tự cột khi train

    # Dự báo
    prob = model.predict_proba(x_df)[0, 1]
    label = int(prob >= 0.5)

    # Trả về để hiển thị trên giao diện
    return label, prob, x_df
