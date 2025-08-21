from typing import Iterable, List, Tuple

from domain.value_objects.prompt_options import PromptOptions


class PromptFormatterService:
    def build_tag_line(self, options: PromptOptions) -> str:
        parts: List[str] = []
        if options.genre:
            parts.append(f"[Genre: {options.genre}]")
        if options.mood:
            parts.append(f"[Mood: {options.mood}]")
        if options.tempo is not None:
            parts.append(f"[BPM: {options.tempo}]")
        if options.lang:
            parts.append(f"[Language: {options.lang}]")
        if options.style:
            parts.append(f"[Style: {options.style}]")
        if options.vocal:
            parts.append(f"[Vocal: {options.vocal}]")
        if options.instruments:
            parts.append(f"[Instruments: {options.instruments}]")
        return " ".join(parts)

    def format(self, options: PromptOptions, sections: Iterable[Tuple[str, str]]) -> str:
        tag_line = self.build_tag_line(options)
        out_lines: List[str] = []
        if tag_line:
            out_lines.append(tag_line)
            out_lines.append("")

        if options.title:
            out_lines.append(f"Title: {options.title}")
            out_lines.append("")

        for name, text in sections:
            header = f"{name.strip()}:"
            out_lines.append(header)
            # Нормализуем переносы строк в тексте секции
            text = (text or "").strip("\n")
            out_lines.append(text if text else "...")
            out_lines.append("")

        # Удаляем последний пустой перенос
        while out_lines and out_lines[-1] == "":
            out_lines.pop()

        return "\n".join(out_lines)
"""
Сервис для форматирования промптов Suno
"""

from typing import List, Tuple
from domain.value_objects.prompt_options import PromptOptions


class PromptFormatterService:
    """Сервис для генерации промптов в формате Suno"""

    def format(self, options: PromptOptions, sections: List[Tuple[str, str]]) -> str:
        """Форматирует опции и секции в готовый промпт для Suno"""
        import logging
        log = logging.getLogger(__name__)

        log.debug(f"Formatting prompt with {len(sections)} sections")
        log.debug(f"Options: genre={getattr(options, 'genre', None)}, mood={getattr(options, 'mood', None)}")

        try:
            lines = []

            # Первая строка - теги стиля
            style_tags = options.to_tags() if options else ""
            log.debug(f"Style tags: '{style_tags}'")

            if style_tags:
                lines.append(style_tags)
                lines.append("")  # Пустая строка после тегов

            # Секции с текстом
            if sections:
                for section_name, section_text in sections:
                    if section_name and section_text:
                        lines.append(f"[{section_name}]")
                        lines.append(section_text.strip())
                        lines.append("")  # Пустая строка между секциями

            # Если секций нет, добавляем базовую структуру
            if not sections:
                if style_tags:
                    lines.append("[Verse 1]")
                    lines.append("(Add your lyrics here)")
                    lines.append("")
                    lines.append("[Chorus]") 
                    lines.append("(Add your chorus here)")
                    lines.append("")
                else:
                    # Минимальный промпт без тегов
                    return "pop, uplifting, 120bpm\n\n[Verse 1]\n(Add your lyrics here)\n\n[Chorus]\n(Add your chorus here)"

            result = "\n".join(lines).strip()

            # Если результат пустой, возвращаем минимальный промпт
            if not result:
                return "pop, uplifting, 120bpm\n\n[Verse 1]\n(Add your lyrics here)\n\n[Chorus]\n(Add your chorus here)"

            return result

        except Exception:
            # В случае любой ошибки возвращаем базовый промпт
            return "pop, uplifting, 120bpm\n\n[Verse 1]\n(Add your lyrics here)\n\n[Chorus]\n(Add your chorus here)"