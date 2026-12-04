# Procedural source material (raw)

Made by `scripts/make_sources.py` (no downloaded / third-party audio). Raw material only: the game-ready sounds are built from these in `output/`.

| Source | Length | Model |
|---|---|---|
| `cloth_swish.wav` | 0.90 s | band noise, centre 0.9-4.1 kHz following a gaussian swing-speed curve + ~400 fibre micro-clicks |
| `hand_rub.wav` | 1.20 s | 1.8-7 kHz noise, |sin| AM at ~9 Hz (wobbling), slow envelope |
| `breath_inhale.wav` | 1.00 s | noise through 3 formant bands (~700/1350/2800 Hz) + hiss, sine swell |
| `breath_exhale.wav` | 0.80 s | open 'haa' formants, fast attack, long decay |
| `wind_gust.wav` | 2.00 s | noise through a resonant band-pass (q 3) wandering 400-1600 Hz, slow swell |
| `sand_pour.wav` | 1.50 s | ~2500 micro-impacts (60-sample band-passed noise ticks), sine density envelope |
| `water_bubbles.wav` | 1.40 s | 40 bubbles: sine 0.4-1.4 kHz with rising chirp + exp decay (Minnaert-style) |
| `paper_flutter.wav` | 1.00 s | 18 ms band-noise bursts at irregular 18-30 Hz flap rate |
| `fire_crackle.wav` | 1.50 s | low-passed hiss bed + 60 sharp high-passed crackles |
| `wood_creak.wav` | 1.00 s | jittered stick-slip pulse train 60-140 Hz -> 3 wood body resonances |
