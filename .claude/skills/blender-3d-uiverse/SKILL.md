---
name: blender-3d-uiverse
description: Blender 3D UIverse skill (v3) - turn reference images of a character, creature, pet or prop into a clean, Roblox-ready 3D model in Blender. A free LOCAL image-to-3D model (Hunyuan3D-2) makes the base shape; Claude then cleans it, splits it into colourable parts (body, eyes, teeth, tongue, nose, claws...), gives it clean low-poly topology (one face per flat side, like Tripo's smart low poly / retopology) and exports one FBX with a mesh per part for Roblox Studio. Use when the user types /blender-3d-uiverse, says "Blender 3D UIverse" or "use the blender skill", or asks to make a 3D / Roblox model from reference images or a reference sheet.
---

# Blender 3D UIverse: reference images → clean, part-split Roblox model

Hand-placing primitives with bpy makes lumpy "AI blob" models. This skill does it differently:

1. A **local image-to-3D model** (Hunyuan3D-2 mini-turbo, free, runs on your GPU) makes the real sculpted shape from your best reference view.
2. **Claude in Blender** cleans that shape up for games: orientation, scale in studs, floor contact, normals and floaters.
3. **Parts:** Claude splits the mesh into the parts people want to colour (body, eyes, teeth, tongue, nose, claws…). It reads the parts off the reference image, plus exact areas it measures on coordinate-grid renders.
4. **Clean topology:** each flat side becomes one face, so the wireframe looks hand-made instead of a dense AI triangle soup.
5. It exports **one FBX with one mesh per part**. Each part is coloured in Roblox Studio.

## Requirements (tell the user if any are missing)

- **Blender 4.2+**, with the Blender MCP connector enabled in Claude (Settings → Connectors → Blender) or a socket add-on that executes Python.
- **Hunyuan3D-2 WinPortable** (YanWenKun build) with the `tencent/Hunyuan3D-2mini` weights downloaded.
  - Default path is `E:\AI\Hunyuan3D2_WinPortable`. Override it with the `HY3D_ROOT` environment variable.
- **An NVIDIA GPU with 8 GB+ VRAM.** On 12 GB, one generation takes about 1–2 minutes.
- **Normal Python with Pillow**, only for `grid_overlay.py`.
- Hunyuan3D is under the Tencent Hunyuan Community licence. Remind users to check it before commercial use.

All Blender scripts run **inside Blender** (MCP execute tool). Set the listed globals first, then `exec(open(r"<skill>/scripts/<file>.py", encoding="utf-8").read())`.

## Workflow

### 1. Pick the input image
- Choose the **single clearest full-body view** from the sheet. Front-3/4 is best; a clean front view is next best.
- Crop it to the subject with a little margin, at least 512 px on the long side.
- Never feed the whole multi-view sheet. Keep the other views for checking and for the palette (the sheet's hex codes).

### 2. Generate the shape (about 1–2 min)
```
"%HY3D_ROOT%\python_standalone\python.exe" -s scripts/hy3d_shape.py <input.png> <out>/<Name>_raw.glb --seed 1234 --octree 512
```
- Run it in the background.
- It also saves `<Name>_raw_nobg.png`, which step 5 needs.
- For blocky or voxel styles, use `--octree 512` for sharper edges.
- If the result is broken (missing limbs, a blob for a face), rerun with seeds 7 and 42 and keep the best.

### 3. Clean up in Blender — `blender_cleanup.py`
```python
GLB = r"<out>/<Name>_raw.glb"; NAME = "<Name>"; HEIGHT = 6.0; TRIS = 0; FLIP = False
```
- The model goes into its own `COL_<Name>` collection.
- The long axis is turned to Y with the head toward −Y. It is sat on the floor, scaled to `HEIGHT` studs, and the normals are fixed.
- **Floaters** (loose chips under 25 % of the main island, `MIN_ISLAND`) are removed.
- `TRIS = 0` keeps full detail for the parts step. Set `TRIS = 15000` only if you want the old single-mesh output, then skip to step 8.

### 4. Check it against the reference — `render_check.py`
- Set `NAME`, `OUT`, `TAG = "clay"`.
- It renders 3/4, side, front, back, head and feet views.
- If the model faces backwards, rerun step 3 with `FLIP = True`.
- If proportions are wrong, go back to step 2 with another seed. Don't hand-sculpt over it.

### 5. Measure the parts — `ortho_views.py` + `grid_overlay.py`
- Run `ortho_views.py` for the head, with `NAME`, `OUT`, `CENTER` (around the head), `SIZE` (~0.5× the height) and `VIEWS = ["front", "side"]`.
- Run it again for the feet: `CENTER = (0, 0, 0.5)`, `SIZE` ≈ the body length, `VIEWS = ["bottom"]`. The calls add up in one JSON.
- Then run `python scripts/grid_overlay.py <OUT>` with normal Python.
- Open `ortho_*_grid.png`. The red lines are every 1 stud and the blue lines every 0.2 studs. In the front and side views, up is +Z. In the bottom view, the top of the image is the front (−Y).
- Read off a box (x / |x| / y / z ranges) for each small part: eyes, nose, each fang, mouth, toe blocks.

### 6. Make the parts — `project_parts.py`
- Set `NAME`, `IMAGE` (the `_nobg.png`) and `PARTS`. Copy the format from `examples/voxel_bear_parts.py`.
- The first part is the base (e.g. Body). Later entries win.
- `"mode": "color"`: a face joins the part when the image colour projected onto it is closest to that part's hex. Use this for big painted areas like a chest bib, and **always limit it with a box**. Without a box, studio lighting and rim light in AI renders create false patches.
- `"mode": "box"`: every face in the box joins the part. Use this for eyes, teeth, tongue/mouth, nose and claws.
- Box keys: `x y z ax(|x|, both sides) nx ny nz (face normal)`.
- The camera that matches the image is found automatically (`VIEW = None`). Hidden faces copy the mirror side (`SYMMETRIC`).
- Check the result with `render_check.py` (`TAG = "parts"`). Adjust the boxes and rerun until each part sits exactly where it does on the sheet.

### 7. Clean topology — `clean_topology.py`
- `MODE = "planar"` (default, best for blocky / voxel / low-poly / props) decimates to `TRIS` (≈4500), then merges each flat side into one face (Limited Dissolve, `ANGLE` ≈ 12°).
  - Part borders are kept.
  - The bear went from 37,742 tris to 1,803 faces (3,558 tris).
  - Raise `ANGLE` or lower `TRIS` for fewer lines. Lower them if fangs or toes start to melt.
- `MODE = "quad"` is for smooth or organic characters that will be rigged. It runs a QuadriFlow all-quad remesh (`QUADS` ≈ 3000) with even edge loops.
  - It rounds off small sharp bits, so check the teeth and claws.
- This is the local equivalent of Tripo's "smart low poly" / retopology step. Nothing is uploaded anywhere.
- Render with `WIRE = True` to show the user the edges.

### 8. Export — `export_parts_fbx.py`
- Set `NAME` and `OUT`.
- `<Name>_Low` is split into `<Name>_<Part>` meshes. All parts share the floor-centre origin, so they line up.
- It writes `<OUT>/<Name>_Parts.fbx`: triangulated, 1 Blender unit = 1 stud, flat shaded.
- Save the .blend too, which keeps the clean faces.
- If no parts are wanted, use `export_roblox_fbx.py` (single mesh) after step 3 with `TRIS = 15000`.

### 9. In Roblox Studio
- Import with File → Import 3D. Each part arrives as its own MeshPart; colour each one with the palette from the sheet (give the user the hex codes).
- **Studs (optional):** upload `assets/studs_overlay.png`, then run `scripts/roblox_studs.luau` with the model selected. Hunyuan meshes have no UVs, so this uses Textures, not a MaterialVariant.

## Rules

- Be honest about who made what. The image-to-3D step (Hunyuan3D) makes the base shape. Claude does the cleanup, parts, topology and export. Never present a downloaded or pre-made model as generated.
- Keep the user's existing Blender scene untouched: work only in `COL_<Name>`.
- Front = −Y, origin at the floor centre, ≤ 20k tris per part (aim for under 5k total for game props or pets).
- Show the user check renders (parts colours plus wireframe) before calling it done.
