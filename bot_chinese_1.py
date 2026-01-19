# -*- coding: utf-8 -*-
"""
Telegram bot: Chinese characters quiz (Top 30 / 60 / 100)

- No decorative emojis (no flags, no character emoji)
- Result indicators only: 🟢 correct / 🔴 wrong
- Service buttons have emojis for clarity
"""

import random
from typing import List, Dict, Tuple

from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.constants import ParseMode
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    CallbackQueryHandler,
    ContextTypes,
)

# =========================
# TOKEN
# =========================
BOT_TOKEN = "8365917225:AAGjPnXya6OvR2O7d_9z2hn1irPv-bb9ylE"

# =========================
# TOP 100 CONTENT CHARACTERS
# =========================
CHARS_100: List[Tuple[str, str]] = [
    ("我", "я"), ("你", "ты"), ("他", "он"), ("她", "она"),
    ("人", "человек"), ("子", "ребёнок"), ("女", "женщина"), ("男", "мужчина"),
    ("母", "мать"), ("父", "отец"), ("友", "друг"), ("爱", "любить"),
    ("心", "сердце"), ("头", "голова"), ("手", "рука"), ("眼", "глаз"), ("口", "рот"),
    ("日", "день"), ("月", "месяц"), ("年", "год"), ("天", "день"),
    ("时", "время"), ("分", "минута"),
    ("春", "весна"), ("夏", "лето"), ("秋", "осень"), ("冬", "зима"),
    ("东", "восток"), ("西", "запад"), ("南", "юг"), ("北", "север"),
    ("前", "перед"), ("后", "зад"), ("左", "лево"), ("右", "право"), ("中", "центр"),
    ("家", "дом"), ("国", "страна"), ("城", "город"), ("路", "дорога"),
    ("门", "дверь"), ("室", "комната"), ("校", "школа"), ("店", "магазин"),
    ("学", "учиться"), ("书", "книга"), ("字", "иероглиф"), ("名", "имя"),
    ("话", "слово"), ("问", "спрашивать"), ("答", "отвечать"),
    ("说", "говорить"), ("听", "слушать"), ("看", "смотреть"),
    ("来", "приходить"), ("去", "идти"), ("回", "возвращаться"),
    ("走", "ходить"), ("跑", "бежать"), ("坐", "сидеть"), ("站", "стоять"),
    ("开", "открывать"), ("关", "закрывать"), ("买", "покупать"), ("卖", "продавать"),
    ("水", "вода"), ("茶", "чай"), ("饭", "еда"),
    ("猫", "кот"), ("狗", "собака"),
    ("大", "большой"), ("小", "маленький"), ("好", "хороший"), ("坏", "плохой"),
    ("快", "быстрый"), ("慢", "медленный"),
    ("常", "часто"), ("早", "рано"), ("晚", "поздно"),
]

# =========================
# STATE KEYS
# =========================
K_POOL = "pool"
K_CURRENT = "current"
K_OPTIONS = "options"
K_CORRECT = "correct"

# =========================
# UI
# =========================
def menu_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("Учить топ 30 иероглифов", callback_data="SET_30")],
        [InlineKeyboardButton("Учить топ 60 иероглифов", callback_data="SET_60")],
        [InlineKeyboardButton("Учить топ 100 иероглифов", callback_data="SET_100")],
    ])

def question_keyboard(options: List[str]) -> InlineKeyboardMarkup:
    kb = [[InlineKeyboardButton(opt, callback_data=f"ANS::{i}")]
          for i, opt in enumerate(options)]
    kb += [
        [InlineKeyboardButton("👁 Показать правильный ответ", callback_data="SHOW")],
        [InlineKeyboardButton("🏁 В начальное меню", callback_data="MENU")],
    ]
    return InlineKeyboardMarkup(kb)

def after_show_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("Следующий", callback_data="NEXT")],
        [InlineKeyboardButton("🏁 В начальное меню", callback_data="MENU")],
    ])

# =========================
# CORE
# =========================
def choose_pool(size: int):
    return [{"ch": ch, "ru": ru} for ch, ru in CHARS_100[:size]]

def pick_question(context: ContextTypes.DEFAULT_TYPE):
    pool = context.user_data[K_POOL]
    cur = random.choice(pool)
    correct = cur["ru"]

    meanings = [x["ru"] for x in pool if x["ru"] != correct]
    distractors = random.sample(meanings, 3)
    options = distractors + [correct]
    random.shuffle(options)

    context.user_data.update({
        K_CURRENT: cur,
        K_OPTIONS: options,
        K_CORRECT: correct
    })

async def send_question(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if K_CURRENT not in context.user_data:
        pick_question(context)

    cur = context.user_data[K_CURRENT]
    opts = context.user_data[K_OPTIONS]

    await update.effective_chat.send_message(
        f"<b>Иероглиф:</b>\n<b>{cur['ch']}</b>\n\nВыбери правильное значение:",
        parse_mode=ParseMode.HTML,
        reply_markup=question_keyboard(opts),
    )

# =========================
# HANDLERS
# =========================
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data.clear()
    await update.message.reply_text(
        "Это тест для запоминания частотных китайских иероглифов.\n\n"
        "Выбери режим:",
        reply_markup=menu_keyboard(),
    )

async def on_button(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    d = q.data

    if d == "MENU":
        context.user_data.clear()
        await q.edit_message_text("Выбери режим:", reply_markup=menu_keyboard())
        return

    if d.startswith("SET_"):
        size = int(d.split("_")[1])
        context.user_data[K_POOL] = choose_pool(size)
        pick_question(context)
        await q.edit_message_text(f"Режим выбран: топ {size}.")
        await send_question(update, context)
        return

    if d == "NEXT":
        pick_question(context)
        await send_question(update, context)
        return

    if d == "SHOW":
        cur = context.user_data[K_CURRENT]
        await q.edit_message_text(
            f"Правильный ответ:\n\n<b>{cur['ch']}</b>\n<b>{cur['ru']}</b>",
            parse_mode=ParseMode.HTML,
            reply_markup=after_show_keyboard(),
        )
        return

    if d.startswith("ANS::"):
        idx = int(d.split("::")[1])
        opts = context.user_data[K_OPTIONS]
        cur = context.user_data[K_CURRENT]
        correct = context.user_data[K_CORRECT]

        if opts[idx] == correct:
            await q.edit_message_text(
                f"🟢 Правильно.\n\n<b>{cur['ch']}</b>\n<b>{correct}</b>",
                parse_mode=ParseMode.HTML,
            )
            pick_question(context)
            await send_question(update, context)
        else:
            await q.edit_message_text(
                f"🔴 Неверно. Попробуй ещё раз.\n\n<b>{cur['ch']}</b>",
                parse_mode=ParseMode.HTML,
                reply_markup=question_keyboard(opts),
            )

# =========================
# MAIN
# =========================
def main():
    app = ApplicationBuilder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(on_button))
    print("Bot is running...")
    app.run_polling()

if __name__ == "__main__":
    main()
