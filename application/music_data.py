"""
Расширенные данные для музыкальных параметров
"""

GENRES = {
    # Популярные
    "Pop": "🎵 Поп",
    "Rock": "🎸 Рок",
    "Hip-Hop": "🎤 Хип-хоп", 
    "R&B": "🎶 R&B",
    "Electronic": "🎛️ Электроника",
    "Country": "🤠 Кантри",
    "Folk": "🪕 Фолк",
    "Jazz": "🎺 Джаз",
    "Blues": "🎸 Блюз",
    "Classical": "🎼 Классическая",

    # Электронные
    "EDM": "💿 EDM",
    "House": "🏠 Хаус",
    "Techno": "⚡ Техно",
    "Dubstep": "🔥 Дабстеп",
    "Trance": "🌀 Транс",
    "Ambient": "🌙 Эмбиент",
    "Drum & Bass": "🥁 Драм-н-бэйс",

    # Рок и альтернатива
    "Alternative Rock": "🎸 Альтернативный рок",
    "Indie Rock": "🎵 Инди-рок",
    "Punk": "⚡ Панк",
    "Metal": "🤘 Метал",
    "Grunge": "🎸 Гранж",

    # Поп-производные
    "Indie Pop": "🌟 Инди-поп",
    "Synth-pop": "🎹 Синти-поп",
    "Dream Pop": "☁️ Дрим-поп",
    "K-Pop": "🌸 K-Pop",

    # Урбанистические
    "Trap": "🔥 Трэп",
    "Drill": "💥 Дрилл",
    "Afrobeat": "🌍 Афробит",
    "Reggaeton": "💃 Реггетон",
}

MOODS = {
    "Uplifting": "😊 Вдохновляющее",
    "Energetic": "⚡ Энергичное",
    "Chill": "😌 Расслабленное",
    "Romantic": "💕 Романтичное",
    "Melancholic": "😔 Меланхоличное",
    "Dark": "🌑 Мрачное",
    "Dreamy": "☁️ Мечтательное",
    "Aggressive": "🔥 Агрессивное",
    "Nostalgic": "📸 Ностальгическое",
    "Euphoric": "🎉 Эйфоричное",
    "Mysterious": "🔮 Загадочное",
    "Playful": "🎈 Игривое",
    "Emotional": "💭 Эмоциональное",
    "Confident": "💪 Уверенное",
    "Sad": "😢 Грустное",
    "Happy": "😄 Радостное",
    "Intense": "🔥 Интенсивное",
    "Peaceful": "🕊️ Спокойное",
}

VOCAL_TYPES = {
    "Female": "👩 Женский",
    "Male": "👨 Мужской", 
    "Duet": "👥 Дуэт",
    "Choir": "🎭 Хор",
    "Raspy": "🎤 Хриплый",
    "Smooth": "✨ Мягкий",
    "Breathy": "💨 Воздушный",
    "Powerful": "💪 Мощный",
    "Sweet": "🍯 Нежный",
    "Deep": "📢 Глубокий",
    "High": "🎵 Высокий",
    "Auto-tuned": "🤖 С автотюном",
}

TEMPOS = {
    "Очень медленный (60-70 BPM)": 65,
    "Медленный (70-90 BPM)": 80,
    "Умеренный (90-110 BPM)": 100,
    "Средний (110-130 BPM)": 120,
    "Быстрый (130-150 BPM)": 140,
    "Очень быстрый (150+ BPM)": 160,
}

LANGUAGES = {
    "en": "🇺🇸 Английский",
    "ru": "🇷🇺 Русский",
    "es": "🇪🇸 Испанский", 
    "fr": "🇫🇷 Французский",
    "de": "🇩🇪 Немецкий",
    "it": "🇮🇹 Итальянский",
    "pt": "🇧🇷 Португальский",
    "ja": "🇯🇵 Японский",
    "ko": "🇰🇷 Корейский",
    "zh": "🇨🇳 Китайский",
}

INSTRUMENTS_CATEGORIES = {
    "Гитары": ["acoustic guitar", "electric guitar", "bass guitar", "clean guitar", "distorted guitar"],
    "Клавишные": ["piano", "synths", "organ", "electric piano", "pad sounds"],
    "Ударные": ["drums", "electronic drums", "808s", "hi-hats", "kick drum", "snare"],
    "Струнные": ["violin", "cello", "orchestra strings", "acoustic strings"],
    "Духовые": ["saxophone", "trumpet", "flute", "brass section"],
    "Электроника": ["synthesizers", "electronic beats", "ambient textures", "vocal chops"],
}

SECTION_TYPES = [
    ("Intro", "🎵 Вступление"),
    ("Verse", "📝 Куплет"), 
    ("Pre-Chorus", "🎯 Пред-припев"),
    ("Chorus", "🎤 Припев"),
    ("Post-Chorus", "🎶 Пост-припев"),
    ("Bridge", "🌉 Бридж"),
    ("Outro", "🎵 Концовка"),
    ("Hook", "🎣 Хук"),
    ("Instrumental", "🎼 Инструментал"),
    ("Break", "⏸️ Брейк"),
    ("Drop", "💥 Дроп"),
    ("Solo", "🎸 Соло"),
    ("Interlude", "🎶 Интерлюдия"),
    ("Refrain", "🔄 Рефрен"),
    ("Tag", "🏷️ Тэг"),
    ("Ad-lib", "🎤 Импровизация"),
]

# Популярные теги для Suno
STYLE_TAGS = {
    "Жанры": [
        "hip-hop", "trap", "drill", "boom bap", "old school", "west coast", "east coast",
        "pop", "indie pop", "synth-pop", "electro-pop", "k-pop", "j-pop",
        "rock", "indie rock", "alt rock", "punk rock", "hard rock", "soft rock",
        "electronic", "edm", "house", "techno", "trance", "dubstep", "drum & bass",
        "r&b", "soul", "funk", "neo-soul", "contemporary r&b",
        "country", "folk", "indie folk", "acoustic", "americana",
        "jazz", "blues", "reggae", "ska", "latin", "bossa nova"
    ],
    "Стили": [
        "lo-fi", "bedroom pop", "chillhop", "vaporwave", "synthwave", "darkwave",
        "ambient", "atmospheric", "cinematic", "orchestral", "minimalist",
        "aggressive", "melodic", "harmonic", "experimental", "avant-garde"
    ],
    "Настроение": [
        "dark", "mellow", "chill", "uplifting", "energetic", "dreamy",
        "melancholic", "nostalgic", "euphoric", "intense", "peaceful",
        "romantic", "emotional", "confident", "playful", "mysterious"
    ],
    "Вокал": [
        "male vocals", "female vocals", "auto-tuned", "harmonized",
        "raspy", "smooth", "powerful", "soft", "breathy", "deep voice"
    ],
    "Инструменты": [
        "808s", "heavy bass", "guitar", "piano", "synths", "strings",
        "brass", "saxophone", "violin", "drums", "electronic beats"
    ],
    "Эффекты": [
        "reverb", "delay", "distortion", "compression", "pitch shift",
        "vocoder", "talk box", "phaser", "chorus", "flanger"
    ]
}

# BPM диапазоны
BPM_RANGES = [
    ("60-70", "Очень медленный"),
    ("70-90", "Медленный"), 
    ("90-110", "Умеренный"),
    ("110-130", "Средний"),
    ("130-150", "Быстрый"),
    ("150-170", "Очень быстрый"),
    ("170+", "Экстремальный")
]
