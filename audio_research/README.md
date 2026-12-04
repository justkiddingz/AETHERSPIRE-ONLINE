# Audio Research / Audio Prototype (Aetherspire Online)

**Full step-by-step workflow (setup on a new machine, making a skill set, upload, Config, how it plays): `docs/audio/SOUND_WORKFLOW.md`.**

A sound-design workflow for the whole game's SFX (layered game sound design, not musical synth). Research:
`docs/audio/GAME_AUDIO_RESEARCH.md`. Nothing here touches the Roblox place, gameplay or the existing in-game sounds.

## Layout
| Path | What |
|---|---|
| `.venv/` | project-only Python venv (not in git). Python 3.15, see `requirements.txt` |
| `scripts/dsp.py` | shared DSP helpers (filters, moving filters, envelopes, tape pitch, variable speed, granular, I/O, stats) |
| `scripts/make_sources.py` | **source material**: procedural foley models -> `sources/procedural/*.wav` + `SOURCES.md` |
| `sources/recorded/` | (future) your own recordings, raw |
| `sources/library/` | (future) licensed library files, raw, one folder per source + its license file |
| `scripts/buff_activation_v6.py` | the 8 Buff Activation variations -> `output/buff_activation_v6/` + `recipes.json` |
| `scripts/foley.py` | reusable foley layers for skill sounds (swish, whoosh, suck, stab, smoke, sizzle, bubbles, zip...) |
| `scripts/buff_sound_v7..v11.py` | buff sound rounds; v11 C + D are the ones in game |
| `scripts/dagger_skill_sounds_v1.py` | the 8 dagger skill sounds (in game) = template for the other weapons |
| `scripts/preview.py` | comparison page: waveform, spectrogram, duration / peak / RMS / centroid, play keys 1-8, WAV export |
| `SOURCE_LICENSES.md` | free organic-sound sources and their licenses (nothing downloaded yet) |

Raw sources and processed outputs are kept apart: `sources/` is never written by a design script, `output/` is never read as raw material.

## Run
```
cd audio_research
.venv/Scripts/python.exe -m pip install -r requirements.txt      # only if the venv is rebuilt
.venv/Scripts/python.exe scripts/make_sources.py
.venv/Scripts/python.exe scripts/buff_activation_v6.py
.venv/Scripts/python.exe scripts/preview.py output/buff_activation_v6 --open
```

## Pipeline (per sound)
raw source (procedural / recorded / library) -> per-layer shaping (reverse, tape pitch, variable speed, granular, moving
band-pass, formants) -> layer mix with their own envelopes -> pedalboard FX (drive, EQ, phaser / chorus, short delay /
room) -> master (HPF 110, LPF 9k, comp 3:1, RMS -15 dBFS loudness match, limiter -1.5 dB) -> 24-bit 48 kHz WAV -> preview -> user picks.
