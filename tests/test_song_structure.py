import unittest
from domain.value_objects.song_structure import SongStructure, SongSection


class TestSongStructure(unittest.TestCase):
    """Тесты для структуры песен"""

    def test_song_section_basic(self):
        """Тест базовой секции"""
        section = SongSection("Verse", "This is verse text")

        self.assertEqual(section.section_type, "Verse")
        self.assertEqual(section.content, "This is verse text")
        self.assertEqual(section.get_formatted_header(), "[Verse]")

    def test_song_section_with_number(self):
        """Тест секции с номером"""
        section = SongSection("Verse", "Text", number=1)

        self.assertEqual(section.get_formatted_header(), "[Verse 1]")

    def test_song_section_with_description(self):
        """Тест секции с описанием"""
        section = SongSection("Intro", "Text", description="slow, atmospheric")

        self.assertEqual(section.get_formatted_header(), "[Intro - slow, atmospheric]")

    def test_song_section_full(self):
        """Тест полной секции со всеми параметрами"""
        section = SongSection("Verse", "Text", description="aggressive", number=2)

        self.assertEqual(section.get_formatted_header(), "[Verse 2 - aggressive]")

    def test_song_structure_empty(self):
        """Тест пустой структуры песни"""
        song = SongStructure()

        self.assertEqual(len(song.sections), 0)
        self.assertEqual(len(song.style_tags), 0)
        self.assertEqual(song.get_suno_prompt(), "")

    def test_song_structure_with_tags(self):
        """Тест структуры с тегами стиля"""
        song = SongStructure(
            style_tags=["hip-hop", "dark trap", "heavy 808s"],
            bpm="140"
        )

        prompt = song.get_suno_prompt()
        self.assertIn("hip-hop, dark trap, heavy 808s, 140bpm", prompt)

    def test_song_structure_with_sections(self):
        """Тест структуры с секциями"""
        song = SongStructure()
        song.add_section("Intro", "Intro text", "atmospheric")
        song.add_section("Verse", "Verse text")
        song.add_section("Chorus", "Chorus text")

        prompt = song.get_suno_prompt()

        self.assertIn("[Intro - atmospheric]", prompt)
        self.assertIn("[Verse 1]", prompt)
        self.assertIn("[Chorus]", prompt)
        self.assertIn("Intro text", prompt)
        self.assertIn("Verse text", prompt)
        self.assertIn("Chorus text", prompt)

    def test_song_structure_full_prompt(self):
        """Тест полного промпта"""
        song = SongStructure(
            title="My Song",
            style_tags=["pop", "uplifting"],
            bpm="120"
        )
        song.add_section("Verse", "Walking down the street")
        song.add_section("Chorus", "I'm alive and free")

        prompt = song.get_suno_prompt()
        expected_parts = [
            "pop, uplifting, 120bpm",
            "[Verse 1]",
            "Walking down the street",
            "[Chorus]", 
            "I'm alive and free"
        ]

        for part in expected_parts:
            self.assertIn(part, prompt)

    def test_add_multiple_verses(self):
        """Тест добавления нескольких куплетов"""
        song = SongStructure()
        song.add_section("Verse", "First verse")
        song.add_section("Verse", "Second verse")
        song.add_section("Verse", "Third verse")

        self.assertEqual(song.sections[0].number, 1)
        self.assertEqual(song.sections[1].number, 2)
        self.assertEqual(song.sections[2].number, 3)

    def test_remove_section(self):
        """Тест удаления секции"""
        song = SongStructure()
        song.add_section("Verse", "Text 1")
        song.add_section("Chorus", "Text 2")
        song.add_section("Bridge", "Text 3")

        song.remove_section(1)  # Удаляем Chorus

        self.assertEqual(len(song.sections), 2)
        self.assertEqual(song.sections[0].section_type, "Verse")
        self.assertEqual(song.sections[1].section_type, "Bridge")

    def test_move_section(self):
        """Тест перестановки секций"""
        song = SongStructure()
        song.add_section("Verse", "Verse")
        song.add_section("Chorus", "Chorus")  
        song.add_section("Bridge", "Bridge")

        song.move_section(2, 0)  # Перемещаем Bridge в начало

        self.assertEqual(song.sections[0].section_type, "Bridge")
        self.assertEqual(song.sections[1].section_type, "Verse")
        self.assertEqual(song.sections[2].section_type, "Chorus")


if __name__ == '__main__':
    unittest.main()
