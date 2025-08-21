from typing import Dict, Any
"""
Готовые пресеты для быстрого создания промптов
"""

PRESETS = {
    "pop_radio": {
        "description": "Современная радио-поп: ярко, чисто, фокус на припев",
        "genre": "Pop",
        "mood": "Uplifting",
        "tempo": 120,
        "vocal": "Female",
        "lang": "en",
        "style": "radio-ready, catchy hooks, polished production"
    },

    "edm_festival": {
        "description": "EDM фестивальный драйв: под танцпол",
        "genre": "EDM", 
        "mood": "Energetic",
        "tempo": 128,
        "vocal": "Auto-tuned",
        "lang": "en",
        "instruments": "heavy bass, synths, electronic beats",
        "style": "festival anthem, big drops, euphoric"
    },

    "indie_dream": {
        "description": "Indie dream-pop: атмосферно и тепло",
        "genre": "Indie Pop",
        "mood": "Dreamy", 
        "tempo": 100,
        "vocal": "Smooth",
        "lang": "en",
        "instruments": "reverb guitar, soft synths, ambient textures",
        "style": "atmospheric, warm, nostalgic"
    },

    "hiphop_trap": {
        "description": "Хип-хоп / трап — качающие 808 и хай-хеты",
        "genre": "Hip-Hop",
        "mood": "Confident",
        "tempo": 140,
        "vocal": "Male",
        "lang": "en", 
        "instruments": "808s, hi-hats, heavy bass",
        "style": "trap beats, hard-hitting, street"
    },

    "rock": {
        "description": "Классический рок с гитарами",
        "genre": "Rock",
        "mood": "Energetic", 
        "tempo": 120,
        "vocal": "Powerful",
        "lang": "en",
        "instruments": "electric guitar, drums, bass guitar",
        "style": "classic rock, guitar-driven, powerful"
    }
}
# PRESETS: имя -> dict со значениями по умолчанию + description
PRESETS: Dict[str, Dict[str, Any]] = {
    "pop_radio": {
        "description": "Современная радио‑поп: ярко, чисто, фокус на припев.",
        "genre": "Pop",
        "mood": "Uplifting",
        "tempo": 120,
        "lang": "en",
        "style": "Radio-ready",
        "vocal": "Female",
        "instruments": "synths, drums, bass",
    },
    "edm_festival": {
        "description": "EDM фестивальный драйв: под танцпол.",
        "genre": "EDM",
        "mood": "Energetic",
        "tempo": 128,
        "lang": "en",
        "style": "Festival, Big Room",
        "vocal": "Female",
        "instruments": "synth leads, punchy kick",
    },
    "indie_dream": {
        "description": "Indie dream‑pop: атмосферно и тепло.",
        "genre": "Indie Pop",
        "mood": "Dreamy",
        "tempo": 100,
        "lang": "en",
        "style": "Lush, ambient textures",
        "vocal": "Female",
        "instruments": "clean guitars, pads",
    },
    "hiphop_trap": {
        "description": "Хип‑хоп / трап — качающие 808 и хай‑хеты.",
        "genre": "Hip-Hop, Trap",
        "mood": "Dark",
        "tempo": 140,
        "lang": "en",
        "style": "Modern trap",
        "vocal": "Male",
        "instruments": "808s, hi-hats, snare, synths",
    },
}
