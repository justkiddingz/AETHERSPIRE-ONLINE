/**
 * Aetherspire Online - Sheet bridge (Google Apps Script, bound to the design spreadsheet).
 * Lets Claude Code read / write whole tabs over HTTPS. Every request must carry the secret TOKEN.
 *
 * Setup (once): Extensions > Apps Script > paste this file > change TOKEN > Deploy > New deployment >
 *   type "Web app", Execute as: Me, Who has access: Anyone > Deploy > copy the Web app URL.
 *
 * POST body (JSON):
 *   { "token": "...", "action": "write", "sheet": "Monsters", "rows": [["Name","HP"],["Slime",60]], "note": "optional" }
 *     -> replaces the whole tab (creates it if missing), bolds + freezes the header row, auto-sizes columns
 *   { "token": "...", "action": "read",  "sheet": "Monsters" }   -> { ok, rows }
 *   { "token": "...", "action": "list" }                        -> { ok, sheets: [names] }
 *   { "token": "...", "action": "delete", "sheet": "Old" }
 */
const TOKEN = 'CHANGE-ME-to-a-long-random-secret'; // real value lives only in the Apps Script editor + tools/sheets/sheet.local.json

function doPost(e) {
  try {
    const req = JSON.parse(e.postData.contents);
    if (req.token !== TOKEN) return out({ ok: false, error: 'bad token' });
    const ss = SpreadsheetApp.getActiveSpreadsheet();
    switch (req.action) {
      case 'list':
        return out({ ok: true, sheets: ss.getSheets().map(s => s.getName()) });
      case 'read': {
        const sh = ss.getSheetByName(req.sheet);
        if (!sh) return out({ ok: false, error: 'no sheet ' + req.sheet });
        return out({ ok: true, rows: sh.getDataRange().getValues() });
      }
      case 'write': {
        const rows = req.rows || [];
        let sh = ss.getSheetByName(req.sheet) || ss.insertSheet(req.sheet);
        sh.clear();
        if (rows.length) {
          const width = Math.max.apply(null, rows.map(r => r.length));
          const grid = rows.map(r => r.concat(Array(width - r.length).fill('')));
          sh.getRange(1, 1, grid.length, width).setValues(grid);
          sh.getRange(1, 1, 1, width).setFontWeight('bold').setBackground('#dbe7ff');
          sh.setFrozenRows(1);
          sh.autoResizeColumns(1, width);
        }
        if (req.note) sh.getRange(1, 1).setNote(req.note);
        return out({ ok: true, sheet: req.sheet, rows: rows.length });
      }
      case 'delete': {
        const sh = ss.getSheetByName(req.sheet);
        if (sh) ss.deleteSheet(sh);
        return out({ ok: true });
      }
    }
    return out({ ok: false, error: 'unknown action' });
  } catch (err) {
    return out({ ok: false, error: String(err) });
  }
}

function out(obj) {
  return ContentService.createTextOutput(JSON.stringify(obj)).setMimeType(ContentService.MimeType.JSON);
}
