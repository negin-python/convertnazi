import telebot
from fpdf import FPDF
import sqlite3
import os

TOKEN = "7811598403:AAEIxV0aHfQ5L9Pm6L4aApY-ciaktQIa8C0"
bot = telebot.TeleBot(TOKEN)


class PDF(FPDF):
    def header(self):
        self.set_font("Vazir", '', 12)
        self.cell(0, 10, '📄 فایل PDF شما', ln=True, align='C')


def init_db():
    conn = sqlite3.connect('users.db')
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS user_states (
            chat_id INTEGER PRIMARY KEY,
            step TEXT,
            filename TEXT
        )
    ''')
    conn.commit()
    conn.close()


def set_user_state(chat_id, step, filename=None):
    conn = sqlite3.connect('users.db')
    cursor = conn.cursor()
    cursor.execute('''
        INSERT OR REPLACE INTO user_states (chat_id, step, filename)
        VALUES (?, ?, ?)
    ''', (chat_id, step, filename))
    conn.commit()
    conn.close()


def get_user_state(chat_id):
    conn = sqlite3.connect('users.db')
    cursor = conn.cursor()
    cursor.execute(
        'SELECT step, filename FROM user_states WHERE chat_id=?', (chat_id,))
    result = cursor.fetchone()
    conn.close()
    return result if result else (None, None)


def clear_user_state(chat_id):
    conn = sqlite3.connect('users.db')
    cursor = conn.cursor()
    cursor.execute('DELETE FROM user_states WHERE chat_id=?', (chat_id,))
    conn.commit()
    conn.close()

# شروع اولیه


@bot.message_handler(commands=['start'])
def start(message):
    chat_id = message.chat.id
    set_user_state(chat_id, 'get_filename')
    bot.send_message(chat_id, "سلام نگین! 📝 لطفاً اسم فایل PDF رو وارد کن:")

# پاسخ به پیام‌ها


@bot.message_handler(func=lambda msg: msg.text)
def handle_message(message):
    chat_id = message.chat.id
    text = message.text.strip()
    step, filename = get_user_state(chat_id)

    if not step:
        bot.send_message(
            chat_id, "از ابتدا شروع می‌کنیم! لطفاً دستور /start رو بزن.")
        return

    try:
        if step == "get_filename":
            safe_name = ''.join(
                c for c in text if c.isalnum() or c in ('_', '-'))
            filename = f"{chat_id}_{safe_name}.pdf"
            set_user_state(chat_id, "get_text", filename)
            bot.send_message(
                chat_id, "عالیه! حالا متن فارسی‌ات رو بفرست تا تبدیلش کنم به PDF ✨")

        elif step == "get_text":
            pdf = PDF()
            pdf.add_page()
            pdf.add_font("Vazir", '', "Vazimatn_Regular.ttf", uni=True)
            pdf.set_font("Vazir", '', 14)
            pdf.multi_cell(0, 10, text)
            pdf.output(filename)

            with open(filename, "rb") as f:
                bot.send_document(chat_id, f)

            bot.send_message(
                chat_id, "✅ فایل PDF با موفقیت ساخته شد و ارسال شد!")

    except Exception as e:
        bot.send_message(chat_id, f"خطا رخ داد 😢: {e}")

    finally:
        clear_user_state(chat_id)
        if filename and os.path.exists(filename):
            os.remove(filename)


# اجرا
init_db()
bot.polling()
