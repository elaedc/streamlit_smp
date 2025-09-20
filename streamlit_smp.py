# streamlit_smp_with_practice.py
import streamlit as st
from google import genai
from google.genai import types

# --- 1. Page Configuration and Title ---
st.set_page_config(page_title="📘 Chatbot Matematika SMP", page_icon="📘", layout="centered")
st.title("📘 Chatbot Matematika SMP")
st.caption("Tanya soal matematika SMP atau minta soal latihan otomatis!")

# --- 2. Sidebar for Settings ---
with st.sidebar:
    st.subheader("Pengaturan")
    google_api_key = st.text_input("Google AI / Gemini API Key", type="password")
    reset_button = st.button("Reset Percakapan", help="Hapus semua pesan dan mulai ulang")

    st.markdown("---")
    st.subheader("🎯 Generate Soal Latihan")
    latihan_topik = st.selectbox(
        "Pilih topik:",
        ["Aritmetika", "Aljabar", "Pecahan", "Geometri", "Campuran"]
    )
    generate_latihan = st.button("Buat Soal Latihan")

if not google_api_key:
    st.info("Masukkan Google AI / Gemini API key di sidebar untuk mulai menggunakan chatbot.", icon="🗝️")
    st.stop()

# Inisialisasi client (hanya buat ulang jika API key berubah)
if ("genai_client" not in st.session_state) or (getattr(st.session_state, "_last_key", None) != google_api_key):
    try:
        st.session_state.genai_client = genai.Client(api_key=google_api_key)
        st.session_state._last_key = google_api_key
        st.session_state.pop("chat", None)
        st.session_state.pop("messages", None)
    except Exception as e:
        st.error(f"Invalid API Key: {e}")
        st.stop()

# --- 3. Chat Session (pakai config untuk system instruction) ---
if "chat" not in st.session_state:
    system_instr = (
        "Kamu adalah tutor matematika untuk siswa SMP (kelas 7-9). "
        "Jawablah dengan bahasa Indonesia yang sederhana, jelaskan langkah-langkah perhitungan secara urut, "
        "tunjukkan perhitungan lengkap, dan berikan jawaban akhir yang jelas. "
        "Jika perlu, tampilkan contoh serupa singkat dan cek kembali hasilnya."
    )
    st.session_state.chat = st.session_state.genai_client.chats.create(
        model="gemini-2.5-flash",
        config=types.GenerateContentConfig(
            system_instruction=system_instr,
            temperature=0.3,
            max_output_tokens=800,
            top_p=0.9,
        ),
    )

# --- 4. Message history management ---
if "messages" not in st.session_state:
    st.session_state.messages = []

if reset_button:
    st.session_state.pop("chat", None)
    st.session_state.pop("messages", None)
    st.rerun()

# tampilkan pesan sebelumnya
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# --- 5. Generate Soal Latihan ---
if generate_latihan:
    latihan_prompt = f"Buatkan 1 soal latihan matematika tingkat SMP topik {latihan_topik}. " \
                     f"Jangan langsung kasih jawaban, hanya soalnya saja."
    try:
        response = st.session_state.chat.send_message(latihan_prompt)
        soal_latihan = response.text if hasattr(response, "text") else str(response)
    except Exception as e:
        soal_latihan = f"Terjadi kesalahan: {e}"

    with st.chat_message("assistant"):
        st.markdown("📌 **Soal Latihan:**\n\n" + soal_latihan)
    st.session_state.messages.append({"role": "assistant", "content": "📌 **Soal Latihan:**\n\n" + soal_latihan})

# --- 6. Input & Response ---
prompt = st.chat_input("Tulis soal atau jawabanmu di sini...")

if prompt:
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    try:
        response = st.session_state.chat.send_message(prompt)
        if hasattr(response, "text"):
            answer = response.text
        else:
            try:
                answer = response.text()
            except Exception:
                answer = str(response)
    except Exception as e:
        answer = f"Terjadi kesalahan: {e}"

    with st.chat_message("assistant"):
        st.markdown(answer)
    st.session_state.messages.append({"role": "assistant", "content": answer})
