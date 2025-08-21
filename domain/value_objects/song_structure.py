from dataclasses import dataclass, field
from typing import List, Optional, Dict, Any


@dataclass
class SongSection:
    """Секция песни"""
    section_type: str  # Intro, Verse, Chorus, etc.
    content: str  # Текст секции
    description: Optional[str] = None  # Описание инструментовки для [Intro - description]
    number: Optional[int] = None  # Номер секции (Verse 1, Verse 2)

    def get_formatted_header(self) -> str:
        """Возвращает отформатированный заголовок для Suno"""
        header = f"[{self.section_type}"

        if self.number:
            header += f" {self.number}"

        if self.description:
            header += f" - {self.description}"

        header += "]"
        return header


@dataclass 
class SongStructure:
    """Полная структура песни"""
    title: Optional[str] = None
    style_tags: List[str] = field(default_factory=list)  # Теги стиля для первой строки
    sections: List[SongSection] = field(default_factory=list)  # Секции песни
    bpm: Optional[str] = None  # Темп
    key: Optional[str] = None  # Тональность

    def get_suno_prompt(self) -> str:
        """Генерирует финальный промпт для Suno"""
        lines = []

        # Первая строка - теги стиля
        if self.style_tags:
            style_line = ", ".join(self.style_tags)
            if self.bpm:
                style_line += f", {self.bpm}bpm"
            lines.append(style_line)
            lines.append("")  # Пустая строка

        # Секции
        for section in self.sections:
            lines.append(section.get_formatted_header())
            if section.content.strip():
                lines.append(section.content)
            lines.append("")  # Пустая строка между секциями

        return "\n".join(lines).strip()

    def add_section(self, section_type: str, content: str = "", description: Optional[str] = None):
        """Добавляет новую секцию"""
        # Автоматически проставляем номера для Verse и других
        number = None
        if section_type in ["Verse", "Chorus"]:
            existing_count = len([s for s in self.sections if s.section_type == section_type])
            if existing_count > 0 or section_type == "Verse":
                number = existing_count + 1

        section = SongSection(
            section_type=section_type,
            content=content,
            description=description,
            number=number
        )
        self.sections.append(section)

    def remove_section(self, index: int) -> bool:
        """Удаляет секцию по индексу"""
        if 0 <= index < len(self.sections):
            self.sections.pop(index)
            return True
        return False

    def move_section(self, from_index: int, to_index: int) -> bool:
        """Перемещает секцию"""
        if (0 <= from_index < len(self.sections) and 
            0 <= to_index < len(self.sections)):
            section = self.sections.pop(from_index)
            self.sections.insert(to_index, section)
            return True
        return False
