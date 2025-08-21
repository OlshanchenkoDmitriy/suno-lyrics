import unittest
from application.formatting.parser import parse_flags_and_text, parse_sections, apply_preset
from domain.value_objects.prompt_options import PromptOptions


class TestParsing(unittest.TestCase):
    """Тесты для парсинга флагов и секций"""

    def test_parse_flags_basic(self):
        """Тест базового парсинга флагов"""
        text = "-p pop_radio -g Pop -m Uplifting -t 120"
        options, remaining = parse_flags_and_text(text)

        self.assertEqual(options.preset, "pop_radio")
        self.assertEqual(options.genre, "Pop")
        self.assertEqual(options.mood, "Uplifting")
        self.assertEqual(options.tempo, 120)
        self.assertEqual(remaining, "")

    def test_parse_flags_with_quotes(self):
        """Тест парсинга флагов с кавычками"""
        text = '--genre "Indie Pop" --vocal "Auto-tuned" --title "My Song"'
        options, remaining = parse_flags_and_text(text)

        self.assertEqual(options.genre, "Indie Pop")
        self.assertEqual(options.vocal, "Auto-tuned")
        self.assertEqual(options.title, "My Song")

    def test_parse_flags_with_remaining_text(self):
        """Тест парсинга с оставшимся текстом"""
        text = "-g Hip-Hop verse: This is my verse\nchorus: This is chorus"
        options, remaining = parse_flags_and_text(text)

        self.assertEqual(options.genre, "Hip-Hop")
        self.assertTrue("verse:" in remaining)
        self.assertTrue("chorus:" in remaining)

    def test_parse_sections_labeled(self):
        """Тест парсинга размеченных секций"""
        text = """verse: Walking down the street
chorus: I'm alive and free
bridge: Everything changes now"""

        sections = parse_sections(text)

        self.assertEqual(len(sections), 3)
        self.assertEqual(sections[0][0], "Verse")
        self.assertEqual(sections[1][0], "Chorus")
        self.assertEqual(sections[2][0], "Bridge")

    def test_parse_sections_numbered(self):
        """Тест парсинга пронумерованных секций"""
        text = """verse 1: First verse text
chorus: Main chorus
verse 2: Second verse text"""

        sections = parse_sections(text)

        self.assertEqual(sections[0][0], "Verse 1")
        self.assertEqual(sections[1][0], "Chorus")
        self.assertEqual(sections[2][0], "Verse 2")

    def test_parse_sections_russian(self):
        """Тест парсинга русских меток"""
        text = """куплет: Текст куплета
припев: Текст припева
бридж: Текст бриджа"""

        sections = parse_sections(text)

        self.assertEqual(sections[0][0], "Verse")
        self.assertEqual(sections[1][0], "Chorus") 
        self.assertEqual(sections[2][0], "Bridge")

    def test_parse_sections_heuristic(self):
        """Тест эвристического разбора без меток"""
        text = """This is first paragraph

This is second paragraph

This is third paragraph"""

        sections = parse_sections(text)

        self.assertEqual(len(sections), 3)
        self.assertEqual(sections[0][0], "Verse 1")
        self.assertEqual(sections[1][0], "Chorus")
        self.assertEqual(sections[2][0], "Verse 2")

    def test_apply_preset(self):
        """Тест применения пресета"""
        options = PromptOptions(genre="Rock")  # Уже есть жанр
        preset_data = {
            "genre": "Pop",  # Не должен перезаписаться
            "mood": "Uplifting",  # Должен добавиться
            "tempo": 120
        }

        result = apply_preset(options, preset_data)

        self.assertEqual(result.genre, "Rock")  # Остался прежний
        self.assertEqual(result.mood, "Uplifting")  # Добавился из пресета
        self.assertEqual(result.tempo, 120)


if __name__ == '__main__':
    unittest.main()
