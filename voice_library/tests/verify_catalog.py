"""Verify the voice_library catalog: >=25 voices, all ElevenLabs voice_ids
match the live list (verified 2026-11-26), all TTS ids exist in the catalog."""
import json, re, sys
from pathlib import Path

EXPECTED_ELEVENLABS = {
    "CwhRBWXzGAHq8TQ4Fs17", "EXAVITQu4vr4xnSDxMaL", "FGY2WhTYpPnrIDTdsKH5",
    "IKne3meq5aSn9XLyUdCD", "JBFqnCBsd6RMkjVDRZzb", "N2lVS1w4EtoT3dr4eOWO",
    "SAz9YHcvj6GT2YYXdXww", "SOYHLrjzK2X1ezoPC6cr", "TX3LPaxmHKxFdv7VOQHJ",
    "Xb7hH8MSUJpSbSDYk0k2", "XrExE9yKIg1WjnnlVkGX", "bIHbv24MWmeRgasZH58o",
    "cgSgspJ2msm6clMCkdW9", "cjVigY5qzO86Huf0OWal", "hpp4J3VqNfWAUOO0d1Us",
    "iP95p4xoKVk53GoZ742B", "nPczCjzI2devNBz1zQrb", "onwK4e9ZLuTAKqWW03F9",
    "pFZP5JQG7iQjIQuC4Bku", "pNInz6obpgDQGcFmaJgB", "pqHfZKP75CvOlQylNhV4",
    "6FiCmD8eY5VyjOdG5Zjk", "hIssydxXZ1WuDorjx6Ic", "XLs9B3i7c03AkJV2f5tY",
    "jpmzWsrGMTnSHjVCQIrU", "QvNF0qyyt1Tuy1YAmnzH", "zDBYcuJrpuZ6YQ7AgRUw",
    "uj9BxaPZUGD5nukc6KG1",
}
EXPECTED_TTS = {
    "avocado_v2:MAI_03", "avocado_v2:MAI_01", "avocado_v2:atlas",
    "avocado_v2:casper_1_2x", "avocado_v2:ronan", "avocado_v2:lumi",
    "avocado_v2:briggs", "avocado_v2:rumi", "avocado_v2:vdc_2561",
    "avocado_v2:qvd_04573",
}

base = Path(__file__).resolve().parent.parent
md = (base / "references" / "voices.md").read_text(encoding="utf-8")

# ElevenLabs section: rows of the table (id column = 20-char alphanumeric ids)
el_section = md.split("## Source 2 — ElevenLabs")[1]
found_el = set(re.findall(r"\b([A-Za-z0-9]{20})\b", el_section))
missing = EXPECTED_ELEVENLABS - found_el
extra = found_el - EXPECTED_ELEVENLABS

# TTS section
tts_section = md.split("## Source 1 — Built-in TTS")[1].split("## Source 2")[0]
found_tts = set(re.findall(r"avocado_v2:[A-Za-z0-9_]+", tts_section))
missing_tts = EXPECTED_TTS - found_tts

# TTS ids exist in the official catalog
catalog = json.load(open("/opt/muse/assets/voice-selector/voice_source.json"))
catalog_ids = {v["id"] for v in catalog}
unknown_tts = found_tts - catalog_ids

# No forbidden fallback mentioned anywhere in the skill (SKILL.md / references)
funlab = [str(p) for p in (base).rglob("*") if p.is_file() and p != Path(__file__)
          and "funlab" in p.read_text(encoding="utf-8", errors="ignore").lower()]

total = len(found_el) + len(found_tts)
print(f"ElevenLabs voices in catalog: {len(found_el)} (expected {len(EXPECTED_ELEVENLABS)})")
print(f"TTS voices in catalog: {len(found_tts)} (expected {len(EXPECTED_TTS)})")
print(f"TOTAL voices: {total}")
print(f"Missing ElevenLabs ids: {sorted(missing) or 'none'}")
print(f"Extra ElevenLabs ids: {sorted(extra) or 'none'}")
print(f"Missing TTS ids: {sorted(missing_tts) or 'none'}")
print(f"TTS ids not in official catalog: {sorted(unknown_tts) or 'none'}")
print(f"Files mentioning FunLab: {funlab or 'none'}")

ok = (total >= 25 and not missing and not extra and not missing_tts
      and not unknown_tts and not funlab)
print("RESULT:", "PASS" if ok else "FAIL")
sys.exit(0 if ok else 1)
