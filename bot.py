import asyncio
import logging
from idlelib import query
from typing import Optional, Tuple

from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, ContextTypes, CallbackQueryHandler, MessageHandler, filters

from application.presets import PRESETS
from application.formatting.parser import parse_flags_and_text, parse_sections, apply_preset
from application.music_data import GENRES, MOODS, VOCAL_TYPES, TEMPOS, LANGUAGES, INSTRUMENTS_CATEGORIES, SECTION_TYPES
from domain.services.prompt_formatter import PromptFormatterService
from domain.value_objects.prompt_options import PromptOptions
from infrastructure.config import load_config, is_allowed
from dataclasses import replace
from enum import Enum

class UserState(Enum):
    IDLE = "idle"
    SETTING_GENRE = "setting_genre"
    SETTING_MOOD = "setting_mood"  
    SETTING_VOCAL = "setting_vocal"
    SETTING_TEMPO = "setting_tempo"
    SETTING_LANGUAGE = "setting_language"
    SETTING_INSTRUMENTS = "setting_instruments"
    SETTING_TITLE = "setting_title"
    EDITING_SECTIONS = "editing_sections"
    ADDING_SECTION = "adding_section"


# Настройка логирования
logging.basicConfig(
    level=logging.DEBUG,
    format="%(asctime)s %(levelname)s %(name)s:%(lineno)d — %(message)s",
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler('bot.log', encoding='utf-8')
    ]
)
log = logging.getLogger("suno_formatter_bot")

# Логирование для всех модулей
logging.getLogger("telegram").setLevel(logging.INFO)
logging.getLogger("httpx").setLevel(logging.WARNING)

HELP_TEXT = (
    "🎵 Suno Formatter Bot\n"
    "Превращает ваши идеи в готовые промпты для Suno v4.5+\n\n"
    "🎯 Как пользоваться:\n"
    "1. Нажмите 'Создать промпт' — запустить мастер создания\n"
    "2. Или отправьте lyrics и нажмите 'Форматировать'\n\n"
    "📋 Основные команды:\n"
    "/start — главное меню\n"
    "/format — быстро отформатировать сохраненные lyrics\n"
    "/presets — посмотреть готовые стили\n"
    "/help — эта справка\n\n"
    "✏️ Разметка lyrics:\n"
    "verse: текст куплета\n"
    "chorus: текст припева\n"
    "bridge: текст бриджа\n\n"
    "Или просто отправьте текст — бот сам определит структуру!"
)


def _extract_text_after_command(update: Update) -> str:
    text = (update.effective_message.text or "").strip()
    # Обрезаем /format и упоминание бота, если есть
    if text.startswith("/format"):
        parts = text.split(maxsplit=1)
        return parts[1] if len(parts) > 1 else ""
    return text


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    log.info(f"Start command from user {update.effective_user.id} ({update.effective_user.first_name})")

    cfg = context.application.bot_data.get("config")
    user = update.effective_user

    log.debug(f"Config loaded: token={'***' if cfg.token else None}, allowed_users={cfg.allowed_users}")

    if not is_allowed(user.id, cfg.allowed_users):
        log.warning(f"Access denied for user {user.id}")
        await update.effective_message.reply_text(
            "Привет! Доступ к этому боту ограничен. Обратитесь к администратору."
        )
        return

    keyboard = [
        [InlineKeyboardButton("🚀 БЫСТРЫЙ СТАРТ", callback_data="quick_start")],
        [InlineKeyboardButton("📝 Отправить lyrics", callback_data="send_lyrics_help")],
        [InlineKeyboardButton("🎨 Создать с настройками", callback_data="create_prompt"),
         InlineKeyboardButton("📋 Готовые стили", callback_data="show_presets")],
        [InlineKeyboardButton("❓ Помощь", callback_data="show_help"),
         InlineKeyboardButton("📋 История", callback_data="show_history"),
         InlineKeyboardButton("⚙️ Настройки", callback_data="bot_settings")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)

    await update.effective_message.reply_text(
        f"🎵 Привет, {user.first_name}!\n\n"
        "Создам промпты для Suno v4.5+ из ваших идей\n\n"
        "┏━━━━━━━━━━━━━━━━━━━━━━━━┓\n"
        "┃ 🚀 БЫСТРЫЙ СТАРТ       ┃\n" 
        "┗━━━━━━━━━━━━━━━━━━━━━━━━┛\n\n"
        "┏━━━━━━━━━━━━━━━━━━━━━━━━┓\n"
        "┃ 🎛️ ПРОДВИНУТЫЙ РЕЖИМ   ┃\n"
        "┗━━━━━━━━━━━━━━━━━━━━━━━━┛",
        reply_markup=reply_markup
    )


async def help_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.effective_message.reply_text(HELP_TEXT)


async def whoami(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user = update.effective_user
    await update.effective_message.reply_text(f"Ваш user_id: {user.id}")


async def presets_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    lines = ["Доступные пресеты:"]
    for name, data in PRESETS.items():
        desc = data.get("description", "")
        lines.append(f"- {name}: {desc}")
    await update.effective_message.reply_text("\n".join(lines))


async def format_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    cfg = context.application.bot_data.get("config")
    user = update.effective_user
    if not is_allowed(user.id, cfg.allowed_users):
        await update.effective_message.reply_text("Доступ запрещён.")
        return

    # Проверяем, есть ли сохраненный текст
    user_data = context.user_data
    saved_text = user_data.get("last_text", "")

    if not saved_text:
        await update.effective_message.reply_text(
            "❌ Нет сохраненного текста для форматирования.\n\n"
            "Сначала отправьте текст песни, затем используйте /format\n"
            "Или воспользуйтесь /create для пошагового создания."
        )
        return

    # Используем стандартные настройки или сохраненные
    opts = user_data.get("current_options", PromptOptions())

    sections = parse_sections(saved_text)
    formatter = PromptFormatterService()
    formatted = formatter.format(opts, sections)

    # Telegram лимит: до ~4096, оставим запас
    MAX_LEN = 3500
    if len(formatted) > MAX_LEN:
        formatted = formatted[:MAX_LEN - 1] + "…"

    keyboard = [
        [InlineKeyboardButton("🎯 Новый промпт", callback_data="create_prompt")],
        [InlineKeyboardButton("⚙️ Изменить настройки", callback_data="edit_settings")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)

    await update.effective_message.reply_text(formatted, reply_markup=reply_markup)


async def create_prompt_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Запуск мастера создания промпта"""
    cfg = context.application.bot_data.get("config")
    user = update.effective_user
    if not is_allowed(user.id, cfg.allowed_users):
        await update.effective_message.reply_text("Доступ запрещён.")
        return

    keyboard = []
    for name, data in PRESETS.items():
        desc = data.get("description", name)
        keyboard.append([InlineKeyboardButton(f"🎵 {desc}", callback_data=f"preset_{name}")])

    keyboard.append([InlineKeyboardButton("⚙️ Настроить вручную", callback_data="manual_setup")])
    reply_markup = InlineKeyboardMarkup(keyboard)

    await update.effective_message.reply_text(
        "🎯 Выберите готовый стиль или настройте вручную:",
        reply_markup=reply_markup
    )


async def handle_text_message(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Обработка текстовых сообщений"""
    cfg = context.application.bot_data.get("config")
    user = update.effective_user
    if not is_allowed(user.id, cfg.allowed_users):
        return

    text = update.effective_message.text
    if not text or text.startswith('/'):
        return

    user_data = context.user_data
    current_state = user_data.get("state", UserState.IDLE)

    # Обработка состояний
    if current_state == UserState.SETTING_TITLE:
        opts = user_data.get("current_options", PromptOptions())
        user_data["current_options"] = replace(opts, title=text)
        user_data["state"] = UserState.IDLE

        keyboard = [[InlineKeyboardButton("🔙 К настройкам", callback_data="edit_settings")]]
        reply_markup = InlineKeyboardMarkup(keyboard)

        await update.effective_message.reply_text(
            f"✅ Название установлено: {text}",
            reply_markup=reply_markup
        )
        return

    elif current_state == UserState.ADDING_SECTION:
        sections = user_data.get("edited_sections", [])
        section_type = user_data.get("adding_section_type", "Verse")

        sections.append((section_type, text))
        user_data["edited_sections"] = sections
        user_data["state"] = UserState.IDLE

        keyboard = [[InlineKeyboardButton("🔙 К lyrics editor", callback_data="edit_sections")]]
        reply_markup = InlineKeyboardMarkup(keyboard)

        await update.effective_message.reply_text(
            f"✅ Section '{section_type}' добавлена!",
            reply_markup=reply_markup
        )
        return

    # Анализ полученных lyrics
    sections = parse_sections(text)
    section_count = len(sections)

    # Обычное сохранение lyrics
    user_data["last_text"] = text

    # Улучшенное сообщение с анализом
    analysis_text = f"✅ Lyrics получены и обработаны!\n\n"
    analysis_text += f"📊 АНАЛИЗ:\n"
    analysis_text += f"Найдено sections: {section_count}\n"

    # Показываем найденные секции
    section_types = [s[0] for s in sections[:4]]  # Первые 4
    if section_types:
        analysis_text += "🎵 " + ", ".join(section_types)
        if len(sections) > 4:
            analysis_text += f" и ещё {len(sections)-4}"
        analysis_text += "\n"

    keyboard = [
        [InlineKeyboardButton("🚀 Создать сейчас", callback_data="quick_format"),
         InlineKeyboardButton("⚙️ Настроить", callback_data="create_prompt")],
        [InlineKeyboardButton("📝 Редактировать sections", callback_data="edit_sections")],
        [InlineKeyboardButton("🎵 Pop", callback_data="preset_pop_radio"),
         InlineKeyboardButton("🎸 Rock", callback_data="preset_rock"),
         InlineKeyboardButton("🎤 Hip-Hop", callback_data="preset_hiphop_trap")],
        [InlineKeyboardButton("🏠 Главная", callback_data="back_to_start"),
         InlineKeyboardButton("🔄 Новые lyrics", callback_data="send_lyrics_help")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)

    await update.effective_message.reply_text(
        analysis_text,
        reply_markup=reply_markup
    )


async def handle_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Обработчик callback запросов от inline кнопок"""
    query = update.callback_query
    user = query.from_user

    log.info(f"Callback from user {user.id}: {query.data}")

    try:
        await query.answer()
    except Exception as e:
        log.error(f"Error answering callback: {e}")

    data = query.data
    user_data = context.user_data

    log.debug(f"User data keys: {list(user_data.keys())}")

    try:
        if data == "show_help":
        await query.edit_message_text(HELP_TEXT)

    elif data == "show_presets":
        lines = ["🎵 Доступные готовые стили:\n"]
        for name, preset_data in PRESETS.items():
            desc = preset_data.get("description", name)
            lines.append(f"• {desc}")

        keyboard = [[InlineKeyboardButton("🔙 Назад", callback_data="back_to_start")]]
        reply_markup = InlineKeyboardMarkup(keyboard)

        await query.edit_message_text("\n".join(lines), reply_markup=reply_markup)

    elif data == "create_prompt":
        keyboard = []
        for name, preset_data in PRESETS.items():
            desc = preset_data.get("description", name)
            keyboard.append([InlineKeyboardButton(f"🎵 {desc}", callback_data=f"preset_{name}")])

        keyboard.append([InlineKeyboardButton("⚙️ Настроить вручную", callback_data="manual_setup")])
        keyboard.append([InlineKeyboardButton("🔙 Назад", callback_data="back_to_start")])
        reply_markup = InlineKeyboardMarkup(keyboard)

        await query.edit_message_text(
            "🎯 Выберите готовый стиль или настройте вручную:",
            reply_markup=reply_markup
        )

    elif data == "manual_setup":
        await show_settings_menu(query, user_data)

    elif data == "edit_settings":
        await show_settings_menu(query, user_data)

    elif data.startswith("preset_"):
        preset_name = data[7:]  # убираем "preset_"
        preset = PRESETS.get(preset_name)

        if preset:
            # Применяем пресет
            opts = apply_preset(PromptOptions(), preset)
            user_data["current_options"] = opts

            desc = preset.get("description", preset_name)

            if user_data.get("last_text"):
                await show_result_with_options(query, user_data, f"✅ Использован стиль: {desc}")
            else:
                await query.edit_message_text(
                    f"✅ Выбран стиль: {desc}\n\n"
                    "Теперь отправьте текст песни (стихи, идеи)..."
                )

    elif data == "quick_format":
        if user_data.get("last_text"):
            await show_result_with_options(query, user_data, "")
        else:
            await query.edit_message_text(
                "❌ Нет сохраненного текста.\nОтправьте текст песни сначала."
            )

    # Обработчики настроек
    elif data == "set_genre":
        await show_genre_menu(query, user_data)
    elif data == "set_mood":
        await show_mood_menu(query, user_data)
    elif data == "set_vocal":
        await show_vocal_menu(query, user_data)
    elif data == "set_tempo":
        await show_tempo_menu(query, user_data)
    elif data == "set_language":
        await show_language_menu(query, user_data)
    elif data == "set_instruments":
        await show_instruments_menu(query, user_data)
    elif data == "set_title":
        user_data["state"] = UserState.SETTING_TITLE
        await query.edit_message_text(
            "🏷️ Напишите название песни:",
            reply_markup=InlineKeyboardMarkup([[
                InlineKeyboardButton("🔙 Назад", callback_data="edit_settings")
            ]])
        )

    # Обработчики выбора значений
    elif data.startswith("genre_"):
        genre = data[6:]
        opts = user_data.get("current_options", PromptOptions())
        user_data["current_options"] = replace(opts, genre=genre)
        await show_settings_menu(query, user_data, f"✅ Жанр: {GENRES.get(genre, genre)}")

    elif data.startswith("mood_"):
        mood = data[5:]
        opts = user_data.get("current_options", PromptOptions())
        user_data["current_options"] = replace(opts, mood=mood)
        await show_settings_menu(query, user_data, f"✅ Настроение: {MOODS.get(mood, mood)}")

    elif data.startswith("vocal_"):
        vocal = data[6:]
        opts = user_data.get("current_options", PromptOptions())
        user_data["current_options"] = replace(opts, vocal=vocal)
        await show_settings_menu(query, user_data, f"✅ Вокал: {VOCAL_TYPES.get(vocal, vocal)}")

    elif data.startswith("tempo_"):
        tempo = int(data[6:])
        opts = user_data.get("current_options", PromptOptions())
        user_data["current_options"] = replace(opts, tempo=tempo)
        await show_settings_menu(query, user_data, f"✅ Темп: {tempo} BPM")

    elif data.startswith("lang_"):
        lang = data[5:]
        opts = user_data.get("current_options", PromptOptions())
        user_data["current_options"] = replace(opts, lang=lang)
        await show_settings_menu(query, user_data, f"✅ Язык: {LANGUAGES.get(lang, lang)}")

    elif data.startswith("instruments_"):
        category = data[12:]
        instruments_list = INSTRUMENTS_CATEGORIES.get(category, [])
        instruments = ", ".join(instruments_list)
        opts = user_data.get("current_options", PromptOptions())
        user_data["current_options"] = replace(opts, instruments=instruments)
        await show_settings_menu(query, user_data, f"✅ Инструменты: {category}")

    # Редактор секций
    elif data == "edit_sections":
        await show_sections_editor(query, user_data)
    elif data.startswith("edit_section_"):
        section_idx = int(data[13:])
        await show_section_edit_menu(query, user_data, section_idx)
    elif data.startswith("delete_section_"):
        section_idx = int(data[15:])
        await delete_section(query, user_data, section_idx)
    elif data == "add_section":
        await show_add_section_menu(query, user_data)
    elif data.startswith("add_section_type_"):
        section_type = data[17:]
        user_data["adding_section_type"] = section_type
        user_data["state"] = UserState.ADDING_SECTION
        await query.edit_message_text(
            f"✏️ Напишите lyrics для section '{section_type}':",
            reply_markup=InlineKeyboardMarkup([[
                InlineKeyboardButton("❌ Отмена", callback_data="edit_sections")
            ]])
        )

    # Обработчики перемещения и дублирования секций
    elif data.startswith("move_section_up_"):
        section_idx = int(data[16:])
        await move_section_up(query, user_data, section_idx)

    elif data.startswith("move_section_down_"):
        section_idx = int(data[18:])
        await move_section_down(query, user_data, section_idx)

    elif data.startswith("duplicate_section_"):
        section_idx = int(data[18:])
        await duplicate_section(query, user_data, section_idx)

    elif data == "generate_prompt":
        if user_data.get("last_text"):
            await show_result_with_options(query, user_data, "")
        else:
            await query.edit_message_text(
                "❌ Сначала отправьте текст песни или добавьте секции."
            )

    elif data == "back_to_start":
        keyboard = [
            [InlineKeyboardButton("🎯 Создать промпт", callback_data="create_prompt")],
            [InlineKeyboardButton("📋 Готовые стили", callback_data="show_presets")],
            [InlineKeyboardButton("❓ Помощь", callback_data="show_help")]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)

        await query.edit_message_text(
            "🎵 Что вы хотите сделать?",
            reply_markup=reply_markup
        )


async def show_settings_menu(query, user_data, message=""):
    """Показывает главное меню настроек"""
    opts = user_data.get("current_options", PromptOptions())

    text = "⚙️ Настройки промпта\n\n"
    if message:
        text += message + "\n\n"

    # Показываем русские названия для интерфейса
    genre_display = GENRES.get(opts.genre, opts.genre) if opts.genre else "❌ не выбран"
    mood_display = MOODS.get(opts.mood, opts.mood) if opts.mood else "❌ не выбрано" 
    vocal_display = VOCAL_TYPES.get(opts.vocal, opts.vocal) if opts.vocal else "❌ не выбран"
    lang_display = LANGUAGES.get(opts.lang, opts.lang) if opts.lang else "❌ не выбран"

    text += f"🎵 Жанр: {genre_display}\n"
    text += f"😊 Настроение: {mood_display}\n"
    text += f"🎤 Вокал: {vocal_display}\n" 
    text += f"⚡ Темп: {opts.tempo or '❌ не выбран'} BPM\n"
    text += f"🌍 Язык: {lang_display}\n"
    text += f"🎼 Инструменты: {opts.instruments or '❌ не выбраны'}\n"
    text += f"🏷️ Название: {opts.title or '❌ не задано'}\n"

    keyboard = [
        [InlineKeyboardButton("🎵 Жанр", callback_data="set_genre"),
         InlineKeyboardButton("😊 Настроение", callback_data="set_mood")],
        [InlineKeyboardButton("🎤 Вокал", callback_data="set_vocal"),
         InlineKeyboardButton("⚡ Темп", callback_data="set_tempo")],
        [InlineKeyboardButton("🌍 Язык", callback_data="set_language"),
         InlineKeyboardButton("🎼 Инструменты", callback_data="set_instruments")],
        [InlineKeyboardButton("🏷️ Название", callback_data="set_title")],
        [InlineKeyboardButton("📝 Редактор секций", callback_data="edit_sections")],
        [InlineKeyboardButton("🚀 Создать промпт", callback_data="generate_prompt")],
        [InlineKeyboardButton("🔙 Назад", callback_data="back_to_start")]
    ]

    reply_markup = InlineKeyboardMarkup(keyboard)
    await query.edit_message_text(text, reply_markup=reply_markup)


async def show_genre_menu(query, user_data):
    """Показывает меню выбора жанра"""
    keyboard = []

    # Группируем по 2 жанра в строке
    genre_items = list(GENRES.items())
    for i in range(0, len(genre_items), 2):
        row = []
        for j in range(2):
            if i + j < len(genre_items):
                genre_code, genre_name = genre_items[i + j]
                row.append(InlineKeyboardButton(genre_name, callback_data=f"genre_{genre_code}"))
        keyboard.append(row)

    keyboard.append([InlineKeyboardButton("🔙 Назад", callback_data="edit_settings")])
    reply_markup = InlineKeyboardMarkup(keyboard)

    await query.edit_message_text("🎵 Выберите жанр:", reply_markup=reply_markup)


async def show_mood_menu(query, user_data):
    """Показывает меню выбора настроения"""
    keyboard = []

    mood_items = list(MOODS.items())
    for i in range(0, len(mood_items), 2):
        row = []
        for j in range(2):
            if i + j < len(mood_items):
                mood_code, mood_name = mood_items[i + j]
                row.append(InlineKeyboardButton(mood_name, callback_data=f"mood_{mood_code}"))
        keyboard.append(row)

    keyboard.append([InlineKeyboardButton("🔙 Назад", callback_data="edit_settings")])
    reply_markup = InlineKeyboardMarkup(keyboard)

    await query.edit_message_text("😊 Выберите настроение:", reply_markup=reply_markup)


async def show_vocal_menu(query, user_data):
    """Показывает меню выбора типа вокала"""
    keyboard = []

    vocal_items = list(VOCAL_TYPES.items())
    for i in range(0, len(vocal_items), 2):
        row = []
        for j in range(2):
            if i + j < len(vocal_items):
                vocal_code, vocal_name = vocal_items[i + j]
                row.append(InlineKeyboardButton(vocal_name, callback_data=f"vocal_{vocal_code}"))
        keyboard.append(row)

    keyboard.append([InlineKeyboardButton("🔙 Назад", callback_data="edit_settings")])
    reply_markup = InlineKeyboardMarkup(keyboard)

    await query.edit_message_text("🎤 Выберите тип вокала:", reply_markup=reply_markup)


async def show_tempo_menu(query, user_data):
    """Показывает меню выбора темпа"""
    keyboard = []

    for tempo_desc, tempo_value in TEMPOS.items():
        keyboard.append([InlineKeyboardButton(tempo_desc, callback_data=f"tempo_{tempo_value}")])

    keyboard.append([InlineKeyboardButton("🔙 Назад", callback_data="edit_settings")])
    reply_markup = InlineKeyboardMarkup(keyboard)

    await query.edit_message_text("⚡ Выберите темп:", reply_markup=reply_markup)


async def show_language_menu(query, user_data):
    """Показывает меню выбора языка"""
    keyboard = []

    lang_items = list(LANGUAGES.items())
    for i in range(0, len(lang_items), 2):
        row = []
        for j in range(2):
            if i + j < len(lang_items):
                lang_code, lang_name = lang_items[i + j]
                row.append(InlineKeyboardButton(lang_name, callback_data=f"lang_{lang_code}"))
        keyboard.append(row)

    keyboard.append([InlineKeyboardButton("🔙 Назад", callback_data="edit_settings")])
    reply_markup = InlineKeyboardMarkup(keyboard)

    await query.edit_message_text("🌍 Выберите язык:", reply_markup=reply_markup)


async def show_instruments_menu(query, user_data):
    """Показывает меню выбора инструментов по категориям"""
    keyboard = []

    for category in INSTRUMENTS_CATEGORIES.keys():
        keyboard.append([InlineKeyboardButton(f"🎼 {category}", callback_data=f"instruments_{category}")])

    keyboard.append([InlineKeyboardButton("🔙 Назад", callback_data="edit_settings")])
    reply_markup = InlineKeyboardMarkup(keyboard)

    await query.edit_message_text("🎼 Выберите категорию инструментов:", reply_markup=reply_markup)


async def show_result_with_options(query, user_data, prefix_message=""):
    """Показывает результат с опциями дальнейших действий"""
    opts = user_data.get("current_options", PromptOptions())
    text = user_data.get("last_text", "")

    if user_data.get("edited_sections"):
        # Используем отредактированные секции
        sections = user_data["edited_sections"]
    else:
        # Парсим текст автоматически
        sections = parse_sections(text)

    formatter = PromptFormatterService()
    formatted = formatter.format(opts, sections)

    # Telegram лимит: до ~4096, оставим запас
    MAX_LEN = 3500
    if len(formatted) > MAX_LEN:
        formatted = formatted[:MAX_LEN - 1] + "…"

    result_text = ""
    if prefix_message:
        result_text += prefix_message + "\n\n"
    result_text += formatted

    keyboard = [
        [InlineKeyboardButton("⚙️ Настройки", callback_data="edit_settings"),
         InlineKeyboardButton("📝 Секции", callback_data="edit_sections")],
        [InlineKeyboardButton("🎯 Новый промпт", callback_data="create_prompt")],
        [InlineKeyboardButton("🏠 Главная", callback_data="back_to_start")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)

    await query.edit_message_text(result_text, reply_markup=reply_markup)


async def show_sections_editor(query, user_data):
    """Показывает редактор секций"""
    text = user_data.get("last_text", "")

    if user_data.get("edited_sections"):
        sections = user_data["edited_sections"]
    else:
        sections = parse_sections(text)
        user_data["edited_sections"] = sections

    editor_text = "📝 Редактор секций\n\n"

    if not sections:
        editor_text += "❌ Нет секций для редактирования."
    else:
        for i, (section_name, section_text) in enumerate(sections):
            preview = section_text[:30] + "..." if len(section_text) > 30 else section_text
            editor_text += f"{i+1}. {section_name}: {preview}\n"

    keyboard = []

    # Кнопки для редактирования существующих секций
    for i in range(len(sections)):
        section_name = sections[i][0]
        keyboard.append([
            InlineKeyboardButton(f"✏️ {section_name}", callback_data=f"edit_section_{i}"),
            InlineKeyboardButton("🗑️", callback_data=f"delete_section_{i}")
        ])

    keyboard.append([InlineKeyboardButton("➕ Добавить секцию", callback_data="add_section")])
    keyboard.append([InlineKeyboardButton("🚀 Создать промпт", callback_data="generate_prompt")])
    keyboard.append([InlineKeyboardButton("🔙 Назад", callback_data="edit_settings")])

    reply_markup = InlineKeyboardMarkup(keyboard)
    await query.edit_message_text(editor_text, reply_markup=reply_markup)


async def show_add_section_menu(query, user_data):
    """Показывает меню добавления новой секции"""
    keyboard = []

    for section_code, section_name in SECTION_TYPES:
        keyboard.append([InlineKeyboardButton(section_name, callback_data=f"add_section_type_{section_code}")])

    keyboard.append([InlineKeyboardButton("🔙 Назад", callback_data="edit_sections")])
    reply_markup = InlineKeyboardMarkup(keyboard)

    await query.edit_message_text("➕ Выберите тип новой секции:", reply_markup=reply_markup)


async def delete_section(query, user_data, section_idx):
    """Удаляет секцию"""
    sections = user_data.get("edited_sections", [])

    if 0 <= section_idx < len(sections):
        deleted_section = sections.pop(section_idx)
        user_data["edited_sections"] = sections
        await show_sections_editor(query, user_data)
    else:
        await query.answer("Ошибка: секция не найдена", show_alert=True)


def main() -> None:
    log.info("Starting Suno Formatter Bot...")

    try:
        cfg = load_config()
        log.info(f"Config loaded: token={'***' if cfg.token else 'NOT SET'}, allowed_users={cfg.allowed_users}")

        if not cfg.token:
            log.error("TELEGRAM_TOKEN не задан. Создайте .env и укажите токен.")
            raise SystemExit(1)

        app = Application.builder().token(cfg.token).build()
        # Передаем конфиг в bot_data
        app.bot_data["config"] = cfg
        log.debug("Application created and config stored")

        # Регистрируем обработчики
        handlers = [
            ("start", start),
            ("help", help_cmd),
            ("whoami", whoami),
            ("presets", presets_cmd),
            ("format", format_cmd),
            ("create", create_prompt_cmd),
        ]

        for cmd, handler in handlers:
            app.add_handler(CommandHandler(cmd, handler))
            log.debug(f"Registered command handler: /{cmd}")

        app.add_handler(CallbackQueryHandler(handle_callback))
        log.debug("Registered callback handler")

        app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text_message))
        log.debug("Registered text message handler")

        log.info("Бот запущен. Ожидаю сообщения...")
        app.run_polling(allowed_updates=None, stop_signals=None)

    except Exception as e:
        log.error(f"Fatal error in main: {e}")
        raise


if __name__ == "__main__":
    main()
