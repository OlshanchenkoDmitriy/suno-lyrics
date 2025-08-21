# Telegram Suno Formatter Bot (MVP)

Badges
- Python: 3.9+
- Library: python-telegram-bot 21+

Purpose
- Formats your idea/lyrics into a Suno v4.5+ Custom Mode prompt.
- Outputs a structured block with a first-line tag strip and sections (Verse/Chorus/etc.).

Commands
- `/start`: intro and access check.
- `/help`: usage in Russian with examples.
- `/whoami`: prints your Telegram user_id.
- `/presets`: lists available presets.
- `/format`: formats text into a Suno-ready prompt with optional flags.
# Docker Compose Version Checker

Простой Python проект для проверки версии Docker Compose.

## Описание

Этот проект содержит утилиту для проверки установленной версии Docker Compose в системе.

## Установка

1. Клонируйте репозиторий:
Quick Start (.env)
1) Create a bot in Telegram via @BotFather and get a NEW token (revoke old if leaked).
2) Copy `.env.example` → `.env` and fill:
   - `TELEGRAM_TOKEN=123:ABC...`
   - Optionally: `ALLOWED_USERS=123456789,987654321`
3) Create venv and install deps (Windows PowerShell):
   - `py -m venv .venv`
   - `. .venv\Scripts\Activate.ps1`
   - `python -m pip install -r requirements.txt`
4) Run: `python bot.py`
5) DM your bot `/whoami` to get your id. Add it to `ALLOWED_USERS` if you want private access, then restart.

Flags for /format
- `-p, --preset <name>` — choose a preset (see /presets).
- `-g, --genre <text>` — genre, e.g., Pop, EDM.
- `-m, --mood <text>` — mood, e.g., Uplifting, Chill.
- `-t, --tempo <bpm>` — tempo (BPM), e.g., 120.
- `-l, --lang <code>` — language: `en`, `ru`, etc.
- `-s, --style <text>` — style descriptor, e.g., "Radio-ready dance pop".
- `--vocal <text>` — vocal type, e.g., Female, Male, Duet.
- `--instruments <text>` — instrument hints for the tag line.
- `--title <text>` — explicit song title.

Input Text Conventions
- Provide raw idea text or labeled parts like `verse: ...`, `chorus: ...`, `bridge: ...` (RU also: `куплет:`, `припев:`).
- Without labels, paragraphs map heuristically to Verse/Chorus/Verse.

Output Example
