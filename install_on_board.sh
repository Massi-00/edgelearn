#!/bin/sh
# Installe Python 3.11 + NumPy/SciPy/River dans /data/py311 (persistant).
set -e
P=/data/py311
S=$P/src
cd "$S"

# 1) téléchargements (la carte a internet)
cd debs;   while read u; do [ -n "$u" ] && [ ! -f "$(basename "$u")" ] && wget -q "$u"; done < ../urls_debs.txt;   cd ..
cd wheels; while read u; do [ -n "$u" ] && [ ! -f "$(basename "$u")" ] && wget -q "$u"; done < ../urls_wheels.txt; cd ..
( cd debs && grep '\.deb$' ../md5s.txt | md5sum -c -s ) && ( cd wheels && grep '\.whl$' ../md5s.txt | md5sum -c -s ) && echo MD5_OK

# 2) extraction des .deb dans $P/root
rm -rf "$P/root" "$P/venv"; mkdir -p "$P/root" /tmp/debx
for d in debs/*.deb; do
  rm -rf /tmp/debx/*; ( cd /tmp/debx && ar x "$S/$d" )
  xz -dc /tmp/debx/data.tar.xz | tar x -C "$P/root"
done
rm -rf /tmp/debx "$P/root/usr/share/doc" "$P/root/usr/share/man"
python3 "$S/fix_execstack.py" "$P/root"
# Bibliothèques déjà fournies par le système (souvent plus récentes) : on garde celles du système,
# sinon LD_LIBRARY_PATH casse systemctl/ssh quand l'env est activé.
mkdir -p "$P/libs_doublons"
for f in "$P"/root/lib/arm-linux-gnueabihf/* "$P"/root/usr/lib/arm-linux-gnueabihf/*; do
  [ -d "$f" ] && continue; b=$(basename "$f")
  if [ -e "/lib/$b" ] || [ -e "/usr/lib/$b" ]; then mv "$f" "$P/libs_doublons/"; fi
done

LIBS="$P/root/lib/arm-linux-gnueabihf:$P/root/usr/lib/arm-linux-gnueabihf:$P/root/usr/lib/arm-linux-gnueabihf/openblas-pthread"
echo "export LD_LIBRARY_PATH=$LIBS\${LD_LIBRARY_PATH:+:\$LD_LIBRARY_PATH}" > "$P/env.sh"
. "$P/env.sh"

# 3) venv + pip + paquets
"$P/root/usr/bin/python3.11" -m venv --without-pip "$P/venv"
PIPW=$(ls wheels/pip-*.whl)
"$P/venv/bin/python" "$PIPW/pip" install -q --no-index "$PIPW"
"$P/venv/bin/python" -m pip install -q --no-index --find-links wheels numpy scipy river
python3 "$S/fix_execstack.py" "$P/venv/lib"

# 4) script d'activation : . /data/py311/activate
printf '. %s/env.sh\n. %s/venv/bin/activate\n' "$P" "$P" > "$P/activate"
echo INSTALL_OK
