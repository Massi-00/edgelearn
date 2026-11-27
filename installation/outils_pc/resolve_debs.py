"""Resolve Debian bookworm armhf dependency closure and download .deb files."""
import lzma, re, sys, os, urllib.request

ROOTS = ["python3.11-minimal", "libpython3.11-minimal", "libpython3.11-stdlib", "python3.11",
         "libopenblas0-pthread", "libgfortran5"]
# provided by the board's own glibc / gcc runtime
SKIP = {"libc6", "libgcc-s1", "libstdc++6", "libcrypt1", "debconf", "dpkg", "tzdata",
        "media-types", "mailcap", "mime-support", "libopenblas0", "init-system-helpers",
        "debconf-2.0", "readline-common", "libpython3.11-testsuite", "python3.11-venv"}

here = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "cache")  # debs, Packages.xz, archive
pk = {}
cur = {}
for line in lzma.open(os.path.join(here, "Packages.xz"), "rt", encoding="utf-8"):
    line = line.rstrip("\n")
    if not line:
        if cur: pk.setdefault(cur["Package"], cur)
        cur = {}
    elif not line.startswith(" ") and ":" in line:
        k, v = line.split(":", 1); cur[k] = v.strip()
provides = {}
for n, p in pk.items():
    for pr in p.get("Provides", "").split(","):
        pr = pr.strip().split(" ")[0]
        if pr: provides.setdefault(pr, n)

todo, seen = list(ROOTS), set()
while todo:
    n = todo.pop()
    if n in seen or n in SKIP: continue
    if n not in pk:
        if n in provides: n = provides[n]
        else: print("MISSING", n); continue
    if n in seen or n in SKIP: continue
    seen.add(n)
    deps = pk[n].get("Depends", "") + "," + pk[n].get("Pre-Depends", "")
    for alt in deps.split(","):
        alt = alt.strip()
        if not alt: continue
        first = re.split(r"[ (|:]", alt.split("|")[0].strip())[0]
        todo.append(first)

os.makedirs(os.path.join(here, "debs"), exist_ok=True)
for n in sorted(seen):
    fn = pk[n]["Filename"]
    out = os.path.join(here, "debs", os.path.basename(fn))
    print(n, pk[n]["Version"])
    if not os.path.exists(out):
        urllib.request.urlretrieve("http://deb.debian.org/debian/" + fn, out)
