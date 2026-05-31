import streamlit as st
import tensorflow as tf
from PIL import Image
import numpy as np
import cv2

# ==============================================================================
# 1. CẤU HÌNH GIAO DIỆN FLORALID (PHIÊN BẢN GIÀN HOA RỦ BÓNG - HANGING GARDEN)
# ==============================================================================
st.set_page_config(page_title="FLORALID - Hanging Garden", page_icon="🌸", layout="wide")

st.markdown("""
    <style>
    /* Nhúng cặp font Serif từ Google Fonts */
    @import url('https://fonts.googleapis.com/css2?family=Lora:ital,wght@0,400;0,500;1,400&family=Playfair+Display:ital,wght@0,600;0,700;1,400&display=swap');

    /* 1. LỚP NỀN CHÍNH (Màu kem sữa dịu mắt) */
    .stApp {
        background-color: #FFFDF4;
        background-image: linear-gradient(rgba(255,255,255,0.4), rgba(255,255,255,0.4)), 
                          url("https://www.transparenttextures.com/patterns/cream-paper.png");
        background-attachment: fixed;
    }

    /* 2. HIỆU ỨNG GIÀN HOA RỦ XUỐNG */
    .stApp::before {
        content: "";
        position: absolute;
        top: 0;
        left: 0;
        width: 100%;
        height: 200px; 
        /* 👇 BẠN THAY LINK ẢNH HOA RỦ CỦA BẠN VÀO TRONG DẤU NGOẶC KÉP NÀY NHÉ 👇
           Nếu tải ảnh về máy, bạn có thể viết là: url("app/hoa_ru.png") hoặc url("hoa_ru.png")
        */
        background-image: url("hoaru.png");
        background-size: contain;
        background-repeat: repeat-x;
        background-position: top;
        z-index: 99;
        pointer-events: none;
        opacity: 0.9;
    }

    /* ĐỊNH DẠNG CHỮ CHUNG */
    html, body, p, span, .stMarkdown div {
        font-family: 'Lora', serif !important;
        color: #2D3436;
    }
    
    h1, h2, h3 {
        font-family: 'Playfair Display', serif !important;
        color: #1B5E20 !important;
        letter-spacing: 0.5px;
    }

    /* 3. SỬA TRIỆT ĐỂ LỖI DÍNH CHỮ "UPLOADPLOAD" */
    /* Bước A: Ẩn hoàn toàn phần chữ text thô bị dính của nút mặc định */
    [data-testid="stFileUploader"] button data {
        display: none !important;
    }
    [data-testid="stFileUploader"] button span {
        font-size: 0 !important;
    }
    /* Bước B: Tự tạo ra một chữ "Tải ảnh lên" mới tinh, chuẩn font Serif, không lo bị đè */
    [data-testid="stFileUploader"] button::after {
        content: "Chọn tệp ảnh 🌸";
        font-family: 'Lora', serif !important;
        font-size: 15px !important;
        color: #1B5E20 !important;
        font-weight: 500;
    }

    /* Sidebar/Cột trái */
    [data-testid="stColumn"]:nth-of-type(1) {
        background-color: rgba(255, 255, 255, 0.9);
        padding: 35px 25px;
        border-radius: 15px;
        border-left: 5px solid #81C784;
        box-shadow: 0px 10px 30px rgba(0,0,0,0.03);
        margin-top: 60px;
    }

    /* Khung kết quả bên phải */
    [data-testid="stColumn"]:nth-of-type(2) {
        margin-top: 60px;
    }

    /* Nút bấm Hồng Vintage */
    div.stButton > button {
        background-color: #FFA4A4 !important;
        color: white !important;
        border-radius: 5px !important;
        border: 1px solid #FF8A8A !important;
        font-family: 'Playfair Display', serif;
        font-weight: 600 !important;
        padding: 0.6rem 2rem !important;
        transition: all 0.3s ease;
        width: 100%;
    }
    div.stButton > button:hover {
        background-color: #FF8A8A !important;
        box-shadow: 0px 5px 15px rgba(255, 138, 138, 0.3);
    }

    /* Khung ảnh Polaroid */
    .stImage img {
        border-radius: 4px;
        border: 8px solid white;
        box-shadow: 0px 10px 25px rgba(0,0,0,0.08);
    }
    </style>
""", unsafe_allow_html=True)

# ==============================================================================
# 2. LOGIC MÔ HÌNH (GIỮ NGUYÊN PHẦN CHUẨN XÁC CỦA BẠN)
# ==============================================================================
@st.cache_resource 
def load_my_model():
    return tf.keras.models.load_model('my_flower_model.h5')

try:
    model = load_my_model()
except Exception as e:
    st.write("Đang kết nối bộ não AI...")

flower_labels = ['Hoa Cúc (Daisy)', 'Bồ Công Anh (Dandelion)', 'Hoa Hồng (Rose)', 'Hoa Hướng Dương (Sunflower)', 'Hoa Tulip']

# ==============================================================================
# 3. LAYOUT LAPTOP 4:6
# ==============================================================================
left_col, right_col = st.columns([4, 6], gap="large")

with left_col:
    st.markdown("<h1 style='font-size: 45px; margin-bottom: 0;'>FLORALID</h1>", unsafe_allow_html=True)
    st.markdown("<p style='font-style: italic; color: #4F4F4F;'>“Nơi công nghệ hòa quyện cùng sắc hoa”</p>", unsafe_allow_html=True)
    st.write("---")
    
    st.write("🔍 **Bước 1: Cung cấp ảnh hoa**")
    uploaded_file = st.file_uploader("", type=["jpg", "jpeg", "png"])
    
    if uploaded_file is not None:
        st.write("✨ **Bước 2: Ra lệnh cho AI**")
        predict_button = st.button("BẮT ĐẦU ĐỊNH DANH")

with right_col:
    st.write("## ") # Tạo khoảng trống phía trên
    if uploaded_file is None:
        st.markdown("""
            <div style='text-align: center; padding-top: 150px; border: 1px dashed #A5D6A7; border-radius: 20px; padding: 50px;'>
                <p style='font-size: 20px; color: #888;'>Hệ thống đang sẵn sàng...<br>Vui lòng chọn ảnh ở cột bên trái để bắt đầu hành trình khám phá.</p>
            </div>
        """, unsafe_allow_html=True)
    else:
        image = Image.open(uploaded_file)
        img_sub, res_sub = st.columns([1, 1], gap="medium")
        
        with img_sub:
            st.image(image, use_container_width=True)
            
        with res_sub:
            if 'predict_button' in locals() and predict_button:
                with st.spinner("🌸 Đang ngắm hoa..."):
                    # Tiền xử lý chuẩn xác của bạn
                    img_array = np.array(image)
                    img_bgr = cv2.cvtColor(img_array, cv2.COLOR_RGB2BGR)
                    img_resized = cv2.resize(img_bgr, (150, 150))
                    img_reshape = img_resized / 255.0 
                    img_expand = np.expand_dims(img_reshape, axis=0)

                    predictions = model.predict(img_expand)
                    score = predictions[0] 
                    predicted_class = np.argmax(score)
                    confidence = score[predicted_class] * 100
                    
                st.markdown(f"### 🎊 Kết quả: <br><span style='color: #E91E63;'>{flower_labels[predicted_class]}</span>", unsafe_allow_html=True)
                st.write(f"Độ tự tin: **{confidence:.2f}%**")
                st.progress(int(confidence))
                
                with st.expander("📊 Chi tiết kỹ thuật"):
                    for i, label in enumerate(flower_labels):
                        st.write(f"{label}: {score[i]*100:.1f}%")
            else:
                st.info("Nhấn nút bên trái để xem kết quả phân tích!")