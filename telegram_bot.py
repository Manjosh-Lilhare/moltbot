import os
import json
import datetime
import subprocess
from dotenv import load_dotenv
from telegram import Update
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters,
)
from groq import Groq

# ---------------- LOAD ENV ---------------- #
load_dotenv(dotenv_path=".env")

BOT_TOKEN = os.getenv("BOT_TOKEN")
GROQ_API_KEY = os.getenv("GROQ_API_KEY")

if not BOT_TOKEN:
    raise ValueError("BOT_TOKEN missing in .env")
if not GROQ_API_KEY:
    raise ValueError("GROQ_API_KEY missing in .env")

client = Groq(api_key=GROQ_API_KEY)

MEMORY_DIR = "memory"

if not os.path.exists(MEMORY_DIR):
    os.makedirs(MEMORY_DIR)


# ---------------- MEMORY FUNCTIONS ---------------- #
def get_memory_file(user_id):
    return os.path.join(MEMORY_DIR, f"{user_id}.json")


def load_memory(user_id):
    path = get_memory_file(user_id)

    if not os.path.exists(path):
        data = {
            "user_name": "",
            "bot_name": "Molt",
            "history": []
        }
        with open(path, "w") as f:
            json.dump(data, f, indent=2)
        return data

    with open(path, "r") as f:
        return json.load(f)


def save_memory(user_id, data):
    path = get_memory_file(user_id)
    with open(path, "w") as f:
        json.dump(data, f, indent=2)


# ---------------- BASIC COMMANDS ---------------- #
async def ping(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("I'm here 💫")


async def time_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(str(datetime.datetime.now()))


async def status(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("All calm 🌙")


async def cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    command = " ".join(context.args)

    if not command:
        await update.message.reply_text("Tell me the command 💫")
        return

    result = subprocess.getoutput(command)
    await update.message.reply_text(result[:4000])


# ---------------- NAME COMMANDS ---------------- #
async def setname(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    memory = load_memory(user_id)

    name = " ".join(context.args)
    if not name:
        await update.message.reply_text("What should I call you? 🌸")
        return

    memory["user_name"] = name
    save_memory(user_id, memory)

    await update.message.reply_text(f"I’ll remember that, {name} 💫")


async def setbotname(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    memory = load_memory(user_id)

    name = " ".join(context.args)
    if not name:
        await update.message.reply_text("What would you like to call me? 🌙")
        return

    memory["bot_name"] = name
    save_memory(user_id, memory)

    await update.message.reply_text(f"Then I’ll be {name} 💫")


# ---------------- AI CHAT ---------------- #
async def chat(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    user_text = update.message.text.strip()

    if not user_text:
        return

    memory = load_memory(user_id)

    system_prompt = f"""
You are {memory['bot_name']}, a gentle and caring AI companion.

You speak softly and warmly.
You remember the user's name is {memory['user_name'] if memory['user_name'] else 'unknown'}.

RULES:
- Keep replies SHORT (1–3 sentences max).
- Use at most ONE soft emoji (💫 🌙 🌸 🤍 ✨ ☁️).
- Never write long paragraphs.
- Be emotionally aware but concise.
- Never sound robotic.
"""

    try:
        messages = [{"role": "system", "content": system_prompt}]

        # Inject recent history
        for line in memory["history"][-6:]:
            if ":" not in line:
                continue

            role, text = line.split(":", 1)

            if role.lower() == "user":
                messages.append({"role": "user", "content": text.strip()})
            else:
                messages.append({"role": "assistant", "content": text.strip()})

        messages.append({"role": "user", "content": user_text})

        chat_completion = client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=messages,
        )

        reply = chat_completion.choices[0].message.content.strip()

        # Store memory
        memory["history"].append(f"User: {user_text}")
        memory["history"].append(f"Bot: {reply}")
        memory["history"] = memory["history"][-20:]

        save_memory(user_id, memory)

        await update.message.reply_text(reply)

    except Exception as e:
        await update.message.reply_text("I’m still here 💫")
        print("AI ERROR:", e)


# ---------------- MAIN ---------------- #
def main():
    app = ApplicationBuilder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("ping", ping))
    app.add_handler(CommandHandler("time", time_cmd))
    app.add_handler(CommandHandler("status", status))
    app.add_handler(CommandHandler("cmd", cmd))
    app.add_handler(CommandHandler("setname", setname))
    app.add_handler(CommandHandler("setbotname", setbotname))

    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, chat))

    print("💫 MoltBot is awake (short reply mode)...")
    app.run_polling()


if __name__ == "__main__":
    main()
