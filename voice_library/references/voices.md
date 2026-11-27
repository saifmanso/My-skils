# Voice Catalog — 38 voices

Total: **28 ElevenLabs + 10 built-in TTS = 38 voices.**

- **Built-in TTS** = free, no credit. Speaks Arabic text with a non-Egyptian accent. Helio is the most neutral for lessons. This is the everyday choice while ElevenLabs credit is out.
- **ElevenLabs** = human quality, generated directly through the ElevenLabs API. Needs credit — only **130 characters left, reset Wed 2026-12-23 09:38 EET**. Check with `elevenlabs.py subscription` before generating. Never spend credit on samples.

## Top picks

| Voice | Source | Best for |
|---|---|---|
| Mahmoud El zaafrany | ElevenLabs | Egyptian Arabic narration, lessons |
| Mimmo warm arab Narrator | ElevenLabs | Warm Egyptian narrator |
| Mostafa - Bold and Spirited | ElevenLabs | Bold Egyptian storyteller |
| Will Helmi | ElevenLabs | Egyptian Arabic narration |
| Helio | TTS (free) | Calm friendly teacher, lessons |
| Casper 1.2x | TTS (free) | Fast enthusiastic storyteller |
| Atlas | TTS (free) | Energetic Shorts (short lines only — fast Arabic can mumble) |

## Source 1 — Built-in TTS (10 voices, free)

From `/opt/muse/assets/voice-selector/voice_source.json` (1219 voices). These 10 are curated for Saif's videos. The first 5 are **proven on Arabic**; the last 5 are picked for clearly useful characters but are **untested on Arabic** — sample them before using in a full video.

| Name | voice id | Gender | Accent | Tone | Character / best use | Proven on Arabic |
|---|---|---|---|---|---|---|
| Helio | avocado_v2:MAI_03 | M | American | Warm | Calm, friendly teacher. Used in all Azhar lessons. Most neutral for lessons. | ✅ Yes |
| Aria | avocado_v2:MAI_01 | F | American | Warm | Girl voice. Used in the first Azhar redos. | ✅ Yes |
| Atlas | avocado_v2:atlas | M | American | Enthusiastic | Enthusiastic, fast. Short lines only — fast Arabic can mumble and break caption timing. | ✅ Yes |
| Casper 1.2x | avocado_v2:casper_1_2x | M | American | Energetic | Fast, enthusiastic storyteller. Sounds American, not Egyptian. Pronounces الضمير correctly. | ✅ Yes |
| Ronan | avocado_v2:ronan | M | American | Deep | Deep, casual. Good skeptic voice in dialogues. | ✅ Yes |
| Bubbly Pompom (lumi) | avocado_v2:lumi | F | Finnish | Energetic | Bubbly, energetic girl — schoolgirl / fun character for Shorts. | ❌ Not yet |
| Husky Campfire (briggs) | avocado_v2:briggs | M | Southern American | Warm | Husky, warm — grandpa / campfire storyteller. | ❌ Not yet |
| Cheeky Bubble (rumi) | avocado_v2:rumi | F | American | Bright | Cheeky, bright girl — fun friend / playful character. | ❌ Not yet |
| Tender Cushion (vdc_2561) | avocado_v2:vdc_2561 | M | American | Warm | Deep, warm male — serious narrator. | ❌ Not yet |
| Bookish Page (qvd_04573) | avocado_v2:qvd_04573 | M | American | Energetic | High, energetic young male — fast fun Shorts. | ❌ Not yet |

Generate with:
```text
/opt/hatch/bin/tts speak --output <mp3> --language ar --voice <voice_id> --speed <1-200> --text-stdin
```

Speeds that worked before: Helio 104, Atlas 135, Casper 1.2x 120, Aria 104, Ronan 135.

Note: these voices speak Arabic text but with a non-Egyptian accent. Never present them as equal to ElevenLabs Egyptian voices — Saif has rejected voices for sounding American before.

## Source 2 — ElevenLabs (28 voices)

Verified live 2026-11-26 via `elevenlabs.py list-voices` (HTTP 200). Copy voice_ids exactly.

| Name | voice_id | Gender | Accent | Language | Character / best use |
|---|---|---|---|---|---|
| Roger - Laid-Back, Casual, Resonant | CwhRBWXzGAHq8TQ4Fs17 | male | american | en | Laid-back, casual, resonant — relaxed English narrator |
| Sarah - Mature, Reassuring, Confident | EXAVITQu4vr4xnSDxMaL | female | american | en | Mature, reassuring, confident — girl/woman voice, calm narrator |
| Laura - Enthusiast, Quirky Attitude | FGY2WhTYpPnrIDTdsKH5 | female | american | en | Enthusiastic, quirky — fun energetic girl character |
| Charlie - Deep, Confident, Energetic | IKne3meq5aSn9XLyUdCD | male | australian | en | Deep, confident, energetic — bold English narrator |
| George - Warm, Captivating Storyteller | JBFqnCBsd6RMkjVDRZzb | male | british | en | Warm storyteller — grandpa / story narrator |
| Callum - Husky Trickster | N2lVS1w4EtoT3dr4eOWO | male | american | en | Husky trickster — skeptic / mischievous character |
| River - Relaxed, Neutral, Informative | SAz9YHcvj6GT2YYXdXww | neutral | american | en | Relaxed, neutral, informative — explainer voice |
| Harry - Fierce Warrior | SOYHLrjzK2X1ezoPC6cr | male | american | en | Fierce warrior — dramatic / action character |
| Liam - Energetic, Social Media Creator | TX3LPaxmHKxFdv7VOQHJ | male | american | en | Energetic creator — fast Shorts / Reels voice |
| Alice - Clear, Engaging Educator | Xb7hH8MSUJpSbSDYk0k2 | female | british | en | Clear educator — teaching voice |
| Matilda - Knowledgable, Professional | XrExE9yKIg1WjnnlVkGX | female | american | en | Professional, knowledgeable — formal narrator |
| Will - Relaxed Optimist | bIHbv24MWmeRgasZH58o | male | american | en | Relaxed optimist — friendly easy voice |
| Jessica - Playful, Bright, Warm | cgSgspJ2msm6clMCkdW9 | female | american | en | Playful, bright, warm — cheerful girl voice |
| Eric - Smooth, Trustworthy | cjVigY5qzO86Huf0OWal | male | american | en | Smooth, trustworthy — ad / promo voice |
| Bella - Professional, Bright, Warm | hpp4J3VqNfWAUOO0d1Us | female | american | en | Professional, bright — promo / presenter |
| Chris - Charming, Down-to-Earth | iP95p4xoKVk53GoZ742B | male | american | en | Charming, down-to-earth — friendly guy voice |
| Brian - Deep, Resonant and Comforting | nPczCjzI2devNBz1zQrb | male | american | en | Deep, resonant, comforting — serious narrator |
| Daniel - Steady Broadcaster | onwK4e9ZLuTAKqWW03F9 | male | british | en | Steady broadcaster — news / documentary voice |
| Lily - Velvety Actress | pFZP5JQG7iQjIQuC4Bku | female | british | en | Velvety actress — soft dramatic voice |
| Adam - Dominant, Firm | pNInz6obpgDQGcFmaJgB | male | american | en | Dominant, firm — strong narrator (pronounces Arabic correctly) |
| Bill - Wise, Mature, Balanced | pqHfZKP75CvOlQylNhV4 | male | american | en | Wise, mature — older narrator |
| Adam - Deep English Story Voice | 6FiCmD8eY5VyjOdG5Zjk | male | american | en | Deep story voice — English storytelling |
| Adam - Serious, Rich, and Smoky | hIssydxXZ1WuDorjx6Ic | male | mazovian | pl | Serious, rich, smoky — dramatic voice (Polish accent) |
| **Mahmoud El zaafrany** | **XLs9B3i7c03AkJV2f5tY** | male | **egyptian** | **ar** | ⭐ Egyptian Arabic — top pick for Arabic narration |
| **Mimmo warm arab Narrator** | **jpmzWsrGMTnSHjVCQIrU** | male | **egyptian** | **ar** | ⭐ Warm Egyptian narrator — top pick for stories |
| **Mostafa - Bold and Spirited** | **QvNF0qyyt1Tuy1YAmnzH** | male | **egyptian** | **ar** | ⭐ Bold, spirited Egyptian — top pick for energetic Arabic |
| Jerry B. - Classic Radio DJ & Energetic | zDBYcuJrpuZ6YQ7AgRUw | male | american | en | Classic radio DJ, energetic — hype / announcer |
| **Will Helmi** | **uj9BxaPZUGD5nukc6KG1** | male | **egyptian** | **ar** | ⭐ Egyptian Arabic — top pick for Arabic narration |

Generate with:
```text
python3 ~/workspace/custom-connectors/custom.elevenlabs/bin/elevenlabs.py tts \
  --voice-id <voice_id> --model eleven_multilingual_v2 \
  --text-file script_tashkeel.txt --out voice.mp3
```

