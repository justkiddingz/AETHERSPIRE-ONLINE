# แหล่งเสียงจริง (Organic) ฟรี: สรุป License ให้ผู้ใช้พิจารณา

สถานะ 2026-12-04: **ยังไม่ได้ดาวน์โหลดหรือยอมรับ License ใด** ข้อมูลด้านล่างมาจากการค้นเว็บ
ช่องที่เขียนว่า "ยืนยันไม่ได้" แปลว่าผมไม่ได้อ่านข้อความ License ฉบับจริง ต้องเปิดอ่านเองก่อนใช้

ข้อควรรู้เฉพาะ Roblox: ไฟล์ที่อัปโหลดเข้าเกมคือไฟล์ที่ **ประมวลผลแล้ว** ฝังอยู่ในเกม ไม่ใช่การแจกไฟล์ดิบ
(การห้าม redistribute ไฟล์ดิบจึงมักไม่ขัด) แต่ต้องอัปโหลดเป็น asset ของเราเอง และ**ห้ามเผยแพร่ไฟล์ต้นฉบับใน Creator Store**

| แหล่ง | License | ใช้ในเกมเชิงพาณิชย์ | Credit | Redistribution ไฟล์ดิบ | AI training | ความเหมาะสม |
|---|---|---|---|---|---|---|
| **Kenney audio** ([RPG Audio](https://www.kenney.nl/assets/rpg-audio), [UI Audio](https://kenney.nl/assets/ui-audio)) | CC0 1.0 (หน้าเว็บทางการ) | ได้ | ไม่บังคับ | CC0 ไม่ห้าม | CC0 ไม่ห้าม | ปลอดภัยที่สุด แต่เสียงน้อยและเรียบง่าย (foley ผ้า/หนัง/โลหะ RPG ใช้เป็นวัตถุดิบได้) |
| **Sonniss GDC Bundle** ([ข่าวปี 2026](https://bedroomproducersblog.com/2026/03/16/sonniss-gdc-2026-bundle/), license ที่ sonniss.com/gdc-bundle-license) | Royalty-free EULA ของ Sonniss | ได้ (ตามรายงาน) | ไม่บังคับ (รายงานปี 2019) | ห้ามแจกไฟล์ดิบ (รายงานจาก [Freesound forum](https://freesound.org/forum/legal-help-and-attribution-questions/42190)) | ปี 2024 รายงานว่าห้าม: **ยืนยันข้อความจริงไม่ได้** | คุณภาพสูงสุด (เสียงอัดระดับมืออาชีพหลาย GB) แต่ต้องอ่าน EULA ฉบับปีที่โหลดเอง |
| **Freesound** ([forum: license](https://freesound.org/forum/legal-help-and-attribution-questions/38292)) | แยกรายไฟล์: CC0 / CC-BY / CC-BY-NC | CC0 และ CC-BY ได้; **CC-BY-NC ห้าม** | CC-BY ต้องให้ credit | ตาม CC | ตาม CC | ดีมากถ้า **กรองเฉพาะ CC0** และจด URL ทุกไฟล์ |
| **Pixabay sound effects** ([FAQ](https://pixabay.com/service/faq/), [Terms](https://pixabay.com/service/terms/)) | Pixabay Content License | ได้ | ไม่ต้อง | ห้ามขาย/แจกเป็นไฟล์เดี่ยว (แหล่งรอง ยืนยันจาก Terms เองไม่ได้) | ยืนยันไม่ได้ | ใช้ได้ แต่คุณภาพไม่สม่ำเสมอ |
| **ZapSplat** ([License](https://www.zapsplat.com/license-agreement), [FAQ](https://www.zapsplat.com/faq-category/license-and-usage/)) | Standard License | ได้ (games ระบุว่าใช้ได้) | **ต้องให้ credit** (ถ้าไม่จ่าย Premium) | ห้าม | **ห้าม** (ตามรายงาน) | ใช้ได้ถ้ารับเรื่อง credit; ฟรีได้ MP3 เท่านั้น |
| **OpenGameArt** ([OGA-BY FAQ](https://opengameart.org/content/oga-by-30-faq)) | แยกรายไฟล์ (CC0 / CC-BY / CC-BY-SA / GPL) | ขึ้นกับไฟล์ | ขึ้นกับไฟล์ | CC-BY-SA / GPL บังคับให้งานที่ดัดแปลงใช้ license เดียวกัน | ตามไฟล์ | ใช้เฉพาะไฟล์ CC0 / CC-BY และอ่านไฟล์ license ที่แนบมาด้วย |
| **Roblox Creator Store audio** ([docs](https://create.roblox.com/docs/production/creator-store), [audio assets](https://create.roblox.com/docs/en-us/audio/assets)) | เงื่อนไข Roblox | ได้ **เฉพาะใน Roblox** | ไม่ต้อง | ห้าม export | - | ใช้เป็น reference ฟังเทียบ หรือเป็น layer เพิ่มใน Studio ได้ แต่ **เอาออกมาประมวลผลใน Python ไม่ได้** |
| **BBC Sound Effects** ([ข่าว: ห้ามเชิงพาณิชย์](https://cdm.link/bbc-gives-away-16k-wav-sound-effects-disallows-using/)) | RemArc (ส่วนตัว / การศึกษา / วิจัย) | **ไม่ได้** (ต้องซื้อผ่าน Pro Sound Effects) | ต้อง | - | ไม่ได้ | **ไม่แนะนำ** สำหรับเกมนี้ |

## ข้อเสนอ (ข้อสรุปของ Claude)
1. **อัดเสียงเอง** (มือถือก็ได้): ผ้าสะบัด, ถูมือ, หายใจ, ทราย, น้ำ, กระดาษ เป็นของเราเอง 100% ไม่มีปัญหา license เลย
   วางไฟล์ไว้ที่ `sources/recorded/` แล้วผมแปลงรูปด้วย pipeline เดิมได้ทันที
2. **Kenney (CC0)** ปลอดภัยที่สุดในบรรดาแหล่งที่ดาวน์โหลดได้
3. **Freesound กรอง CC0** สำหรับ texture เฉพาะทาง (ต้องมีบัญชี Freesound: ผู้ใช้สมัครเอง)
4. **Sonniss GDC** ถ้าต้องการคุณภาพสูงสุด: ผู้ใช้ต้องดาวน์โหลดและอ่าน EULA เอง
