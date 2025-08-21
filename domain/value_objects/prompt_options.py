from dataclasses import dataclass
from typing import Optional
"""
Опции для генерации промпта
"""

from dataclasses import dataclass
from typing import Optional


@dataclass
class PromptOptions:
    """Параметры для создания промпта"""

    # Основные параметры
    preset: Optional[str] = None
    genre: Optional[str] = None
    mood: Optional[str] = None
    tempo: Optional[int] = None
    lang: Optional[str] = None

    # Вокал и инструменты
    vocal: Optional[str] = None
    instruments: Optional[str] = None

    # Метаинформация
    title: Optional[str] = None
    style: Optional[str] = None

    def to_tags(self) -> str:
        """Преобразует опции в строку тегов для Suno"""
        tags = []

        if self.genre:
            tags.append(self.genre.lower())
        if self.mood:
            tags.append(self.mood.lower())
        if self.vocal:
            tags.append(f"{self.vocal.lower()} vocals")
        if self.tempo:
            tags.append(f"{self.tempo}bpm")
        if self.instruments:
            tags.append(self.instruments)
        if self.style:
            tags.append(self.style)

        return ", ".join(tags)

@dataclass(frozen=True)
class PromptOptions:
    preset: Optional[str] = None
    genre: Optional[str] = None
    mood: Optional[str] = None
    tempo: Optional[int] = None  # BPM
    lang: Optional[str] = None
    style: Optional[str] = None
    vocal: Optional[str] = None
    instruments: Optional[str] = None
    title: Optional[str] = None
