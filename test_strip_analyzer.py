import streamlit as st
import numpy as np
import cv2
from PIL import Image

# =========================
# Page config
# =========================
st.set_page_config(
    page_title="Urine Strip Analyzer",
    layout="wide"
)

# =========================
# Global CSS (font + button)
# =========================
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Prompt:wght@300;400;500;600&display=swap');

html, body, [class*="css"] {
    font-family: 'Prompt', sans-serif;
}

div.stButton > button {
    background-color: #0f4c81;
    color: white;
    border-radius: 8px;
    padding: 10px 20px;
    font-size: 16px;
}
</style>
""", unsafe_allow_html=True)

# =========================
# Header
# =========================
st.markdown("""
<h1 style="text-align:center; color:#0f4c81;">
🧪 ระบบวิเคราะห์แถบตรวจปัสสาวะ
</h1>
<p style="text-align:center;">
Diabetes & Kidney Risk Screening System
</p>
<hr>
""", unsafe_allow_html=True)

# =========================
# Reference colors (ตัวอย่าง)
# =========================
glucose_reference = {
    "Negative": (255, 255, 255),
    "+": (255, 255, 180),
    "++": (255, 255, 120),
    "+++": (255, 255, 60),
}

protein_reference = {
    "Negative": (255, 255, 255),
    "+": (180, 255, 180),
    "++": (120, 255, 120),
    "+++": (60, 255, 60),
}

# =========================
# Helper functions
# =========================
def color_distance(c1, c2):
    return np.linalg.norm(np.array(c1) - np.array(c2))

def match_color(avg_color, reference_dict):
    min_dist = 1e9
    best_level = None
    for level, ref in reference_dict.items():
        dist = color_distance(avg_color, ref)
        if dist < min_dist:
            min_dist = dist
            best_level = level
    return best_level

def estimate_risk(level):
    risk_map = {
        "Negative": 5,
        "+": 25,
        "++": 55,
        "+++": 80
    }
    return risk_map.get(level, 0)

def get_average_color(image):
    img = np.array(image)
    return tuple(np.mean(img.reshape(-1, 3), axis=0).astype(int))

# =========================
# Layout
# =========================
left, right = st.columns([1, 1.3])

# =========================
# LEFT: Input
# =========================
with left:
    st.subheader("📷 สแกนแถบตรวจ")

    uploaded_file = st.file_uploader(
        "อัปโหลดภาพแถบตรวจปัสสาวะ",
        type=["jpg", "png", "jpeg"]
    )

    test_type = st.selectbox(
        "เลือกชนิดการตรวจ",
        ["Glucose", "Protein"]
    )

    if uploaded_file:
        image = Image.open(uploaded_file)
        st.image(image, caption="ภาพแถบตรวจ", use_container_width=True)

# =========================
# RIGHT: Result
# =========================
with right:
    st.subheader("📊 ผลการประเมินความเสี่ยง")

    if uploaded_file:
        avg_color = get_average_color(image)

        if test_type == "Glucose":
            level = match_color(avg_color, glucose_reference)
        else:
            level = match_color(avg_color, protein_reference)

        risk = estimate_risk(level)

        st.metric("ระดับผลตรวจ", level)
        st.metric("ความเสี่ยง (%)", f"{risk}")

        st.progress(risk / 100)

        if risk <= 30:
            st.success("🟢 ความเสี่ยงต่ำ")
            st.write("คำแนะนำ: รักษาพฤติกรรมสุขภาพที่ดี")
        elif risk <= 60:
            st.warning("🟡 ความเสี่ยงปานกลาง")
            st.write("คำแนะนำ: ลดของหวาน ดื่มน้ำมากขึ้น")
        else:
            st.error("🔴 ความเสี่ยงสูง")
            st.write("คำแนะนำ: ควรพบแพทย์เพื่อตรวจเพิ่มเติม")

# =========================
# Disclaimer
# =========================
st.info("⚠️ ระบบนี้เป็นเพียงการคัดกรองเบื้องต้น ไม่ใช่การวินิจฉัยทางการแพทย์")
