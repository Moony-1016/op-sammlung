#!/bin/sh
# Neue App-Version setzen: Home-Bildschirm-Apps laden sich dann beim nächsten Öffnen neu.
V=$(date +%Y%m%d-%H%M)
sed -i "s/const APPV='[^']*'/const APPV='$V'/" index.html
printf '{"v":"%s"}\n' "$V" > version.json
echo "Version $V"
