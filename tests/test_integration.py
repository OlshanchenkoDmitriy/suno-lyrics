import unittest
from unittest.mock import Mock, AsyncMock
from application.formatting.parser import parse_sections
from domain.value_objects.song_structure import SongStructure
from domain.services.prompt_formatter import PromptFormatterService
from domain.value_objects.prompt_options import PromptOptions


class TestIntegration(unittest.TestCase):
    """Интеграционные тесты основных сценариев"""

    def test_full_workflow_simple(self):
        """Тест полного процесса с простым текстом"""
        # Входной текст
        text = """This is my first verse

This is the chorus, catchy and bright

This is the second verse"""

        # Парсим секции
        sections = parse_sections(text)

        # Создаем опции
        options = PromptOptions(
            genre="Pop",
            mood="Uplifting",
            tempo=120,
            vocal="Female"
        )

        # Форматируем
        formatter = PromptFormatterService()
        result = formatter.format(options, sections)

        # Проверяем результат
        self.assertIn("Pop", result)
        self.assertIn("Uplifting", result)
        self.assertIn("120", result)
        self.assertIn("Female", result)
        self.assertIn("first verse", result)
        self.assertIn("chorus", result)

    def test_full_workflow_labeled(self):
        """Тест с размеченным текстом"""
        text = """verse: Walking down the street, feeling the beat
chorus: I'm alive, I'm free, dancing with glee
bridge: Everything changes when the music plays
outro: Fade away into the night"""

        sections = parse_sections(text)
        options = PromptOptions(genre="Dance", tempo=128)

        formatter = PromptFormatterService()
        result = formatter.format(options, sections)

        # Проверяем что все секции присутствуют
        self.assertIn("Verse", result)
        self.assertIn("Chorus", result)
        self.assertIn("Bridge", result)
        self.assertIn("Outro", result)

    def test_song_structure_workflow(self):
        """Тест работы со структурой песни"""
        song = SongStructure()
        song.style_tags = ["hip-hop", "dark trap", "heavy 808s"]
        song.bpm = "140"

        # Добавляем секции
        song.add_section("Intro", "Beat drops slow", "atmospheric, reverb")
        song.add_section("Verse", "Spitting fire with these rhymes")
        song.add_section("Chorus", "We rise up, never fall down")
        song.add_section("Verse", "Second verse even harder")
        song.add_section("Bridge", "Instrumental break with heavy bass")
        song.add_section("Outro", "Fade out with echoes")

        prompt = song.get_suno_prompt()

        # Проверяем структуру
        self.assertIn("hip-hop, dark trap, heavy 808s, 140bpm", prompt)
        self.assertIn("[Intro - atmospheric, reverb]", prompt)
        self.assertIn("[Verse 1]", prompt)
        self.assertIn("[Chorus]", prompt)
        self.assertIn("[Verse 2]", prompt)
        self.assertIn("[Bridge]", prompt)
        self.assertIn("[Outro]", prompt)

    def test_preset_application_workflow(self):
        """Тест применения пресета"""
        from application.presets import PRESETS
        from application.formatting.parser import apply_preset

        # Берем пресет
        preset = PRESETS["pop_radio"]
        base_options = PromptOptions()

        # Применяем пресет
        options = apply_preset(base_options, preset)

        # Создаем простую песню
        sections = [("Verse", "Simple verse"), ("Chorus", "Catchy chorus")]

        formatter = PromptFormatterService()
        result = formatter.format(options, sections)

        # Проверяем что пресет применился
        self.assertIn(preset["genre"], result)
        self.assertIn(preset["mood"], result)
        self.assertIn(str(preset["tempo"]), result)

    def test_error_handling_empty_content(self):
        """Тест обработки пустого контента"""
        sections = []
        options = PromptOptions()

        formatter = PromptFormatterService()
        result = formatter.format(options, sections)

        # Должен вернуть хотя бы минимальную структуру
        self.assertIsInstance(result, str)
        self.assertGreater(len(result), 0)

    def test_complex_song_structure(self):
        """Тест сложной структуры песни"""
        song = SongStructure(title="Epic Song")

        # Добавляем много секций
        song.style_tags = ["progressive rock", "orchestral", "epic", "powerful vocals"]
        song.bpm = "110"

        song.add_section("Intro", "Orchestral build-up", "strings, timpani, 30 seconds")
        song.add_section("Verse", "Story begins with quiet vocals")
        song.add_section("Pre-Chorus", "Building tension")
        song.add_section("Chorus", "Epic main theme")
        song.add_section("Instrumental", "", "guitar solo, 45 seconds")
        song.add_section("Verse", "Story continues, more intensity")
        song.add_section("Pre-Chorus", "Even more tension")
        song.add_section("Chorus", "Epic main theme returns")
        song.add_section("Bridge", "Quiet breakdown section")
        song.add_section("Chorus", "Final epic chorus")
        song.add_section("Outro", "Orchestral ending", "fade out with strings")

        prompt = song.get_suno_prompt()

        # Проверяем что все секции есть и правильно пронумерованы
        self.assertIn("[Verse 1]", prompt)
        self.assertIn("[Verse 2]", prompt) 
        self.assertIn("[Instrumental", prompt)
        self.assertIn("guitar solo", prompt)
        self.assertIn("progressive rock", prompt)


if __name__ == '__main__':
    unittest.main()
