"""Merge Debian armhf .deb files into one tar.gz (root/ prefix) for the board.
Clears the executable flag of PT_GNU_STACK in every ELF (needed for OpenBLAS on recent glibc)."""
import os, io, tarfile, struct, glob

here = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "cache")  # debs, Packages.xz, archive

def ar_members(path):
    data = open(path, "rb").read()
    assert data[:8] == b"!<arch>\n"
    off = 8
    while off < len(data):
        hdr = data[off:off + 60]
        name = hdr[:16].decode().strip().rstrip("/")
        size = int(hdr[48:58])
        yield name, data[off + 60: off + 60 + size]
        off += 60 + size + (size & 1)

def fix_stack(b):
    if b[:4] != b"\x7fELF" or b[4] != 1:  # ELF32 only
        return b, False
    b = bytearray(b)
    phoff, = struct.unpack_from("<I", b, 28)
    phentsize, phnum = struct.unpack_from("<HH", b, 42)
    changed = False
    for i in range(phnum):
        o = phoff + i * phentsize
        ptype, = struct.unpack_from("<I", b, o)
        if ptype == 0x6474E551:  # PT_GNU_STACK
            flags, = struct.unpack_from("<I", b, o + 24)
            if flags & 1:
                struct.pack_into("<I", b, o + 24, flags & ~1); changed = True
    return bytes(b), changed

out = tarfile.open(os.path.join(here, "py311-root.tar.gz"), "w:gz")
seen = set()
for deb in sorted(glob.glob(os.path.join(here, "debs", "*.deb"))):
    for name, blob in ar_members(deb):
        if not name.startswith("data.tar"):
            continue
        src = tarfile.open(fileobj=io.BytesIO(blob), mode="r:*")
        for m in src:
            n = m.name.lstrip("./")
            if not n or n.startswith("usr/share/doc") or n.startswith("usr/share/man"):
                continue
            m.name = "root/" + n
            if m.islnk():
                m.linkname = "root/" + m.linkname.lstrip("./")
            if m.name in seen and m.isdir():
                continue
            seen.add(m.name)
            if m.isfile():
                data = src.extractfile(m).read()
                data, ch = fix_stack(data)
                if ch:
                    print("execstack cleared:", n)
                m.size = len(data)
                out.addfile(m, io.BytesIO(data))
            else:
                out.addfile(m)
out.close()
print("ok", os.path.getsize(os.path.join(here, "py311-root.tar.gz")))
