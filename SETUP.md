# SETUP — ทำต่อบนคอมเครื่องใหม่ / Setting up a new dev machine

> สำหรับ Claude บนเครื่องใหม่: ให้พาผู้ใช้ทำทีละขั้น ตรวจผลแต่ละขั้นก่อนไปขั้นต่อไป และอธิบายเป็นภาษาไทย
> For Claude on the new machine: guide the user through these steps one at a time and verify each one.

> **อัปเดต 2026-12-08:** ถามความคืบหน้าล่าสุด = อ่าน `docs/claude-memory/progress.md` หัวข้อ NEWEST (2026-12-08) · หัวข้อ 6b (Google Sheet) **ยกเลิกแล้ว** ข้ามได้ (ใช้ board Excalidraw แทน)
> ถ้า clone ไว้คนละ path ให้ตั้งตัวแปร `AETHERSPIRE_REPO` ก่อนเปิด Blender

## สรุปสั้น ๆ
ตัวเกมจริง (โค้ด แผนที่ มอนสเตอร์) **อยู่ใน Roblox cloud** ไม่ได้อยู่ใน git เครื่องใหม่แค่ต้อง
1. ล็อกอิน Roblox Studio ด้วยบัญชีเดิม แล้วเปิด place เดิม
2. ติดตั้ง Blender + MCP สำหรับปั้นโมเดล
3. ให้ Claude Code ต่อกับทั้งสองโปรแกรม

git เก็บไว้แค่สคริปต์ Blender, โมเดลที่ export แล้ว, ภาพ ref และความจำของ Claude

---

## 0. ก่อนออกจากเครื่องเก่า (สำคัญมาก)
- [ ] ใน Roblox Studio เครื่องเก่า กด **Stop** (ถ้ากำลัง Play อยู่) แล้วกด **Ctrl+S** เพื่อเซฟ place ขึ้น Roblox
      ถ้าไม่เซฟ งานล่าสุดจะไม่ไปถึงเครื่องใหม่
- [ ] ปิด Studio เครื่องเก่า จะได้ไม่มีสองเครื่องแก้ place เดียวกันพร้อมกัน

## 1. โปรแกรมที่ต้องติดตั้ง
| โปรแกรม | ใช้ทำอะไร | หมายเหตุ |
|---|---|---|
| **Git** | ดึงโปรเจกต์ | https://git-scm.com |
| **Claude Code** | ตัวช่วยพัฒนา | CLI, desktop หรือ VS Code extension ก็ได้ ล็อกอินบัญชี Claude เดิม |
| **Roblox Studio** | ตัวเกม | ล็อกอิน **บัญชี Roblox เดิม** (เจ้าของ place) |
| **Blender 5.3** (หรือใหม่กว่า) | ปั้นโมเดล | https://www.blender.org — เครื่องเก่าใช้ 5.3 |
| **uv / uvx** | ใช้รัน Blender MCP server | `powershell -c "irm https://astral.sh/uv/install.ps1 \| iex"` |

## 2. ดึงโปรเจกต์
```bash
git clone https://github.com/justkiddingz/AETHERSPIRE-ONLINE.git "AETHERSPIRE ONLINE"
cd "AETHERSPIRE ONLINE"
```
แนะนำให้ clone ไปที่ `Desktop\AETHERSPIRE ONLINE` เหมือนเครื่องเก่า (ไม่บังคับ แต่ path ในความจำจะได้ตรงกัน)

## 3. Roblox Studio + Studio MCP
1. เปิด Roblox Studio แล้วล็อกอิน
2. เปิด place **AETHERSPIRE ONLINE** จาก Roblox (หน้า My Games/Experiences) **ไม่ใช่เปิดจากไฟล์**
   placeId `125960142708655`
3. เปิด **Assistant** → Settings → **MCP** แล้วเปิดใช้ MCP server ของ Studio
   ทำตามหน้าจอเพื่อเชื่อมกับ Claude Code (Studio จะบอกคำสั่งหรือ config ที่ต้องใช้)
4. ใน **Assistant Settings → MCP Permissions**:
   - เปิดสิทธิ์ **asset:read / asset:write** (ใช้อัปโหลดโมเดล)
   - เพิ่ม **approved upload directory**: `<โฟลเดอร์โปรเจกต์>\Assets\Blender`
     (ถ้าไม่เพิ่ม Claude จะอัปโหลดโมเดลจาก Blender ไม่ได้)
5. ตรวจสอบ: ใน Claude Code ให้ Claude เรียก `list_roblox_studios` ต้องเห็น "AETHERSPIRE ONLINE (placeId: 125960142708655)"

## 4. Blender + Blender MCP
1. ติดตั้ง add-on (ต้องมี uv ก่อน):
   ```bash
   uvx mcp-for-blender install-addon
   ```
2. เปิด Blender → Edit → Preferences → Add-ons → เปิด **"Interface: Blender MCP"**
3. ใน Blender sidebar (กด N) → แท็บ MCP → กด **Start MCP Server**
4. เพิ่ม Blender MCP ให้ Claude Code:
   ```bash
   claude mcp add blender -- uvx mcp-for-blender
   ```
5. ตรวจสอบ: ให้ Claude เรียก `get_addon_status` ต้องเห็นเวอร์ชัน Blender และ `up_to_date: true`
6. ไม่บังคับ: เปิด asset libraries/generators ใน add-on preferences ถ้าต้องการ (ตอนนี้ปิดหมด ซึ่งก็ทำงานได้ปกติ)

## 5. ทดสอบว่า Blender ใช้ได้
ให้ Claude รันสคริปต์ตัวอย่างใน Blender:
```python
p = r"<โฟลเดอร์โปรเจกต์>\Assets\Blender\scripts\bear_lowpoly.py"
exec(compile(open(p, encoding="utf-8").read(), p, "exec"), {"__name__": "__main__"})
```
ต้องได้หมี 3 สีใน Blender

## 6. ติดตั้งความจำของ Claude (ให้ Claude ทำเอง)
ความจำของ Claude ผูกกับ path ของโฟลเดอร์โปรเจกต์ ให้ Claude ทำดังนี้:
1. หาโฟลเดอร์ memory ของโปรเจกต์นี้บนเครื่องใหม่ (ดูจาก system prompt ส่วน "Memory" ซึ่งจะเป็น
   `~/.claude/projects/<path-ของโฟลเดอร์>/memory/`)
2. คัดลอกทุกไฟล์จาก `docs/claude-memory/` ไปไว้ในโฟลเดอร์นั้น (รวมถึง `MEMORY.md`)
3. ถ้าเครื่องใหม่ไม่ได้ใช้ path `C:\Users\taego\Desktop\AETHERSPIRE ONLINE` ให้แก้ path ในไฟล์ความจำให้ตรง
4. ไฟล์ `progress.md` เก่ากว่าหัวข้อ "Current state" ใน `CLAUDE.md` ให้ถือ CLAUDE.md เป็นข้อมูลล่าสุด

## 6b. เชื่อม Google Sheet (ตารางข้อมูลระบบ)
ตัวสคริปต์ใน Google Sheet ติดตั้งไว้แล้ว ไม่ต้องทำซ้ำ ที่เครื่องใหม่แค่สร้างไฟล์ลับ (ไฟล์นี้ไม่อยู่ใน git)
`tools/sheets/sheet.local.json`:
```json
{ "url": "<Web app URL ลงท้าย /exec>", "token": "<TOKEN ที่ตั้งใน SheetBridge.gs>" }
```
- **URL:** ดูได้ที่ Google Sheet → ส่วนขยาย → Apps Script → การทำให้ใช้งานได้ → จัดการการทำให้ใช้งานได้
- **TOKEN:** อยู่บรรทัด `const TOKEN = ...` ในหน้า Apps Script เดียวกัน
- ตรวจสอบ: `python tools/sheets/sheet.py list` ต้องได้ `{'ok': True, 'sheets': [...]}`

## 7. ตรวจขั้นสุดท้าย
- [ ] Studio เปิด place ได้ และกด Play แล้วเห็นหมู่บ้านใหม่ (น้ำพุ ธารน้ำ ต้นไม้) และ output ขึ้น `[Aetherspire] server ready`
- [ ] Claude เห็นทั้ง Roblox Studio MCP และ Blender MCP
- [ ] ความจำติดตั้งแล้ว (Claude ตอบได้ว่ามาตรฐานมอนสเตอร์คืออะไร)

## การทำงานข้ามเครื่องต่อจากนี้
- **ตัวเกม:** เซฟ (Ctrl+S) ก่อนสลับเครื่องเสมอ และอย่าเปิดแก้พร้อมกันสองเครื่อง
- **ไฟล์ใน repo** (สคริปต์ Blender, โมเดล): `git pull` ก่อนเริ่ม และ `git add/commit/push` ก่อนสลับเครื่อง
- **ความจำ Claude:** ถ้าความจำมีการเปลี่ยน ให้ Claude คัดลอกกลับมาที่ `docs/claude-memory/` แล้ว commit ด้วย
