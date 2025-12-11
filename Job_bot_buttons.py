import telebot
from telebot import types
import sqlite3

# -----------------------------
# توکن ربات خود را اینجا قرار دهید
TOKEN = "8523604912:AAGvRGgakqxpWYZQn_0QnapElr4xk7A6yDQ"
bot = telebot.TeleBot(TOKEN)
# -----------------------------

# اتصال به دیتابیس
db = sqlite3.connect("users.db", check_same_thread=False)
cursor = db.cursor()

# ساخت جدول اگر وجود ندارد
cursor.execute("""
CREATE TABLE IF NOT EXISTS users (
    user_id INTEGER PRIMARY KEY,
    job TEXT
)
""")
db.commit()

# -----------------------------
# لیست شغل‌ها (می‌توانید تغییر دهید)
jobs_list = ["آشپز", "مديرمالي", "مديراداري", "بازارياب", "ديزاينر", "برقکار", "مديرپروژه", "صفاکار", "گارد", "عکاس", "فيلمبردار", "مديرفرهنگي", "موشن گرافيک", "کارمنداجتماعي", "استادکامپيوتر", "معلم", "انجينير", "نرس", "گدامدار", "داکتر", "فارمسست", "سروير", "واکسيناتور", "ويزيتور", "مديرمنابع بشري", "حسابدار", "ترجمان", "کارآموز"]

# -----------------------------
# دستور /start با کیبورد شغل‌ها
@bot.message_handler(commands=['start'])
def start(msg):
    chat_id = msg.chat.id
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True, one_time_keyboard=True)
    for job in jobs_list:
        markup.add(types.KeyboardButton(job))
    bot.send_message(chat_id,
                     "سلام! خوش آمدید.\nلطفاً شغل خود را انتخاب کنید:",
                     reply_markup=markup)

# دریافت انتخاب شغل از کاربر
@bot.message_handler(func=lambda m: m.text in jobs_list)
def save_job(msg):
    chat_id = msg.chat.id
    job = msg.text.strip()
    
    # ذخیره در دیتابیس
    cursor.execute("INSERT OR REPLACE INTO users (user_id, job) VALUES (?, ?)", (chat_id, job))
    db.commit()
    
    bot.send_message(chat_id, f"شغل شما ثبت شد: {job}\nاز این به بعد پست‌های مرتبط برای شما ارسال خواهد شد.",
                     reply_markup=types.ReplyKeyboardRemove())

# -----------------------------
# بررسی پست‌های کانال و ارسال به کاربران
@bot.channel_post_handler(func=lambda msg: True)
def channel_post(msg):
    text = msg.text or msg.caption or ""
    chat_id_channel = msg.chat.id
    
    hashtags = [word for word in text.split() if word.startswith("#")]
    
    for tag in hashtags:
        job = tag.replace("#", "")
        cursor.execute("SELECT user_id FROM users WHERE job=?", (job,))
        users = cursor.fetchall()
        for user in users:
            try:
                bot.copy_message(user[0], chat_id_channel, msg.message_id)
            except Exception as e:
                print(f"Error sending message to {user[0]}: {e}")

# -----------------------------
# اجرای ربات
print("Bot with buttons is running...")
bot.polling()
