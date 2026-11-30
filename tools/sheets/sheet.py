"""
Push / pull whole tabs of the Aetherspire design spreadsheet through the Apps Script bridge (SheetBridge.gs).
Config (secret, not in git): tools/sheets/sheet.local.json = {"url": "...", "token": "..."}

  python sheet.py list
  python sheet.py read  <Tab>
  python sheet.py write <Tab> <file.json>     # file = {"rows": [[...], ...], "note": "optional"}
  python sheet.py push  <tables.json>          # file = {"<Tab>": {"rows": [...], "note": "..."}, ...}
  python sheet.py delete <Tab>
"""
import json, os, sys, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
CFG = json.load(open(os.path.join(HERE, "sheet.local.json"), encoding="utf-8"))


def call(payload):
    payload = dict(payload, token=CFG["token"])
    req = urllib.request.Request(CFG["url"], data=json.dumps(payload).encode("utf-8"),
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=60) as r:  # urllib follows the 302 with a GET, as Apps Script expects
        return json.loads(r.read().decode("utf-8"))


def main(a):
    if a[0] == "list":
        print(call({"action": "list"}))
    elif a[0] == "read":
        print(json.dumps(call({"action": "read", "sheet": a[1]}), ensure_ascii=False, indent=1))
    elif a[0] == "write":
        d = json.load(open(a[2], encoding="utf-8"))
        print(call({"action": "write", "sheet": a[1], "rows": d["rows"], "note": d.get("note", "")}))
    elif a[0] == "push":
        for tab, d in json.load(open(a[1], encoding="utf-8")).items():
            print(tab, call({"action": "write", "sheet": tab, "rows": d["rows"], "note": d.get("note", "")}))
    elif a[0] == "delete":
        print(call({"action": "delete", "sheet": a[1]}))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main(sys.argv[1:])
