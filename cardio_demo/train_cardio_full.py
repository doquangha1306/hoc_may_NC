# ======================================================
# DỰ BÁO BỆNH TIM MẠCH – HỌC MÁY NÂNG CAO (BẢN NÂNG CẤP – LOCAL)
# ======================================================

# 1. IMPORT THƯ VIỆN
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

from sklearn.model_selection import train_test_split, GridSearchCV
from sklearn.preprocessing import StandardScaler
from sklearn.compose import ColumnTransformer
from sklearn.metrics import (
    accuracy_score, f1_score, roc_auc_score, average_precision_score,
    RocCurveDisplay, confusion_matrix,
    ConfusionMatrixDisplay, classification_report,
    precision_recall_curve, brier_score_loss
)
from sklearn.calibration import calibration_curve
from sklearn.pipeline import Pipeline

from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.neural_network import MLPClassifier
from xgboost import XGBClassifier

from imblearn.over_sampling import SMOTE
from imblearn.pipeline import Pipeline as ImbPipeline

from warnings import filterwarnings
import shap
import joblib

filterwarnings("ignore")
RANDOM_STATE = 42

# ======================================================
# 2. ĐỌC DỮ LIỆU & KHÁM PHÁ BAN ĐẦU (EDA NGẮN GỌN)
# ======================================================

# Lưu ý: để file cardio_train_real.csv cùng thư mục với script này
df_raw = pd.read_csv("cardio_train_real.csv")
print("Kích thước dữ liệu gốc:", df_raw.shape)
print("\n5 dòng đầu:")
print(df_raw.head())

print("\nThông tin các cột:")
print(df_raw.info())

print("\nThống kê mô tả:")
print(df_raw.describe().T)

# Tạo tuổi theo năm + giới tính dạng text để trực quan
df = df_raw.copy()
df["age"] = df["age"].astype(float)
df["age_year"] = (df["age"] / 365.25).astype(int)
df["gender_label"] = df["gender"].map({1: "Nữ", 2: "Nam"})

# Phân bố nhãn target
plt.figure(figsize=(4, 4))
sns.countplot(x="cardio", data=df)
plt.title("Phân bố bệnh tim (0: Không | 1: Có)")
plt.tight_layout()
plt.show()

print("\nTỷ lệ mắc bệnh tim:")
print(df["cardio"].value_counts(normalize=True).rename("Tỷ lệ"))

# ======================================================
# 3. BASELINE MODEL – TRƯỚC LÀM SẠCH & FEATURE ENGINEERING
# ======================================================

X_base = df.drop(columns=["id", "cardio", "gender_label", "age"], errors="ignore")
y_base = df["cardio"]

Xb_train, Xb_test, yb_train, yb_test = train_test_split(
    X_base, y_base,
    test_size=0.2,
    random_state=RANDOM_STATE,
    stratify=y_base
)

baseline_models = {
    "Logistic": LogisticRegression(max_iter=1000),
    "RandomForest": RandomForestClassifier(
        n_estimators=100,
        random_state=RANDOM_STATE
    ),
    "XGBoost": XGBClassifier(
        use_label_encoder=False,
        eval_metric="logloss",
        random_state=RANDOM_STATE
    ),
    "MLP": MLPClassifier(
        hidden_layer_sizes=(64, 32),
        activation="relu",
        max_iter=200,
        random_state=RANDOM_STATE
    ),
}

baseline_results = {}
print("\n=== HUẤN LUYỆN BASELINE (CHƯA XỬ LÝ) ===\n")

for name, model in baseline_models.items():
    print(f"Training baseline: {name}")
    model.fit(Xb_train, yb_train)
    yb_pred = model.predict(Xb_test)
    yb_prob = model.predict_proba(Xb_test)[:, 1]

    baseline_results[name] = {
        "AUC": roc_auc_score(yb_test, yb_prob),
        "Accuracy": accuracy_score(yb_test, yb_pred),
        "F1": f1_score(yb_test, yb_pred),
        "AP": average_precision_score(yb_test, yb_prob),
    }

df_baseline = pd.DataFrame(baseline_results).T.round(4)
print("\nKẾT QUẢ BASELINE (TRƯỚC XỬ LÝ):")
print(df_baseline)

# ======================================================
# 4. LÀM SẠCH DỮ LIỆU & TẠO ĐẶC TRƯNG MỚI
# ======================================================

df_clean = df.copy()

# 4.1. Loại bỏ giá trị bất thường theo ngưỡng hợp lý (domain knowledge)
df_clean = df_clean[(df_clean["ap_hi"] > 50) & (df_clean["ap_hi"] < 220)]
df_clean = df_clean[(df_clean["ap_lo"] > 40) & (df_clean["ap_lo"] < 150)]
df_clean = df_clean[(df_clean["height"] >= 140) & (df_clean["height"] <= 200)]
df_clean = df_clean[(df_clean["weight"] >= 40) & (df_clean["weight"] <= 150)]

# 4.2. Feature engineering
df_clean["bmi"] = df_clean["weight"] / (df_clean["height"] / 100) ** 2

df_clean["bmi_cat"] = pd.cut(
    df_clean["bmi"],
    bins=[0, 18.5, 25, 30, 100],
    labels=[0, 1, 2, 3],
).astype(int)

df_clean["ap_mean"] = (df_clean["ap_hi"] + 2 * df_clean["ap_lo"]) / 3
df_clean["pulse_pressure"] = df_clean["ap_hi"] - df_clean["ap_lo"]
df_clean["pressure_ratio"] = df_clean["ap_hi"] / df_clean["ap_lo"]

df_clean["is_hypertension"] = (df_clean["ap_hi"] >= 140).astype(int)
df_clean["is_overweight"] = (df_clean["bmi"] >= 25).astype(int)

# Chuẩn hóa lại giới tính: 0 = Nữ, 1 = Nam
df_clean["gender"] = df_clean["gender"] - 1

print(f"\nSố dòng sau làm sạch: {df_clean.shape[0]} / {df.shape[0]}")

# So sánh ap_hi trước / sau làm sạch
fig, axes = plt.subplots(1, 2, figsize=(10, 4))
sns.boxplot(y=df["ap_hi"], ax=axes[0])
axes[0].set_title("ap_hi trước làm sạch")
sns.boxplot(y=df_clean["ap_hi"], ax=axes[1])
axes[1].set_title("ap_hi sau làm sạch")
plt.tight_layout()
plt.show()

# ======================================================
# 5. CHUẨN BỊ TẬP DỮ LIỆU CHO MÔ HÌNH NÂNG CAO
# ======================================================

target_col = "cardio"
feature_cols = [
    "age_year", "gender", "height", "weight",
    "ap_hi", "ap_lo",
    "cholesterol", "gluc", "smoke", "alco", "active",
    "bmi", "bmi_cat",
    "ap_mean", "pulse_pressure", "pressure_ratio",
    "is_hypertension", "is_overweight",
]

X = df_clean[feature_cols]
y = df_clean[target_col]

X_train, X_test, y_train, y_test = train_test_split(
    X, y,
    test_size=0.2,
    random_state=RANDOM_STATE,
    stratify=y
)

print("\nKích thước train/test:", X_train.shape, X_test.shape)

# Xác định cột numeric để chuẩn hóa
num_cols = [
    "age_year", "height", "weight",
    "ap_hi", "ap_lo",
    "bmi", "ap_mean", "pulse_pressure", "pressure_ratio",
]

cat_cols = list(set(feature_cols) - set(num_cols))
print("Cột số:", num_cols)
print("Cột còn lại (categorical/indicator):", cat_cols)

# ======================================================
# 6. TẠO PREPROCESSOR + PIPELINE (SCALER + SMOTE + MODEL)
# ======================================================

preprocess = ColumnTransformer(
    transformers=[
        ("num", StandardScaler(), num_cols),
    ],
    remainder="passthrough",
)

pipe_log = ImbPipeline(steps=[
    ("preprocess", preprocess),
    ("smote", SMOTE(random_state=RANDOM_STATE)),
    ("clf", LogisticRegression(max_iter=2000)),
])

pipe_rf = ImbPipeline(steps=[
    ("preprocess", preprocess),
    ("smote", SMOTE(random_state=RANDOM_STATE)),
    ("clf", RandomForestClassifier(random_state=RANDOM_STATE)),
])

pipe_xgb = ImbPipeline(steps=[
    ("preprocess", preprocess),
    ("smote", SMOTE(random_state=RANDOM_STATE)),
    ("clf", XGBClassifier(
        use_label_encoder=False,
        eval_metric="logloss",
        random_state=RANDOM_STATE,
    )),
])

pipe_mlp = ImbPipeline(steps=[
    ("preprocess", preprocess),
    ("smote", SMOTE(random_state=RANDOM_STATE)),
    ("clf", MLPClassifier(random_state=RANDOM_STATE)),
])

# ======================================================
# 7. GRIDSEARCHCV TỐI ƯU SIÊU THAM SỐ CHO 4 MÔ HÌNH
# ======================================================

param_log = {
    "clf__C": [0.1, 1, 5, 10],
}

param_rf = {
    "clf__n_estimators": [200, 400],
    "clf__max_depth": [10, 15, None],
    "clf__min_samples_split": [2, 5],
}

param_xgb = {
    "clf__n_estimators": [200, 400],
    "clf__max_depth": [4, 6],
    "clf__learning_rate": [0.05, 0.1],
    "clf__subsample": [0.8, 1.0],
    "clf__colsample_bytree": [0.8, 1.0],
}

param_mlp = {
    "clf__hidden_layer_sizes": [(64, 32), (32, 16)],
    "clf__activation": ["relu"],
    "clf__alpha": [1e-4, 1e-3],
    "clf__learning_rate_init": [0.001, 0.01],
    "clf__max_iter": [200],
}

grids = {
    "Logistic": (pipe_log, param_log),
    "RandomForest": (pipe_rf, param_rf),
    "XGBoost": (pipe_xgb, param_xgb),
    "MLP": (pipe_mlp, param_mlp),
}

best_models = {}
cv_scores = {}

print("\n=== BẮT ĐẦU GRIDSEARCHCV (AUC, 4 MÔ HÌNH) ===")

for name, (pipe, param_grid) in grids.items():
    print(f"\n--- {name} ---")
    grid = GridSearchCV(
        estimator=pipe,
        param_grid=param_grid,
        cv=3,
        scoring="roc_auc",
        n_jobs=-1,
    )
    grid.fit(X_train, y_train)

    best_models[name] = grid.best_estimator_
    cv_scores[name] = grid.best_score_

    print("Best params:", grid.best_params_)
    print("Best CV AUC:", round(grid.best_score_, 4))

# ======================================================
# 8. ĐÁNH GIÁ 4 MÔ HÌNH TRÊN TẬP TEST
# ======================================================

test_results = {}

for name, model in best_models.items():
    y_prob = model.predict_proba(X_test)[:, 1]
    y_pred = model.predict(X_test)

    test_results[name] = {
        "AUC": roc_auc_score(y_test, y_prob),
        "Accuracy": accuracy_score(y_test, y_pred),
        "F1": f1_score(y_test, y_pred),
        "AP (PR-AUC)": average_precision_score(y_test, y_prob),
    }

df_test_results = pd.DataFrame(test_results).T.round(4)
print("\nKẾT QUẢ 4 MÔ HÌNH SAU XỬ LÝ & TỐI ƯU (TẬP TEST):")
print(df_test_results)

# So sánh AUC trước / sau xử lý
compare_auc = pd.DataFrame({
    "Baseline AUC": df_baseline["AUC"],
    "After Processing AUC": df_test_results["AUC"],
})
print("\nSO SÁNH AUC TRƯỚC / SAU XỬ LÝ:")
print(compare_auc.round(4))

# ======================================================
# 9. ENSEMBLE 4 MÔ HÌNH (TRUNG BÌNH XÁC SUẤT)
# ======================================================

y_prob_log = best_models["Logistic"].predict_proba(X_test)[:, 1]
y_prob_rf = best_models["RandomForest"].predict_proba(X_test)[:, 1]
y_prob_xgb = best_models["XGBoost"].predict_proba(X_test)[:, 1]
y_prob_mlp = best_models["MLP"].predict_proba(X_test)[:, 1]

y_prob_ens = (y_prob_log + y_prob_rf + y_prob_xgb + y_prob_mlp) / 4
y_pred_ens = (y_prob_ens >= 0.5).astype(int)

auc_ens = roc_auc_score(y_test, y_prob_ens)
f1_ens = f1_score(y_test, y_pred_ens)
ap_ens = average_precision_score(y_test, y_prob_ens)

print(f"\nENSEMBLE 4 MÔ HÌNH – AUC: {auc_ens:.4f}, F1: {f1_ens:.4f}, AP: {ap_ens:.4f}")

# ======================================================
# 10. ROC CURVE & CONFUSION MATRIX
# ======================================================

plt.figure(figsize=(8, 6))
for name, model in best_models.items():
    RocCurveDisplay.from_estimator(
        model, X_test, y_test,
        name=name, ax=plt.gca()
    )

RocCurveDisplay.from_predictions(
    y_test, y_prob_ens, name="Ensemble", ax=plt.gca()
)

plt.plot([0, 1], [0, 1], "k--")
plt.title("ROC Curve – 4 mô hình sau xử lý + Ensemble")
plt.tight_layout()
plt.show()

best_model_name = df_test_results["AUC"].idxmax()
best_model = best_models[best_model_name]

print(f"\nMÔ HÌNH AUC CAO NHẤT: {best_model_name}")

y_pred_best = best_model.predict(X_test)
cm = confusion_matrix(y_test, y_pred_best)

disp = ConfusionMatrixDisplay(confusion_matrix=cm)
disp.plot(cmap="Blues")
plt.title(f"Confusion Matrix – {best_model_name} (threshold 0.5)")
plt.tight_layout()
plt.show()

print("\nBÁO CÁO PHÂN LOẠI CHI TIẾT (threshold 0.5):")
print(classification_report(y_test, y_pred_best))

# ======================================================
# 11. TỐI ƯU NGƯỠNG (THRESHOLD) CHO MÔ HÌNH TỐT NHẤT
# ======================================================

print("\n=== TỐI ƯU NGƯỠNG PHÂN LOẠI CHO MÔ HÌNH TỐT NHẤT ===")

y_prob_best = best_model.predict_proba(X_test)[:, 1]

precisions, recalls, thresholds = precision_recall_curve(y_test, y_prob_best)

f1_scores = 2 * (precisions[:-1] * recalls[:-1]) / (precisions[:-1] + recalls[:-1] + 1e-8)
best_idx = np.argmax(f1_scores)
best_threshold_f1 = thresholds[best_idx]

print(f"\nNgưỡng tối ưu theo F1: {best_threshold_f1:.3f}")
print(f"Precision: {precisions[best_idx]:.3f}, Recall: {recalls[best_idx]:.3f}, F1: {f1_scores[best_idx]:.3f}")

target_recall = 0.85
valid_indices = np.where(recalls[:-1] >= target_recall)[0]
if len(valid_indices) > 0:
    idx_recall = valid_indices[0]
    thr_recall = thresholds[idx_recall]
    print(f"\nNgưỡng ưu tiên Recall ≥ {target_recall}: {thr_recall:.3f}")
    print(f"Precision: {precisions[idx_recall]:.3f}, Recall: {recalls[idx_recall]:.3f}")
else:
    thr_recall = None
    print(f"\nKhông tìm được ngưỡng đạt Recall ≥ {target_recall}")

def eval_with_threshold(thr, name="Threshold"):
    y_pred_thr = (y_prob_best >= thr).astype(int)
    print(f"\n=== {name} = {thr:.3f} ===")
    print("Accuracy:", accuracy_score(y_test, y_pred_thr))
    print("F1      :", f1_score(y_test, y_pred_thr))
    print("AUC     :", roc_auc_score(y_test, y_prob_best))
    print("AP      :", average_precision_score(y_test, y_prob_best))
    print("Confusion matrix:\n", confusion_matrix(y_test, y_pred_thr))

eval_with_threshold(0.5, "Mặc định 0.5")
eval_with_threshold(best_threshold_f1, "Tối ưu F1")

if thr_recall is not None:
    eval_with_threshold(thr_recall, f"Ưu tiên Recall ≥ {target_recall}")

# ======================================================
# 12. ĐÁNH GIÁ THEO NHÓM (GIỚI TÍNH, NHÓM TUỔI)
# ======================================================

print("\n=== ĐÁNH GIÁ THEO NHÓM GIỚI TÍNH VÀ NHÓM TUỔI ===")

X_test_df = X_test.copy()
X_test_df["cardio"] = y_test.values
X_test_df["y_prob_best"] = y_prob_best
X_test_df["y_pred_0_5"] = (y_prob_best >= 0.5).astype(int)

bins_age = [20, 40, 50, 60, 80]
labels_age = ["20-39", "40-49", "50-59", "60-79"]
X_test_df["age_group"] = pd.cut(X_test_df["age_year"], bins=bins_age, labels=labels_age, right=False)

def eval_group(df_group, name):
    if df_group.shape[0] < 20:
        print(f"\n[{name}] Số mẫu quá ít ({df_group.shape[0]}), không đánh giá chi tiết.")
        return
    y_true = df_group["cardio"]
    y_prob = df_group["y_prob_best"]
    y_pred = df_group["y_pred_0_5"]
    print(f"\n=== ĐÁNH GIÁ NHÓM: {name} (n={df_group.shape[0]}) ===")
    print("AUC :", roc_auc_score(y_true, y_prob))
    print("F1  :", f1_score(y_true, y_pred))
    print("Acc :", accuracy_score(y_true, y_pred))
    print("Confusion matrix:\n", confusion_matrix(y_true, y_pred))

for g in [0, 1]:
    eval_group(X_test_df[X_test_df["gender"] == g], f"Giới tính = {g} (0=Nữ, 1=Nam)")

for ag in labels_age:
    eval_group(X_test_df[X_test_df["age_group"] == ag], f"Nhóm tuổi = {ag}")

# ======================================================
# 13. ĐÁNH GIÁ CALIBRATION CỦA MÔ HÌNH TỐT NHẤT
# ======================================================

print("\n=== ĐÁNH GIÁ CALIBRATION CỦA MÔ HÌNH TỐT NHẤT ===")

brier = brier_score_loss(y_test, y_prob_best)
print(f"Brier score (càng thấp càng tốt): {brier:.4f}")

prob_true, prob_pred = calibration_curve(y_test, y_prob_best, n_bins=10)

plt.figure(figsize=(6, 6))
plt.plot(prob_pred, prob_true, marker="o", label="Best model")
plt.plot([0, 1], [0, 1], "k--", label="Perfectly calibrated")
plt.xlabel("Xác suất dự báo (mean predicted)")
plt.ylabel("Tỷ lệ mắc bệnh thực tế (fraction of positives)")
plt.title(f"Calibration Curve – {best_model_name}")
plt.legend()
plt.grid(True)
plt.tight_layout()
plt.show()

# ======================================================
# 14. SO SÁNH LOGISTIC + SMOTE vs LOGISTIC + class_weight
# ======================================================

print("\n=== SO SÁNH LOGISTIC + SMOTE vs LOGISTIC + class_weight='balanced' ===")

log_smote = pipe_log
log_smote.fit(X_train, y_train)
y_prob_smote = log_smote.predict_proba(X_test)[:, 1]
y_pred_smote = (y_prob_smote >= 0.5).astype(int)

print("\n[Logistic + SMOTE]")
print("AUC:", roc_auc_score(y_test, y_prob_smote))
print("F1 :", f1_score(y_test, y_pred_smote))
print("AP :", average_precision_score(y_test, y_prob_smote))

pipe_log_cw = Pipeline(steps=[
    ("preprocess", preprocess),
    ("clf", LogisticRegression(max_iter=2000, class_weight="balanced")),
])

pipe_log_cw.fit(X_train, y_train)
y_prob_cw = pipe_log_cw.predict_proba(X_test)[:, 1]
y_pred_cw = (y_prob_cw >= 0.5).astype(int)

print("\n[Logistic + class_weight='balanced' (không SMOTE)]")
print("AUC:", roc_auc_score(y_test, y_prob_cw))
print("F1 :", f1_score(y_test, y_pred_cw))
print("AP :", average_precision_score(y_test, y_prob_cw))

# ======================================================
# 15. FEATURE IMPORTANCE – XGBOOST (KHÔNG DÙNG SHAP TRONG BẢN TRAIN LOCAL)
# ======================================================

print("\n=== PHÂN TÍCH FEATURE IMPORTANCE (XGBoost) ===")

# Lấy các bước trong pipeline XGBoost
xgb_pipe = best_models["XGBoost"]
xgb_clf = xgb_pipe.named_steps["clf"]
xgb_pre = xgb_pipe.named_steps["preprocess"]

# Biến đổi X_train qua preprocess
X_train_trans = xgb_pre.transform(X_train)
feature_names = feature_cols  # preprocess chỉ scale, không đổi thứ tự cột

# Feature importance từ XGBoost
importances = xgb_clf.feature_importances_
fi = pd.DataFrame({"feature": feature_names, "importance": importances})
fi = fi.sort_values("importance", ascending=False)

plt.figure(figsize=(8, 6))
sns.barplot(data=fi.head(10), x="importance", y="feature")
plt.title("Top 10 đặc trưng quan trọng – XGBoost")
plt.tight_layout()
plt.show()

print("\nTop 10 đặc trưng quan trọng:")
print(fi.head(10))


# ======================================================
# 16. LƯU PIPELINE TỐT NHẤT ĐỂ TRIỂN KHAI WEB DEMO
# ======================================================

model_path = "best_cardio_pipeline.pkl"
joblib.dump(best_model, model_path)

print(f"\nĐÃ LƯU PIPELINE TỐT NHẤT ({best_model_name}) TẠI:")
print(model_path)
print("Khi triển khai Flask/Streamlit: chỉ cần load pipeline này và gọi predict_proba/predict.")
