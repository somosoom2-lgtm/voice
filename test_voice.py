import streamlit as st
import asyncio
import edge_tts
import re
import os    
import uuid

# --- ตั้งค่าหน้าเว็บ ---
st.set_page_config(page_title="AI Voice", page_icon="🎤")

# --- เวทมนตร์แต่งหน้าแอปให้สวยกริ๊บ ---
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Prompt:wght@300;400;500;600&display=swap');

    html, body, [class*="css"], .stMarkdown, p, span, label, input, h1, h2, h3, h4, h5, h6, .stTextArea textarea, .stButton button {
        font-family: 'Prompt', sans-serif !important;
    }

    .main-title {
        font-weight: 600;
        background: -webkit-linear-gradient(#FF4B2B, #FF416C);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        text-align: center;
    }

    h2, h3 {
        font-weight: 500 !important;
        color: #4A4A4A;
        margin-top: 20px !important;
    }

    .stTextArea textarea {
        border-radius: 12px !important;
        background-color: #fcfcfc !important;
        border: 1px solid #e0e0e0 !important;
    }

    .stTextArea label, .stFileUploader label {
        font-weight: 500 !important;
        font-size: 1.1rem !important;
        color: #FF4B2B !important;
    }

    .stButton button {
        border-radius: 12px !important;
        padding: 0.5rem 1rem !important;
        background: linear-gradient(135deg, #FF4B2B 0%, #FF416C 100%) !important;
        color: white !important;
        border: none !important;
        width: 100%;
    }
</style>
""", unsafe_allow_html=True)

st.markdown('<h1 class="main-title">🎤Voice: นักพากย์เอไอ</h1>', unsafe_allow_html=True)

st.info("💡 **เคล็ดลับ:** หากต้องการให้น้อง Voice พักหายใจขณะพูดสามารถใส่เว้นวรรคให้กับข้อความ หรือหากต้องการให้พักหายใจยาวๆให้ใช้การเคาะบรรทัดใหม่ให้แก่ข้อความนั้น")
st.markdown("---")

# --- UI Layout ---
box_top = st.container()
box_middle = st.container()
box_bottom = st.container()

uploaded_file = box_middle.file_uploader("📂 หรือถ้ามีบทยาวๆ อัปโหลดไฟล์ .txt ตรงนี้ได้เลยฮับ", type=["txt"])

if uploaded_file is not None:
    default_text = uploaded_file.read().decode("utf-8")
    box_middle.success("✅ ดูดสคริปต์จากไฟล์สำเร็จ!")
else:
    default_text = "สวัสดีค่าาา วันนี้อากาศดีม๊ากกกเลยยยย"

box_top.subheader("1. สคริปต์ข้อความ")
text_input = box_top.text_area("พิมพ์บทพูดที่ต้องการให้น้อง Voice พูดตรงนี้ได้เลย:", value=default_text, height=250)

box_bottom.markdown("---")
box_bottom.subheader("2. สอนน้องหน่อยนะ")
box_bottom.write("หากน้อง Voice พูดไม่ชัดเจน คุณสามารถสอนได้ตรงนี้ อาจเป็นภาษาอังกฤษ ภาษาไทยบางคำ หรือ คำย่อ")
custom_dict = box_bottom.text_area("พิมพ์คำที่ต้องการ (รูปแบบ: คำที่พิมพ์=คำอ่าน)", "Hotel=โฮเทล\nรร.=โรงเรียน")
box_bottom.markdown("---")

auto_pause = st.checkbox("✨ เว้นจังหวะหายใจอัตโนมัติ (เปลี่ยนช่องว่างเป็นลูกน้ำ)", value=True)

# --- โซนปรับแต่งเสียง ---
st.subheader("3. ปรับแต่งคาแรคเตอร์เสียง")
col_voice, col_speed, col_pitch, col_vol = st.columns(4)

with col_voice:
    voice_mapping = {
        "ผู้หญิง (เปรมวดี)": "th-TH-PremwadeeNeural",
        "ผู้ชาย (นิวัฒน์)": "th-TH-NiwatNeural"
    }
    selected_voice_name = st.selectbox("1. เลือกนักพากย์:", list(voice_mapping.keys()))
    voice_option = voice_mapping[selected_voice_name]

with col_speed:
    speed = st.slider("2. ความเร็ว (%)", -50, 50, 0, 5)
with col_pitch:
    pitch = st.slider("3. ระดับเสียง/ความหวาน (Hz)", -50, 50, 0, 5)
with col_vol:
    volume = st.slider("4. ความดัง (%)", -50, 50, 0, 5)

# --- ฟังก์ชันสร้างเสียง (เน้นเสถียร ไม่มีซับแล้ว) ---
async def generate_voice(text, voice, speed_val, pitch_val, vol_val):
    # ✨ ใช้ UUID สุ่มชื่อไฟล์ เพื่อไม่ให้ไฟล์ชื่อซ้ำกันและป้องกัน Error
    unique_id = uuid.uuid4().hex[:8]
    output_path = f"voice_{unique_id}.mp3"
    
    rate_str = f"{speed_val:+d}%" 
    pitch_str = f"{pitch_val:+d}Hz" 
    vol_str = f"{vol_val:+d}%"
    
    communicate = edge_tts.Communicate(text, voice, rate=rate_str, pitch=pitch_str, volume=vol_str)
    
    # สั่งบันทึกไฟล์เสียงเพียวๆ (เร็วและชัวร์ 100%)
    await communicate.save(output_path)
        
    return output_path

# --- ปุ่มกดทำงาน ---
if st.button("🎙️ ลองฟังเสียงที่คุณสร้างกันไหม!!"):
    if text_input:
        with st.spinner('กำลังบิลด์อารมณ์ให้นักพากย์...'):
            final_text = text_input 
            
            # 1. ระบบจัดการ Dictionary
            if custom_dict:
                for line in custom_dict.split('\n'):
                    if '=' in line:
                        old_word, new_word = line.split('=', 1)
                        final_text = final_text.replace(old_word.strip(), new_word.strip())
            
            # 2. ระบบสกัดคอมโบสระซ้ำ
            chars_to_fix = "ากยนมวลอดทงสบรพถคตจาเโแุูึี๊โยว"
            for char in chars_to_fix:
                final_text = re.sub(f'{char}{{3,}}', char, final_text)

            # 3. เตรียมตัวอ่าน (ใส่จังหวะหายใจ)
            if auto_pause:
                final_text = final_text.replace("\n", " . \n").replace(" ", " , ")
                
            # --- บิลด์เสียง ---
            audio_file = asyncio.run(generate_voice(final_text, voice_option, speed, pitch, volume))
            
            # ✨ เก็บข้อมูลลงลิ้นชัก (เพื่อไม่ให้หน้าเว็บรีเซ็ตตอนโหลด)
            st.session_state['audio_path'] = audio_file
            st.session_state['processed_text'] = final_text 
    else:
        st.warning("กรุณาพิมพ์ข้อความหรืออัปโหลดไฟล์ก่อนนะคะ")

st.markdown("---")

# --- ส่วนแสดงผล ---
if 'audio_path' in st.session_state:
    st.info(f"📝 บทที่ AI อ่านจริงๆ คือ: \n{st.session_state['processed_text']}")
    st.audio(st.session_state['audio_path'])

    # แสดงปุ่มโหลด MP3 แบบเต็มๆ กดได้รัวๆ ไม่ต้องบิลด์ใหม่
    with open(st.session_state['audio_path'], "rb") as f:
        st.download_button("📥 ดาวน์โหลดไฟล์เสียง (MP3)", f, "voice.mp3", key="dl_audio")