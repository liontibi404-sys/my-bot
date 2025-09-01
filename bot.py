import os
import re
import telebot
from telebot import types
import time

# ضع التوكن الخاص فيك هون
TOKEN = "8148549098:AAFTIg0N58s8zZ9hRju-WB3DfhbCXeizjTM"
bot = telebot.TeleBot(TOKEN)

# المواد
SUBJECTS = [
    "Medical Microbiology",
    "Genetics",
    "Biochemistry",
    "Organic chemistry (BIO students)",
    "Animal Physiology lab",
    "Calculas",
    "Lab.Plant physiology",
    "Organic laboratory",
    "إعلانات",
    "Biotechnology laboratory",
    "CHEMISTRY 2",
    "Botany",
    "LAB BIO2 DR.fawzi",
    "بيولوجيا الخلية",
    "علم النبات",
    "Histology lab",
    "Histology",
    "Random info and stuff",
    "Microbiology",
    "C++",
    "Animal Physiology",
    "BIO1",
    "Biotechnology",
    "General biology laboratory 103(1)",
    "physics 1",
    "فقاريات",
    "الاحصاء الحيوي",
    "Plant physiology",
    "CHEM101",
    "Lab Microbiology",
    "general chemistry laboratory 106(2)",
    "general chemistry laboratory 103(1)",
    "عسكرية",
    "تربية اعلام",
    "LAB BIO2 DR.OMAR",
    "Hematology",
    "Histology laboratory",
    "الاحصاء",
    "E101",
    "حاسوب 99",
    "Invertebrate",
    "Immunology",
    "علم البيئة",
    "zoology",
    "F101",
    "نباتات اقتصاديه وطنيه",
    "Lab Zoology",
    "مهارات حياتية",
    "نظم اسلامية",
    "ثقافة اسلامية",
    "وطنية",
    "اللغة الألمانية",
    "وراثة",
    "Bio2",
    "فارسي",
    "كالك 1",
    "بيئه مايكرو",
    "general biology 3",
    "Arabic 101",
    "Arabic 99",
    "E 99"
]

# دالة تنظيف الأسماء لمجلدات آمنة
def safe_folder_name(name: str) -> str:
    safe = re.sub(r'[^\w\s-]', '', name, flags=re.UNICODE)
    safe = re.sub(r'\s+', '_', safe)
    return safe.strip("_")

# إنشاء مجلدات لكل مادة
for subject in SUBJECTS:
    safe_name = safe_folder_name(subject)
    subject_path = os.path.join("files", safe_name)
    os.makedirs(os.path.join(subject_path, "summaries"), exist_ok=True)
    os.makedirs(os.path.join(subject_path, "exams"), exist_ok=True)
    os.makedirs(os.path.join(subject_path, "suggestions"), exist_ok=True)

# نخزن المادة المختارة لكل مستخدم
user_subjects = {}

# زر بدء البوت
def start_markup():
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    markup.add("🚀 ابدأ البوت")
    return markup

# القائمة الرئيسية للمواد
def main_menu_markup():
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    for subject in SUBJECTS:
        markup.add(types.KeyboardButton(subject))
    return markup

# رسالة البداية
@bot.message_handler(commands=['start'])
def send_welcome(message):
    bot.send_message(message.chat.id, "مرحبًا! اضغط الزر للبدء:", reply_markup=start_markup())

# عند الضغط على زر البدء
@bot.message_handler(func=lambda msg: msg.text == "🚀 ابدأ البوت")
def start_bot(message):
    bot.send_message(message.chat.id, "📚 اختر المادة:", reply_markup=main_menu_markup())

# عند اختيار مادة
@bot.message_handler(func=lambda msg: msg.text in SUBJECTS)
def show_options(message):
    subject = message.text
    user_subjects[message.chat.id] = subject  # تخزين المادة
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    markup.add("📘 تلاخيص", "📗 سنوات", "📕 اسئلة مقترحة")
    markup.add("🔙 رجوع")
    bot.send_message(message.chat.id, f"✅ اختر القسم لمادة: {subject}", reply_markup=markup)

# التعامل مع الأقسام
@bot.message_handler(func=lambda msg: msg.text in ["📘 تلاخيص", "📗 سنوات", "📕 اسئلة مقترحة", "🔙 رجوع"])
def handle_section(message):
    chat_id = message.chat.id
    text = message.text

    if text == "🔙 رجوع":
        bot.send_message(chat_id, "📚 اختر المادة:", reply_markup=main_menu_markup())
        return

    # إذا المستخدم ما اختار مادة قبل
    if chat_id not in user_subjects:
        bot.send_message(chat_id, "⚠️ الرجاء اختيار مادة أولاً.", reply_markup=main_menu_markup())
        return

    subject = user_subjects[chat_id]
    safe_name = safe_folder_name(subject)

    section_map = {
        "📘 تلاخيص": "summaries",
        "📗 سنوات": "exams",
        "📕 اسئلة مقترحة": "suggestions"
    }
    section = section_map.get(text)

    subject_path = os.path.join("files", safe_name, section)

    if not os.path.exists(subject_path):
        bot.send_message(chat_id, f"⚠️ لا يوجد ملفات في {text} لمادة {subject}")
        return

    files = os.listdir(subject_path)
    if not files:
        bot.send_message(chat_id, f"⚠️ لا يوجد ملفات في {text} لمادة {subject}")
    else:
        for f in files:
            file_path = os.path.join(subject_path, f)
            with open(file_path, "rb") as file:
                if f.lower().endswith((".png", ".jpg", ".jpeg")):
                    bot.send_photo(chat_id, file)
                else:
                    bot.send_document(chat_id, file)

    bot.send_message(chat_id, "🔗 في حال البوت ما تحدث فوتو على قروب التلقرام بتلاقو كلشي هناك: https://t.me/+XGWX1nh_XcJlM2Vk")

# رسالة لأي رسالة غير معروفة
@bot.message_handler(func=lambda msg: True)
def unknown_message(message):
    bot.send_message(message.chat.id, "⚠️ يرجى الضغط على زر البدء لتشغيل البوت.", reply_markup=start_markup())

# تشغيل البوت مع حماية من التوقف
print("🤖 Bot is running...")
while True:
    try:
        bot.polling(none_stop=True)
    except Exception as e:
        print("حدث خطأ، إعادة التشغيل بعد 5 ثواني:", e)
        time.sleep(5)


