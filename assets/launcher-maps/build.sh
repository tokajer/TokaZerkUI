#!/bin/bash
# Packs the start script as an AppImage: build.sh ICON.png RUNTIME_SOURCE.appimage OUTPUT
# The AppImage runtime (MIT licence) is taken from an existing AppImage.
set -euo pipefail
here=$(dirname "$(readlink -f "$0")"); icon=$1 from=$2 out=$3
work=$(mktemp -d); trap 'rm -rf "${work:?}"' EXIT
mkdir "$work/app"; chmod 755 "$work/app"
install -m755 "$here/eden-launcher-tokazerk" "$work/app/AppRun"
install -m644 "$icon" "$work/app/eden-launcher-tokazerk.png"
ln -s eden-launcher-tokazerk.png "$work/app/.DirIcon"
cat > "$work/app/eden-launcher-tokazerk.desktop" <<D
[Desktop Entry]
Type=Application
Name=Eden Launcher TokaZerk
Comment=Eden DAoC Launcher with the TokaZerk maps
Exec=AppRun
Icon=eden-launcher-tokazerk
Terminal=false
Categories=Game;
X-AppImage-Version=1.0.0
D
desktop-file-validate "$work/app/eden-launcher-tokazerk.desktop"
head -c "$("$from" --appimage-offset)" "$from" > "$work/out"
mksquashfs "$work/app" "$work/fs" -root-owned -noappend -comp zstd -quiet -no-progress
cat "$work/fs" >> "$work/out"; chmod 755 "$work/out"; mv "$work/out" "$out"
