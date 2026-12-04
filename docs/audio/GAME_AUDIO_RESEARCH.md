# Aetherspire Online: วิจัยการออกแบบเสียงเกม MMORPG (Phase 1-2)

วันที่ 2026-12-04 · ผู้ขอ: ผู้ใช้ (หลังเสียงบัฟ synth 5 รอบไม่ผ่าน)

เอกสารนี้แยกข้อมูลเป็น 2 แบบชัดเจน:
- **[แหล่งอ้างอิง]** = มาจากแหล่งที่มี URL แนบไว้
- **[ข้อสรุปของ Claude]** = การตีความ/ออกแบบของผม ไม่ได้มาจากแหล่งไหนโดยตรง

> **หมายเหตุความน่าเชื่อถือ:** ผมไม่พบเอกสารทางการที่อธิบายวิธีทำเสียงสกิลของ Ragnarok Online หรือ AION
> - ที่หาได้มีแค่ว่า SoundTeMP แต่ง**เพลง**ของ RO
> - iRO Wiki มีรายการเสียงสกิล แต่ไม่ระบุว่าใครทำหรือทำอย่างไร
>
> ดังนั้นเอกสารนี้จะไม่อ้างว่า "RO ทำแบบนี้" ส่วน WoW มีแต่บทความเรื่องการซ้อนชั้นเสียงสัตว์และเรื่อง layer เสียงเวทในยุคแรก ไม่มีรายละเอียดเสียงสกิลทีละตัว

---

## สาเหตุที่เสียงที่ผมทำ "ฟังเหมือนเครื่องดนตรี" (ข้อค้นพบสำคัญที่สุด)

**[แหล่งอ้างอิง]**
- ทุกแหล่งตรงกันว่าเสียงเกม **ซ้อนกันหลายชั้น (layer)** ไม่ใช่เสียงเดียว แกนหลักคือ **transient + body + tail** และมักเพิ่มชั้น mechanical และ sub (Splice, Violet Recording)
- แพ็กเสียงเวท RPG แบบ retro ใช้ **อย่างน้อย 3-8 layer ต่อสกิล** และใช้ delay ทำหางไม่ให้เสียงจบห้วน (Game Developer: Making of RPG Magic 2)
- ส่วนผสมตั้งต้นที่แพ็กนั้นระบุไว้คือ chimes, electric white noise, punch, riser synth, short synth spell
- ผู้ทำ library เสียงเวทบอกว่า **ผสมเสียงจริงที่อัดมา (acoustic/organic) กับเสียงที่แปลงแล้ว/synth** และนิยมใช้ granular processing (A Sound Effect: magic libraries)
- ทีม Baldur's Gate 3 ทำ Fireball จากเสียงผ้าฉีก + สเปรย์ลมกระป๋อง + พลาสติกละลาย เพราะเสียงไฟอย่างเดียว "ไม่น่าสนใจ" (PC Gamer อ้างคลิปของ Glenn Goa)
- Blizzard บอกว่าเสียงเวท Warcraft ยุคแรกมี **atonal musical layer** ที่ทำให้จำได้ทันที แต่ไม่ได้เป็นทำนองเพลง
- Hearthstone แบ่งเสียงเวทเป็น **cast beat + hit beat** (Blizzard Hearthstone blog)

**[ข้อสรุปของ Claude]**
- เสียงทั้ง 5 รอบที่ผมทำเป็น **synth ล้วน และเป็นโน้ต/คอร์ดดนตรีชัดเจน** (major chord, arpeggio) ไม่มีชั้น noise/texture/organic เลย หูจึงตีความว่าเป็นเพลง
- เสียงเกมจริงใช้ "โทน" เป็นแค่ 1 layer ส่วนความเป็น SFX มาจาก noise ที่ปั้นรูป, transient ที่ไม่ใช่โน้ต, texture จากเสียงจริงที่แปลงแล้ว และ pitch ที่ไม่ลงคีย์ (atonal / inharmonic)
- วิธีแก้คือเปลี่ยน workflow ไม่ใช่เปลี่ยน prompt

---

## 1. โครงสร้างเสียงตาม layer

**[แหล่งอ้างอิง]**
- transient คือชั้น "snappy impact" body คือชั้นน้ำหนักและบุคลิก ควรวาง transient กับ body ให้ตรงจังหวะเดียวกันจะได้หลอมเป็นเสียงเดียว (Violet Recording)
- ระยะห่างเล็กน้อยระหว่าง transient กับ body เปลี่ยนความรู้สึกขนาดและแรงกระแทกได้ (Lior Ortega)
- แยก tail ออกจากเสียงแห้ง ให้ engine ใส่ reverb ตามสถานที่ได้ (Violet Recording)
- บีบ attack ของ body เล็กน้อยด้วย compressor ให้ชั้น attack เด่นตอนเริ่ม (Joe's Daily)
- แพ็กเสียงเวทแยก layer ตามหน้าที่เป็น Cast / Shoot / Impact (Fab: RPG Magic SFX)

**[ข้อสรุปของ Claude]** ตารางนี้ผมจะใช้เป็นมาตรฐานของโปรเจกต์

| Layer | หน้าที่ | วัตถุดิบ | ช่วงความถี่หลัก |
|---|---|---|---|
| Transient | ให้รู้ "ทันที" ว่าเกิดอะไร 5-40 ms | noise burst ที่กรองแล้ว, click, ต้นเสียงที่อัดจริง | กลาง-สูง |
| Body / Tonal | บุคลิกและอารมณ์ (บัฟ = ขึ้น, ดีบัฟ = ลง) | synth ที่**ไม่ลงคีย์**, inharmonic partials, เสียงจริงที่ pitch shift | กลาง |
| Noise / Air | ความ "ฟุ้ง", เคลื่อนไหว, มิติ | filtered noise ที่ sweep, เสียงลม/ผ้า/ทรายที่อัด | กลาง-สูง |
| Texture | เอกลักษณ์ธาตุ/คลาส (ไฟ น้ำแข็ง เงา แสง) | granular จากเสียงจริง | แล้วแต่ธาตุ |
| Sub / Weight | น้ำหนัก (ใช้เฉพาะเสียงใหญ่) | sine sweep ต่ำ | ต่ำ |
| Tail | จบอย่างนุ่มนวล | delay สั้น / reverb สั้น | กลาง |

---

## 2. เสียง 11 ประเภท: แตกต่างกันอย่างไร

**[แหล่งอ้างอิง]** (มีจำกัด)
- ผู้ขายเครื่องมือสร้างเสียงรายหนึ่งอธิบายว่าบัฟเป็นเสียง "bright chime as a stat climbs"
- ฮีลแบบต่อเนื่องเป็น "bright sparkles washing upward"
- ดีบัฟ "falls in pitch or sounds sour" (Morphic)
- ข้างต้นเป็นคำอธิบายของผู้ขาย **ไม่ใช่มาตรฐานอุตสาหกรรม** ผมยังไม่พบแหล่งที่เป็นทางการกว่านี้
- ทีม BG3 ให้เสียงตอน impact เน้นผลต่อเป้าหมาย และจัด **ลำดับความสำคัญของหมวดเสียง** เป็นลำดับชั้นของ mix

**[ข้อสรุปของ Claude]** ข้อเสนอการออกแบบ ต้องทดลองและให้ผู้ใช้ฟังก่อน

| ประเภท | ความยาว | Pitch envelope | Layer เด่น | ความต่างที่ต้องได้ยิน |
|---|---|---|---|---|
| Basic Attack | 0.15-0.3 s | ไม่มี/ลงเล็กน้อย | transient + whoosh สั้น | เบา เร็ว ซ้ำบ่อยได้โดยไม่น่ารำคาญ (สุ่ม pitch ±5-10%) |
| Critical Hit | 0.3-0.5 s | กระแทกขึ้นสั้น | transient ใหญ่ + sub + "ring" สั้น | หนักและสว่างกว่า hit ปกติชัดเจน |
| Skill Activation | 0.3-0.8 s | แล้วแต่ธาตุ | noise riser สั้น + texture ธาตุ | บอก "เริ่มร่าย" ไม่ใช่ "โดน" |
| Buff Activation | 0.6-1.0 s | **ขึ้น** | air/noise sweep ขึ้น + tonal ไม่ลงคีย์ + shimmer | ฮึกเหิม สว่าง แต่ไม่ใช่คอร์ดเพลง |
| Defensive Buff | 0.6-1.0 s | ขึ้นแล้วนิ่ง | body หนา + "เกราะ" (ต่ำ-กลาง) | มั่นคง ทึบกว่าบัฟโจมตี |
| Healing / Recovery | 0.8-1.5 s | ขึ้นช้าๆ นุ่ม | air + soft tonal + sparkle เบา | อ่อนโยน ไม่มี transient แรง |
| Debuff | 0.6-1.0 s | **ลง / เพี้ยน** | tonal ลง + dissonance + noise หม่น | หม่น ต่ำ "เปรี้ยว" |
| Magic Projectile | loop/0.5 s | Doppler | texture ธาตุ + whoosh | ตามวัตถุที่บิน |
| Skill Impact | 0.3-0.8 s | ลง | transient + body + debris + tail | หนักสุดในชุดสกิลนั้น |
| Monster Hit / Death | 0.2-1.0 s | ลง | เสียงร้อง (สัตว์จริง pitch shift) + body | ตามสายพันธุ์ ตายยาวกว่าโดนตี |
| Level Up | 1.5-3 s | ขึ้นใหญ่ | jingle (เป็นเพลงได้ที่นี่ที่เดียว) + shimmer | เป็นช่วงเดียวที่ "ดนตรี" เหมาะสม |

---

## 3. การประมวลผลเสียง (EQ, Filter, Distortion, Reverb, Compression)

**[แหล่งอ้างอิง]**
- แยก tail ออกให้ engine ใส่ reverb (Violet Recording)
- ใช้ compressor คุม attack ของ body (Joe's Daily)
- retro spell ใช้ delay เป็นหาง (Game Developer)
- granular เหมาะกับการแปลงเสียงต้นฉบับ (A Sound Effect)

**[ข้อสรุปของ Claude]**
- **EQ:** ตัดต่ำกว่า ~120 Hz ทุกเสียงที่ไม่ต้องการน้ำหนัก เพราะผู้เล่นหลายคนใช้สกิลพร้อมกันจะเกิดเสียงอื้อ ลด 2-5 kHz ถ้าแหลมเกิน (ปัญหาที่ผู้ใช้เจอ)
- **Distortion / saturation เบาๆ:** ทำให้ synth ไม่ "สะอาดแบบเครื่องดนตรี"
- **Reverb / delay สั้น** (< 0.4 s) แบบ "ฝังใน" ไฟล์เพื่อให้ฟุ้ง ส่วนหางยาวให้ engine ทำ
- **Normalize / limiter:** ให้ทุกเสียงอยู่ระดับเดียวกัน แล้วคุมความดังใน `Config.Sounds.Volume`

---

## 4. ผู้เล่นหลายคนใช้สกิลพร้อมกัน (การ mix ใน MMO)

**[แหล่งอ้างอิง]**
- EVE Online เลือกเล่นเฉพาะเสียงที่สำคัญที่สุดและจำกัดจำนวนเสียงพร้อมกัน (EVE: Sound Prioritization)
- Unreal ใช้ Sound Concurrency จำกัดจำนวนและกำหนดว่าเกินแล้วจะทำอะไร (Unreal docs)
- Wwise แนะนำ "Kill if finite else virtual" และใช้ playback limit ทั้งเกมกับ random container (Audiokinetic blog)
- FMOD ใช้ Multi Instrument (shuffle) ลดการซ้ำ และ Scatterer มี pitch / volume random ต่อ instance (FMOD docs)
- MMO ทีม 5 คนอาจไม่ต้องได้ยินเสียงไม่สำคัญของคนอื่น (GameSpot: State of the MMO)

**[ข้อสรุปของ Claude]** นำมาใช้ใน Roblox ได้โดยไม่ต้องมี FMOD/Wwise
- **เสียงของเราเอง:** เล่นเต็ม ส่วน**เสียงคนอื่น:** เบาลงและไกลสุดราว 60-80 studs
- **จำกัดต่อ key:** ไม่เกิน N ตัวใน 0.1 s (SoundClient ทำแล้วกับ hit)
- **สุ่ม pitch ±5%** ทุกครั้ง (มีแล้วใน Config.Sounds)
- **ลำดับความสำคัญ:** เสียงตัวเอง > เสียงโดนตี > บัฟของปาร์ตี้ > เสียงคนอื่น

---

## 5. FMOD / Wwise (ศึกษาเป็น workflow ไม่ได้ใช้ใน Roblox)

**[แหล่งอ้างอิง]**
- FMOD Studio = authoring tool + runtime ของ engine อย่าง Unity/Unreal
- แนวคิดหลักคือ Event, Multi Instrument, Scatterer, Parameter (FMOD docs)
- Wwise มี Random Container, Playback limit และ Virtual voice

**[ข้อสรุปของ Claude]**
- Roblox ใช้ runtime ของ FMOD/Wwise ไม่ได้ แต่ลอกแนวคิดมาใช้ได้
- "Event" = entry ใน `Config.Sounds` ที่มี **หลาย variation** + สุ่ม pitch/volume + จำกัดจำนวนพร้อมกัน ซึ่ง `SoundClient` ทำได้เอง
- SoundGroup ของ Roblox ใช้แทน bus ได้ (Roblox docs)

---

## Phase 2: เครื่องมือในเครื่อง (ตรวจจริง 2026-12-04)

| รายการ | สถานะ |
|---|---|
| DAW / Audio editor (Audacity, Reaper, FL, Ableton ฯลฯ) | **ไม่มี**ติดตั้ง |
| VST3 / CLAP plugins (โฟลเดอร์มาตรฐาน) | **ไม่มี** |
| FMOD Studio / Wwise | **ไม่มี** |
| ffmpeg 9.0 | **มี** (แปลงไฟล์, filter พื้นฐานได้) |
| Python 3.15 + numpy 2.5 + scipy 1.18 | **มี** (synthesis + DSP) |
| soundfile, pedalboard, librosa | **ไม่มี** (pip มี pedalboard 0.9.26, soundfile 0.14.0 ให้ติดตั้ง) |

### เครื่องมือที่แนะนำ (ยังไม่ได้ติดตั้งอะไร: ต้องได้รับอนุญาตก่อน)

| เครื่องมือ | ทำอะไร | ค่าใช้จ่าย / License | ความเหมาะสม |
|---|---|---|---|
| **Spotify Pedalboard** (pip) | effect คุณภาพสตูดิโอ (reverb, delay, compressor, distortion, chorus, EQ) ใน Python + **โหลด VST3 ได้** | ฟรี, GPLv3 | ⭐ สูงสุด: ต่อกับสคริปต์ที่มีได้ทันที |
| **soundfile** (pip) | อ่าน/เขียน WAV/FLAC | ฟรี, BSD | จำเป็น |
| **Surge XT** (VST3) | synth ระดับมืออาชีพ, noise osc, FM, filter ดี | ฟรี, open source GPLv3 | สูง: ใช้ผ่าน Pedalboard ได้ |
| **Vital** (VST3) | wavetable synth | Basic tier ฟรี (ต้องสมัครบัญชี), EULA ต้องตรวจก่อนใช้เชิงพาณิชย์ | กลาง: ต้องล็อกอิน |
| **Audacity** | ตัดต่อ/ฟังเปรียบเทียบด้วยตา (spectrogram) | ฟรี, GPL | กลาง: เครื่องมือของผู้ใช้เอง |
| **Sonniss GDC bundle** | **เสียงจริงที่อัดมาแล้วระดับมืออาชีพ** หลาย GB | ฟรี, royalty-free เชิงพาณิชย์ ห้าม redistribute ไฟล์ดิบ, ห้ามใช้ train AI ต้องอ่าน license ปัจจุบันที่ sonniss.com/gdc-bundle-license | ⭐ สูงมาก: แก้ปัญหา "ไม่มีเสียงต้นฉบับ organic" |
| **Roblox Creator Store audio** | SFX >100,000 ไฟล์จาก partner ใช้ใน experience ได้ | ตามเงื่อนไข Roblox (ใช้ในเกมได้ export ไม่ได้) | สูง: ฟังเทียบเป็น reference / ใช้เป็น layer ใน Studio |

**[ข้อสรุปของ Claude] แผนที่แนะนำ:**
1. ติดตั้ง `pedalboard` + `soundfile` (pip, ไม่กระทบระบบ)
2. หาเสียงต้นฉบับ organic: Sonniss bundle (ผู้ใช้ดาวน์โหลดเองและยอมรับ license) หรือเสียงที่อัดเอง
3. pipeline: วัตถุดิบ (synth + organic) → ปั้นแต่ละ layer (pitch / time / granular / filter) → ผสม → pedalboard (saturation, compressor, EQ, delay/reverb สั้น, limiter) → WAV → ฟัง → Roblox
4. Surge XT ถ้าต้องการ synth ที่ดีกว่าที่เขียนเอง (ติดตั้งแบบ installer ต้องขออนุญาต)

---

## แหล่งอ้างอิง

**การออกแบบเสียงแบบ layer**
- Splice, weapon sound design: https://splice.com/blog/?p=16617
- Violet Recording, weapon sounds: https://violetrecording.com/how-to-design-weapon-sounds/
- Lior Ortega, FPS gun sound design: https://www.liortega.com/post/first-person-shooter-gun-sound-design
- Joe's Daily: https://joesdaily.com/?p=89901
- Game Developer, Making of RPG Magic 2 Sound Pack: https://www.gamedeveloper.com/audio/making-of-rpg-magic-2-sound-pack
- A Sound Effect, Sounds of Magic: https://www.asoundeffect.com/sounds-of-magic/
- Fab, RPG Magic SFX (layers Cast / Impact / Shoot): https://www.fab.com/listings/c2f219fb-271f-48f0-9371-d6bba832df31

**ทีมเสียงของเกมจริง**
- A Sound Effect, Baldur's Gate 3 sound design: https://www.asoundeffect.com/baldurs-gate-3-game-sound-design/
- PC Gamer, BG3 sound designer: https://pcgamer.com/one-of-baldurs-gate-3s-sound-designers-studied-blacksmithing-and-made-a-pair-of-metal-shoes-just-to-record-armor-clanking-noises-for-the-game
- Blizzard, Hearthstone sound team: https://hearthstone.blizzard.com/en-us/blog/23964694/
- Blizzard, WoW Under the Hood: Anatomy of Sound Design: https://wow-site-bwa-production-eks-prod-use1-01.worldofwarcraft.blizzard.com/news/9135372/under-the-hood-anatomy-of-sound-design
- Designing Sound, 10 years of sound in WoW: https://designingsound.org/2014/12/11/psychology-of-10-years-of-sound-in-world-of-warcraft/

**Ragnarok Online**
- SoundTeMP (เพลง RO): https://en.wikipedia.org/wiki/SoundTeMP
- iRO Wiki, Sound Effects: https://irowiki.org/wiki/Sound_Effects

**บัฟ / ดีบัฟ / ฮีล (ข้อมูลจากผู้ขาย)**
- Morphic, buff sound effects: https://morphic.com/fr/resources/sounds/buff-sound-effects

**การ mix ใน MMO**
- EVE Online, Sound Prioritization: https://eveonline.com/article/rikg3o
- Unreal, Sound Concurrency: https://dev.epicgames.com/documentation/unreal-engine/sound-concurrency-reference-guide
- Audiokinetic, voices / CPU: https://www.audiokinetic.com/en/how-to-get-a-hold-on-your-voices-optimizing-for-cpu-part-1
- GameSpot, State of the MMO soundscape: https://gamespot.com/articles/the-state-of-the-mmo-creating-a-soundscape-part-2/1100-6405824/
- Splice, dynamic game audio mix: https://splice.com/blog/dynamic-game-audio-mix/

**FMOD**
- Working with Instruments: https://www.fmod.com/docs/studio/working-with-instruments.html
- Instrument Reference: https://www.fmod.com/docs/studio/instrument-reference.html

**Procedural audio**
- Designing Sound, Andy Farnell interview: https://designingsound.org/2012/01/18/procedural-audio-interview-with-andy-farnell/
- Procedural audio review (QMUL): https://www.eecs.qmul.ac.uk/~josh/documents/2023/Procedural%20audio%20review.pdf

**เครื่องมือ**
- Spotify Pedalboard API: https://spotify.github.io/pedalboard/reference/pedalboard.html
- Surge XT: https://github.com/surge-synthesizer/surge
- Vital: https://vital.audio/

**Roblox**
- Sound groups: https://create.roblox.com/docs/en-us/sound/groups
- Audio assets: https://create.roblox.com/docs/en-us/audio/assets
- Creator Store: https://create.roblox.com/docs/production/creator-store

**Sonniss**
- GDC bundle license: https://sonniss.com/gdc-bundle-license (ต้องเปิดอ่านเอง; ข้อมูลข้างบนมาจาก https://bedroomproducersblog.com/2026/03/16/sonniss-gdc-2026-bundle/)
