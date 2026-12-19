"""[CHANGED] Pronunciation for the voice only: acronyms ElevenLabs spells the English way ("SMS" → "se-me-se").
The script and subtitles keep the written form; only the text sent to ElevenLabs (and the aligner's syllable count) change."""
import re

SAY = {"SMS": "es em es", "ATM": "a te me", "KDV": "ka de ve", "KMH": "ka me ha", "LPG": "le pe ge",
       "GPS": "ge pe se", "PTT": "pe te te",
       "drone": "dron", "FSD": "ef es di", "v15": "vi on beş"}  # [CHANGED] spoken forms (the aligner counts these syllables)

_RX = re.compile(r"\b(" + "|".join(SAY) + r")\b")


# [FIX] tek harf (vites N/D/P/R, B planı…): ElevenLabs "N'ye"yi "enye" okuyo → Türkçe harf adı + kesme + ek ("ne'ye", "de'de")
LETTER = {"B": "be", "C": "ce", "Ç": "çe", "D": "de", "F": "fe", "G": "ge", "Ğ": "yumuşak ge", "H": "he", "J": "je", "K": "ke",
          "L": "le", "M": "me", "N": "ne", "P": "pe", "R": "re", "S": "se", "Ş": "şe", "T": "te", "V": "ve", "Y": "ye", "Z": "ze"}
_L = re.compile(r"(?<![\wÇĞİÖŞÜçğıöşü'’])([" + "".join(LETTER) + r"])(?:['’]([a-zçğıöşü]+))?(?![\wÇĞİÖŞÜçğıöşü'’])")


def say(text):
    """'SMS'i' → 'es em es'i' (suffixes after the apostrophe stay)"""
    text = _RX.sub(lambda m: SAY[m.group(1)], text)
    return _L.sub(lambda m: LETTER[m.group(1)] + ("'" + m.group(2) if m.group(2) else ""), text)   # [FIX] kesme kalır: "de'de" (dede değil), vurgu harfte
