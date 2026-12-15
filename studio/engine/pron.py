"""[CHANGED] Pronunciation for the voice only: acronyms ElevenLabs spells the English way ("SMS" → "se-me-se").
The script and subtitles keep the written form; only the text sent to ElevenLabs (and the aligner's syllable count) change."""
import re

SAY = {"SMS": "es em es", "ATM": "a te me", "KDV": "ka de ve", "KMH": "ka me ha", "LPG": "le pe ge",
       "GPS": "ge pe se", "PTT": "pe te te",
       "drone": "dron", "FSD": "ef es di", "v15": "vi on beş"}  # [CHANGED] spoken forms (the aligner counts these syllables)

_RX = re.compile(r"\b(" + "|".join(SAY) + r")\b")


def say(text):
    """'SMS'i' → 'es em es'i' (suffixes after the apostrophe stay)"""
    return _RX.sub(lambda m: SAY[m.group(1)], text)
