import re
import shlex
from dataclasses import replace
from typing import Dict, List, Optional, Tuple

from domain.value_objects.prompt_options import PromptOptions


Label = Tuple[str, str]  # (section_name, section_text)


LABEL_ALIASES = {
    # EN
    "verse": "Verse",
    "chorus": "Chorus",
    "bridge": "Bridge",
    "intro": "Intro",
    "outro": "Outro",
    "hook": "Chorus",
    "pre-chorus": "Pre-Chorus",
    "post-chorus": "Post-Chorus",
    # RU
    "куплет": "Verse",
    "припев": "Chorus",
    "бридж": "Bridge",
    "интро": "Intro",
    "аутро": "Outro",
    "проигрыш": "Bridge",
    "предприпев": "Pre-Chorus",
    "постприпев": "Post-Chorus",
}


LABEL_RE = re.compile(
    r"^\s*([A-Za-zА-Яа-я\- ]+)\s*(\d{1,2})?\s*:\s*$",
    flags=re.IGNORECASE,
)


def _normalize_label(raw: str, num: Optional[str]) -> str:
    key = raw.strip().lower().replace("ё", "е")
    key = re.sub(r"\s+", " ", key)
    key = key.replace(" pre ", "pre-").replace(" post ", "post-")
    key = key.strip()
    base = LABEL_ALIASES.get(key, raw.strip().title())
    if base in ("Verse", "Bridge") and num:
        return f"{base} {num}"
    if base == "Chorus" and num:
        # Обычно припев/Chorus без номера, но сохраним если дан
        return f"{base} {num}"
    return base


def parse_flags_and_text(raw: str) -> Tuple[PromptOptions, str]:
    """
    Разбирает строку после команды /format на флаги и возвращает (opции, оставшийся текст).
    Поддерживает:
      -p/--preset, -g/--genre, -m/--mood, -t/--tempo, -l/--lang, -s/--style,
      --vocal, --instruments, --title
    Значения можно брать в кавычки.
    """
    s = (raw or "").strip()
    # Уберем саму команду, если она вдруг осталась
    if s.startswith("/format"):
        parts = s.split(maxsplit=1)
        s = parts[1] if len(parts) > 1 else ""
"""
Парсер для обработки флагов и секций текста
"""

import re
from typing import List, Tuple, Dict, Any
from dataclasses import replace

from domain.value_objects.prompt_options import PromptOptions


def parse_flags_and_text(text: str) -> Tuple[PromptOptions, str]:
    """Парсит флаги из текста и возвращает опции и оставшийся текст"""

    # Простой парсер флагов
    options = PromptOptions()
    remaining_text = text

    # Regex для поиска флагов
    flag_patterns = [
        (r'-p\s+(\w+)|--preset\s+(\w+)', 'preset'),
        (r'-g\s+"([^"]+)"|--genre\s+"([^"]+)"|-g\s+(\S+)|--genre\s+(\S+)', 'genre'),
        (r'-m\s+"([^"]+)"|--mood\s+"([^"]+)"|-m\s+(\S+)|--mood\s+(\S+)', 'mood'),
        (r'-t\s+(\d+)|--tempo\s+(\d+)', 'tempo'),
        (r'-l\s+(\w+)|--lang\s+(\w+)', 'lang'),
        (r'--vocal\s+"([^"]+)"|--vocal\s+(\S+)', 'vocal'),
        (r'--title\s+"([^"]+)"|--title\s+(\S+)', 'title'),
        (r'--instruments\s+"([^"]+)"|--instruments\s+(\S+)', 'instruments'),
    ]

    for pattern, field in flag_patterns:
        match = re.search(pattern, remaining_text)
        if match:
            # Берем первое непустое значение из групп
            value = next((g for g in match.groups() if g), None)
            if value:
                if field == 'tempo':
                    setattr(options, field, int(value))
                else:
                    setattr(options, field, value)
                # Удаляем найденный флаг из текста
                remaining_text = re.sub(pattern, '', remaining_text).strip()

    return options, remaining_text


def parse_sections(text: str) -> List[Tuple[str, str]]:
    """Парсит секции из текста"""
    if not text or not text.strip():
        return []

    sections = []

    # Словарь для перевода русских меток
    ru_labels = {
        'куплет': 'Verse',
        'припев': 'Chorus', 
        'бридж': 'Bridge',
        'вступление': 'Intro',
        'концовка': 'Outro',
        'хук': 'Hook'
    }

    try:
        # Ищем размеченные секции (verse:, chorus: и т.д.)
        # Улучшенный regex pattern
        pattern = r'^(verse|chorus|bridge|intro|outro|hook|куплет|припев|бридж|вступление|концовка|хук)(\s*\d+)?\s*:\s*(.+?)(?=^\w+\s*\d*\s*:|$)'
        matches = re.finditer(pattern, text, re.MULTILINE | re.IGNORECASE | re.DOTALL)

        found_sections = []
        for match in matches:
            try:
                label = match.group(1).lower()
                number = match.group(2)
                content = match.group(3).strip()

                if not content:  # Пропускаем пустые секции
                    continue

                # Переводим русские метки
                section_name = ru_labels.get(label, label.capitalize())

                # Добавляем номер если есть
                if number and number.strip():
                    section_name += number.strip()
                elif section_name == 'Verse':
                    # Автонумерация куплетов
                    verse_count = len([s for s in found_sections if s[0].startswith('Verse')]) + 1
                    section_name = f"Verse {verse_count}"

                found_sections.append((section_name, content))
            except (IndexError, AttributeError):
                continue

        if found_sections:
            return found_sections

    except re.error:
        pass  # Fallback к эвристическому разбору

    # Если разметки нет, делим по абзацам эвристически
    try:
        paragraphs = [p.strip() for p in text.split('\n\n') if p.strip()]

        if not paragraphs:
            paragraphs = [text.strip()]

        # Эвристическое распределение
        if len(paragraphs) == 1:
            sections.append(('Verse 1', paragraphs[0]))
        elif len(paragraphs) == 2:
            sections.append(('Verse 1', paragraphs[0]))
            sections.append(('Chorus', paragraphs[1]))
        elif len(paragraphs) == 3:
            sections.append(('Verse 1', paragraphs[0]))
            sections.append(('Chorus', paragraphs[1]))
            sections.append(('Verse 2', paragraphs[2]))
        else:
            # Более сложная структура
            sections.append(('Verse 1', paragraphs[0]))
            sections.append(('Chorus', paragraphs[1]))
            for i, para in enumerate(paragraphs[2:], start=2):
                if i == len(paragraphs) - 1 and len(paragraphs) > 3:
                    sections.append(('Bridge', para))
                else:
                    sections.append((f'Verse {i}', para))

    except Exception:
        # В крайнем случае возвращаем весь текст как один куплет
        sections.append(('Verse 1', text.strip()))

    return sections


def apply_preset(base_options: PromptOptions, preset: Dict[str, Any]) -> PromptOptions:
    """Применяет пресет к базовым опциям"""
    kwargs = {}

    # Применяем только непустые значения из пресета
    for key, value in preset.items():
        if key != 'description' and value:
            # Не перезаписываем уже установленные пользователем значения
            current_value = getattr(base_options, key, None)
            if not current_value:
                kwargs[key] = value

    return replace(base_options, **kwargs)
    tokens = shlex.split(s)
    opts = PromptOptions()
    i = 0
    while i < len(tokens):
        t = tokens[i]
        def val() -> str:
            nonlocal i
            if i + 1 < len(tokens):
                i += 1
                return tokens[i]
            return ""
        if t in ("-p", "--preset"):
            opts = replace(opts, preset=val())
        elif t in ("-g", "--genre"):
            opts = replace(opts, genre=val())
        elif t in ("-m", "--mood"):
            opts = replace(opts, mood=val())
        elif t in ("-t", "--tempo"):
            v = val()
            try:
                tempo = int(v)
            except ValueError:
                tempo = None
            opts = replace(opts, tempo=tempo)
        elif t in ("-l", "--lang", "--language"):
            opts = replace(opts, lang=val())
        elif t in ("-s", "--style"):
            opts = replace(opts, style=val())
        elif t == "--vocal":
            opts = replace(opts, vocal=val())
        elif t == "--instruments":
            opts = replace(opts, instruments=val())
        elif t == "--title":
            opts = replace(opts, title=val())
        else:
            # Остальное считаем текстом идей/лирники
            break
        i += 1

    remaining = " ".join(tokens[i:]).strip()
    return opts, remaining


def parse_sections(text: str) -> List[Label]:
    """
    Извлекает секции. Если находит label-подписи (verse:, chorus:, bridge: / куплет:, припев:, бридж:),
    группирует по ним. Иначе использует эвристику: абзацы → Verse 1 / Chorus / Verse 2 / Bridge / ...
    """
    text = (text or "").replace("\r\n", "\n").strip("\n")
    if not text:
        return [("Verse 1", "...")]

    lines = text.split("\n")
    sections: List[Label] = []
    current_name: Optional[str] = None
    buf: List[str] = []
    found_any_labels = False

    def flush():
        nonlocal buf, current_name
        if current_name is None:
            return
        content = "\n".join(buf).strip("\n")
        sections.append((current_name, content))
        buf = []

    for line in lines:
        m = LABEL_RE.match(line)
        if m:
            found_any_labels = True
            # Сбрасываем предыдущую секцию
            flush()
            raw_label = m.group(1)
            num = m.group(2)
            current_name = _normalize_label(raw_label, num)
            buf = []
        else:
            if current_name is None:
                # Пока нет явной секции — буферим в первую
                current_name = "Verse 1"
            buf.append(line)

    flush()

    if found_any_labels:
        # Удалим пустые секции, если такие появились
        sections = [(n, t) for (n, t) in sections if t.strip()]
        if not sections:
            sections = [("Verse 1", "...")]
        return sections

    # Эвристика по абзацам
    paragraphs = [p.strip("\n") for p in re.split(r"\n\s*\n", text) if p.strip()]
    if not paragraphs:
        return [("Verse 1", "...")]

    names_cycle = ["Verse 1", "Chorus", "Verse 2", "Bridge", "Outro"]
    sections = []
    for idx, para in enumerate(paragraphs):
        name = names_cycle[idx] if idx < len(names_cycle) else f"Verse {idx + 1}"
        sections.append((name, para))
    return sections


def apply_preset(options: PromptOptions, preset_data: Dict[str, object]) -> PromptOptions:
    """
    Применяет значения пресета к опциям, не перезаписывая уже заданные флагами.
    preset_data может содержать genre, mood, tempo, lang, style, vocal, instruments, title.
    """
    merged = options
    for key, value in preset_data.items():
        if key == "description":
            continue
        # если поле пусто — подставляем
        if getattr(merged, key, None) in (None, "", 0):
            merged = replace(merged, **{key: value})
    return merged
