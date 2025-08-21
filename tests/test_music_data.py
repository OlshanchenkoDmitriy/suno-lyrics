import unittest
from application.music_data import GENRES, MOODS, VOCAL_TYPES, STYLE_TAGS, SECTION_TYPES


class TestMusicData(unittest.TestCase):
    """Тесты для музыкальных данных"""

    def test_genres_structure(self):
        """Тест структуры жанров"""
        self.assertIn("Pop", GENRES)
        self.assertIn("Hip-Hop", GENRES)
        self.assertIn("EDM", GENRES)

        # Проверяем что все значения - строки с эмодзи
        for key, value in GENRES.items():
            self.assertIsInstance(key, str)
            self.assertIsInstance(value, str)
            self.assertTrue(len(value) > len(key))  # Русское название длиннее

    def test_moods_structure(self):
        """Тест структуры настроений"""
        self.assertIn("Uplifting", MOODS)
        self.assertIn("Dark", MOODS)
        self.assertIn("Chill", MOODS)

        for key, value in MOODS.items():
            self.assertIsInstance(key, str)
            self.assertIsInstance(value, str)

    def test_vocal_types_structure(self):
        """Тест структуры типов вокала"""
        self.assertIn("Female", VOCAL_TYPES)
        self.assertIn("Male", VOCAL_TYPES)
        self.assertIn("Auto-tuned", VOCAL_TYPES)

        for key, value in VOCAL_TYPES.items():
            self.assertIsInstance(key, str)
            self.assertIsInstance(value, str)

    def test_style_tags_categories(self):
        """Тест категорий стилевых тегов"""
        expected_categories = ["Жанры", "Стили", "Настроение", "Вокал", "Инструменты", "Эффекты"]

        for category in expected_categories:
            self.assertIn(category, STYLE_TAGS)
            self.assertIsInstance(STYLE_TAGS[category], list)
            self.assertGreater(len(STYLE_TAGS[category]), 0)

    def test_style_tags_content(self):
        """Тест содержимого стилевых тегов"""
        # Проверяем что в жанрах есть основные стили
        genres = STYLE_TAGS["Жанры"]
        self.assertIn("hip-hop", genres)
        self.assertIn("pop", genres)
        self.assertIn("rock", genres)
        self.assertIn("edm", genres)

        # Проверяем инструменты
        instruments = STYLE_TAGS["Инструменты"]
        self.assertIn("808s", instruments)
        self.assertIn("guitar", instruments)
        self.assertIn("piano", instruments)

    def test_section_types_completeness(self):
        """Тест полноты типов секций"""
        section_codes = [code for code, _ in SECTION_TYPES]

        # Основные секции
        essential_sections = ["Intro", "Verse", "Chorus", "Bridge", "Outro"]
        for section in essential_sections:
            self.assertIn(section, section_codes)

        # Дополнительные секции 
        additional_sections = ["Hook", "Break", "Drop", "Solo"]
        for section in additional_sections:
            self.assertIn(section, section_codes)

    def test_section_types_format(self):
        """Тест формата типов секций"""
        for code, name in SECTION_TYPES:
            self.assertIsInstance(code, str)
            self.assertIsInstance(name, str)
            self.assertTrue(name.startswith("🎵") or name.startswith("📝") or 
                           name.startswith("🎤") or name.startswith("🌉") or
                           "🎵" in name or "📝" in name or "🎤" in name)  # Содержит эмодзи


if __name__ == '__main__':
    unittest.main()
