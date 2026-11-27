"""Clear PF_X of PT_GNU_STACK in ELF32 shared objects (recent glibc refuses executable-stack libs).
Usage: python3 fix_execstack.py DIR..."""
import os, struct, sys

def fix(path):
    with open(path, "r+b") as f:
        b = f.read(52)
        if len(b) < 52 or b[:4] != b"\x7fELF" or b[4] != 1:
            return
        phoff, = struct.unpack_from("<I", b, 28)
        phentsize, phnum = struct.unpack_from("<HH", b, 42)
        for i in range(phnum):
            o = phoff + i * phentsize
            f.seek(o); ph = f.read(32)
            if struct.unpack_from("<I", ph, 0)[0] == 0x6474E551:
                flags, = struct.unpack_from("<I", ph, 24)
                if flags & 1:
                    f.seek(o + 24); f.write(struct.pack("<I", flags & ~1))
                    print("execstack cleared:", path)

for d in sys.argv[1:]:
    for root, _, files in os.walk(d):
        for n in files:
            p = os.path.join(root, n)
            if ".so" in n and not os.path.islink(p):
                fix(p)
