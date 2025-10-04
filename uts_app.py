import streamlit as st
from PIL import Image
import io

# ================== CONFIG ==================
st.set_page_config(page_title="UTS Hybrid", page_icon="🌸", layout="centered")

# 🌸 CSS Custom Baby Pink Theme
st.markdown("""
    <style>
    [data-testid="stAppViewContainer"] {
        background: linear-gradient(135deg, #ffe6f9 0%, #ffd6ec 100%) !important;
    }
    [data-testid="stHeader"] {
        background: transparent;
    }
    [data-testid="stToolbar"] {display: none;}

    h1, h2, h3, h4 {
        color: #d63384;
        font-family: 'Trebuchet MS', sans-serif;
    }

    .stTextInput>div>div>input, .stTextArea textarea {
        background-color: #fff0f6;
        border: 1px solid #f5c2e7;
        border-radius: 8px;
    }

    .stButton>button {
        background-color: #f7c6d9;
        color: #4a4a4a;
        border: none;
        padding: 0.6em 1.2em;
        border-radius: 10px;
        font-weight: 600;
        box-shadow: 1px 1px 5px rgba(0,0,0,0.1);
    }
    .stButton>button:hover {
        background-color: #f4a9c1;
        color: white;
    }

    [data-testid="stCodeBlock"] {
        background-color: #fff0f6 !important;
        border: 1px solid #f5c2e7 !important;
        border-radius: 8px !important;
    }
    </style>
""", unsafe_allow_html=True)

# ================== APP TITLE ==================
st.title("🌸 Hybrid: Vigenere + Steganografi LSB 🌸")
st.write("Aplikasi ini menggabungkan **Enkripsi Klasik (Vigenere)** dan **Steganografi LSB** dalam satu solusi.")

# ================== VIGENERE ==================
def vigenere_encrypt(text, key):
    result, key = "", key.lower()
    k = 0
    for c in text:
        if c.isalpha():
            shift = ord(key[k % len(key)]) - 97
            base = 65 if c.isupper() else 97
            result += chr((ord(c)-base+shift) % 26 + base)
            k += 1
        else: result += c
    return result

def vigenere_decrypt(text, key):
    result, key = "", key.lower()
    k = 0
    for c in text:
        if c.isalpha():
            shift = ord(key[k % len(key)]) - 97
            base = 65 if c.isupper() else 97
            result += chr((ord(c)-base-shift) % 26 + base)
            k += 1
        else: result += c
    return result

# ================== STEGO ==================
DELIM = '1111111111111110'

def encode_image(input_image, secret_message):
    img = Image.open(input_image)
    if img.mode != 'RGB': img = img.convert('RGB')
    binary_msg = ''.join([format(ord(i), "08b") for i in secret_message]) + DELIM
    data_index, new_pixels = 0, []
    pixels = list(img.getdata())
    for pixel in pixels:
        if data_index < len(binary_msg):
            px = list(pixel)
            for n in range(3):
                if data_index < len(binary_msg):
                    px[n] = (px[n] & ~1) | int(binary_msg[data_index])
                    data_index += 1
            new_pixels.append(tuple(px))
        else: new_pixels.append(pixel)
    img.putdata(new_pixels)
    output = io.BytesIO()
    img.save(output, format="PNG")
    return output.getvalue()

def decode_image(uploaded_file):
    img = Image.open(uploaded_file)
    bits, pixels = "", list(img.getdata())
    for pixel in pixels:
        for n in range(3): bits += str(pixel[n] & 1)
    chars = [bits[i:i+8] for i in range(0, len(bits), 8)]
    message = ""
    for i in range(len(chars)-1):
        if chars[i]+chars[i+1] == DELIM: break
        try: message += chr(int(chars[i],2))
        except: pass
    return message

# ================== UI ==================
mode = st.radio("Pilih mode:", ["🌸 Enkripsi + Sisipkan", "🌷 Ekstrak + Dekripsi"], horizontal=True)

if mode == "🌸 Enkripsi + Sisipkan":
    text = st.text_area("📝 Masukkan teks asli:")
    key = st.text_input("🔑 Kunci Vigenere:")
    uploaded = st.file_uploader("📂 Pilih gambar (png/jpg/jpeg):", type=["png","jpg","jpeg"])
    if st.button("✨ Proses Hybrid"):
        if text and key and uploaded:
            cipher = vigenere_encrypt(text, key)
            stego_bytes = encode_image(uploaded, cipher)
            st.success("✅ Pesan berhasil dienkripsi & disisipkan ke gambar!")
            st.download_button("⬇️ Download Gambar Stego", data=stego_bytes, file_name="stego.png", mime="image/png")
        else:
            st.error("⚠️ Isi teks, kunci, dan gambar terlebih dahulu.")

else:
    key = st.text_input("🔑 Kunci Vigenere (untuk dekripsi):")
    stego_file = st.file_uploader("📂 Upload gambar stego (PNG):", type=["png"])
    if st.button("🔎 Ekstrak & Dekripsi"):
        if stego_file and key:
            cipher = decode_image(stego_file)
            plain = vigenere_decrypt(cipher, key)
            st.success("🎉 Pesan asli berhasil dipulihkan:")
            st.code(plain, language="text")
        else:
            st.error("⚠️ Upload gambar & isi kunci.")
