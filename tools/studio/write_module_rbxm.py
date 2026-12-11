"""Write a ModuleScript as a minimal binary .rbxm (uncompressed chunks) so a big Lua source can be uploaded as a Model asset
(Open Cloud refuses .rbxmx) and loaded in Studio with InsertService:LoadAsset. Usage: py write_module_rbxm.py <name> <source.lua> <out.rbxm>"""
import struct, sys

def s(b):
    return struct.pack("<I", len(b)) + b

def zz(x):
    return ((x << 1) ^ (x >> 31)) & 0xFFFFFFFF

def refs(vals):  # interleaved, zigzag, cumulative-difference int32 array
    prev, raw = 0, []
    for v in vals:
        raw.append(zz(v - prev))
        prev = v
    bs = [struct.pack(">I", r) for r in raw]
    return b"".join(bytes(b[i] for b in bs) for i in range(4))

def chunk(name, data):
    return name + struct.pack("<III", 0, len(data), 0) + data

name, src, out = sys.argv[1], open(sys.argv[2], "rb").read(), sys.argv[3]
body = b"<roblox!\x89\xff\r\n\x1a\n" + struct.pack("<HII", 0, 1, 1) + b"\0" * 8
body += chunk(b"INST", struct.pack("<I", 0) + s(b"ModuleScript") + b"\0" + struct.pack("<I", 1) + refs([0]))
body += chunk(b"PROP", struct.pack("<I", 0) + s(b"Name") + b"\x01" + s(name.encode()))
body += chunk(b"PROP", struct.pack("<I", 0) + s(b"Source") + b"\x01" + s(src))
body += chunk(b"PRNT", b"\0" + struct.pack("<I", 1) + refs([0]) + refs([-1]))
body += chunk(b"END\0", b"</roblox>")
open(out, "wb").write(body)
print(out, len(body))
