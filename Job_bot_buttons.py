import telebot
from telebot import types
import sqlite3

# -----------------------------
TOKEN = "8523604912:AAGvRGgakqxpWYZQn_0QnapElr4xk7A6yDQ"
bot = telebot.TeleBot(TOKEN)

CHANNEL_USERNAME = "@WazifaYab_Afghanistan"
# -----------------------------

# اتصال به دیتابیس
db = sqlite3.connect("users.db", check_same_thread=False)
cursor = db.cursor()

# ساخت جدول کاربران و شغل‌ها
cursor.execute("""
CREATE TABLE IF NOT EXISTS users (
    user_id INTEGER PRIMARY KEY,
    job TEXT
)
""")

# جدول جدید برای شمارش Start
cursor.execute("""
CREATE TABLE IF NOT EXISTS starts (
    user_id INTEGER PRIMARY KEY
)
""")

db.commit()

# -----------------------------
jobs_list = ["آشپز", "مديرمالي", "مديراداري", "بازارياب", "ديزاينر", "برقکار", 
             "مديرپروژه", "صفاکار", "قابله", "خياط", "فزيوتراپيست", "گارد", "عکاس", "فيلمبردار", "مديرفرهنگي", 
             "موشن گرافيک", "کارمنداجتماعي", "استادکامپيوتر", "معلم", "انجينير", 
             "نرس", "گدامدار", "داکتر", "جوشکار", "فارمسست", "سروير", "واکسيناتور", "ويزيتور", 
             "مديرمنابع بشري", "حسابدار", "ترجمان", "کارآموز"]
# -----------------------------

@bot.message_handler(commands=['start'])
def start(msg):
    chat_id = msg.chat.id

    # -----------------------------
    # ثبت Start کاربر اگر اولین بار باشد
    cursor.execute("INSERT OR IGNORE INTO starts (user_id) VALUES (?)", (chat_id,))
    db.commit()
    # -----------------------------

    # چک عضویت در کانال
    try:
        member = bot.get_chat_member(CHANNEL_USERNAME, chat_id)
        if member.status in ['left', 'kicked']:
            bot.send_message(chat_id, f"⚠️ شما باید ابتدا عضو کانال {CHANNEL_USERNAME} شوید تا بتوانید از ربات استفاده کنید.")
            return
    except Exception as e:
        bot.send_message(chat_id, "خطایی در بررسی عضویت شما رخ داد. لطفاً دوباره تلاش کنید.")
        print(f"Error checking membership: {e}")
        return

    # کیبورد انتخاب شغل
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True, one_time_keyboard=True)
    for job in jobs_list:
        markup.add(types.KeyboardButton(job))
    bot.send_message(chat_id,
                     "سلام! خوش آمدید.\nلطفاً شغل خود را انتخاب کنید:",
                     reply_markup=markup)

# -----------------------------
# دستور نمایش تعداد Start ها برای ادمین
@bot.message_handler(commands=['stats'])
def stats(msg):
    cursor.execute("SELECT COUNT(*) FROM starts")
    count = cursor.fetchone()[0]
    bot.send_message(msg.chat.id, f"📊 تعداد افرادی که ربات را استارت کرده‌اند: {count}")
# -----------------------------

@bot.message_handler(func=lambda m: m.text in jobs_list)
def save_job(msg):
    chat_id = msg.chat.id
    job = msg.text.strip()

    cursor.execute("INSERT OR REPLACE INTO users (user_id, job) VALUES (?, ?)", (chat_id, job))
    db.commit()

    bot.send_message(chat_id, f"شغل شما ثبت شد: {job}\nاز این به بعد پست‌های مرتبط برای شما ارسال خواهد شد.",
                     reply_markup=types.ReplyKeyboardRemove())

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
print("Bot is running...")
bot.infinity_polling()
