import os
from dotenv import load_dotenv
import telebot
from telebot import types
from checker import check_password, generate_strong_password

load_dotenv()

TOKEN = os.getenv("BOT_TOKEN")

if not TOKEN:
    raise ValueError("❌ BOT_TOKEN not found. Check your .env file!")

bot = telebot.TeleBot(TOKEN)
def main_menu():
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    markup.add(
        types.KeyboardButton("🔐 Check password"),
        types.KeyboardButton("🎲 Generate password"),
        types.KeyboardButton("ℹ️ About bot"),
        types.KeyboardButton("🆘 Help")
    )
    return markup

@bot.message_handler(commands=['start'])
def start(message):
    bot.send_message(
        message.chat.id,
        f"👋 Hi, {message.from_user.first_name}!\n\n"
        "I am a password security bot.\n"
        "Choose an option below 👇",
        reply_markup=main_menu()
    )


@bot.message_handler(func=lambda m: m.text == "🆘 Help")
def help_command(message):
    bot.send_message(
        message.chat.id,
        "📌 How to use:\n\n"
        "🔐 Check password — send your password for analysis\n"
        "🎲 Generate password — get strong password\n\n"
        "Bot checks:\n"
        "• Strength\n"
        "• Entropy\n"
        "• Leaks in databases"
    )


@bot.message_handler(func=lambda m: m.text == "ℹ️ About bot")
def about_command(message):
    bot.send_message(
        message.chat.id,
        "🤖 Password Checker Bot\n\n"
        "Educational project.\n"
        "Helps users create stronger passwords."
    )


@bot.message_handler(func=lambda m: m.text == "🔐 Check password")
def ask_password(message):
    bot.send_message(
        message.chat.id,
        "✍️ Send me your password and I will analyze it."
    )


@bot.message_handler(func=lambda m: m.text == "🎲 Generate password")
def generate_password_handler(message):
    password = generate_strong_password()
    bot.send_message(
        message.chat.id,
        f"🎲 Your strong password:\n\n`{password}`\n\n⚠️ Save it somewhere safe!",
        parse_mode="Markdown",
        reply_markup=main_menu()
    )


@bot.message_handler(func=lambda message: not message.text.startswith(("🆘", "ℹ️", "🔐", "🎲", "/")))
def password_handler(message):
    password = message.text.strip()

    if not password:
        bot.send_message(message.chat.id, "❌ Please enter a password")
        return

    result = check_password(password)

    reply = (
        f"🔐 Password analysis:\n\n"
        f"• Strength: {result['strength']}\n"
        f"• Entropy: {result['entropy']}\n"
        f"• Leaks: {result['pwned_count']}\n\n"
    )

    if result['tips']:
        reply += "💡 Tips:\n" + "\n".join(f"• {tip}" for tip in result['tips'])

    reply += f"\n\n📘 Explanation:\n{result['explanation']}"

    bot.send_message(message.chat.id, reply, reply_markup=main_menu())


print("Bot is running...")
bot.infinity_polling()
