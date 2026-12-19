#!/usr/bin/env bash
# Install the tty-mocha Plymouth boot splash (root). Safe to re-run. See plymouth/README.md.
#   pkexec bash ~/ai/plymouth/apply.sh          install and make it the default splash
#   pkexec bash ~/ai/plymouth/apply.sh --undo   restore the stock splash
set -euo pipefail

[ "$(id -u)" = 0 ] || { echo "run as root: pkexec bash ~/ai/plymouth/apply.sh" >&2; exit 1; }

here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
dst=/usr/share/plymouth/themes/tty-mocha
fonts=/usr/local/share/fonts/tty-mocha
hook=/etc/initramfs-tools/hooks/tty-mocha-fonts

if [ "${1:-}" = "--undo" ]; then
  update-alternatives --remove default.plymouth "$dst/tty-mocha.plymouth" 2>/dev/null || true
  rm -rf "${dst:?}" "${fonts:?}" "$hook"
  fc-cache -f >/dev/null
  update-initramfs -u
  echo "restored the stock splash (reboot to verify)."
  exit 0
fi

grub="$here/../grub/theme/tty-mocha"
[ -f "$grub/background.png" ] || { echo "missing $grub/background.png (run grub/build-assets.py)" >&2; exit 1; }

mkdir -p "$dst"
cp "$here"/tty-mocha/* "$dst/"
cp "$grub/background.png" "$grub/bottombar.png" "$grub/topbar_badge.png" "$dst/"
chmod -R a+rX "$dst"

# JetBrains Mono from the invoking user's ~/.fonts, so plymouth (and the initramfs) can render it.
user_home=$(getent passwd "${PKEXEC_UID:-${SUDO_UID:-0}}" | cut -d: -f6)
mkdir -p "$fonts"
for f in JetBrainsMono-Regular.ttf JetBrainsMono-Bold.ttf; do
  if [ -f "$user_home/.fonts/$f" ]; then cp "$user_home/.fonts/$f" "$fonts/"
  else echo "warning: $user_home/.fonts/$f not found, splash text falls back to Ubuntu Mono" >&2; fi
done
fc-cache -f >/dev/null

cat > "$hook" <<'HOOK'
#!/bin/sh
# Managed by plymouth/apply.sh: ship JetBrains Mono for the tty-mocha splash.
[ "$1" = prereqs ] && exit 0
mkdir -p "${DESTDIR}/usr/local/share/fonts/tty-mocha"
cp -a /usr/local/share/fonts/tty-mocha/. "${DESTDIR}/usr/local/share/fonts/tty-mocha/"
fc-cache -s -y "${DESTDIR}" >/dev/null 2>&1 || true
HOOK
chmod 755 "$hook"

update-alternatives --install /usr/share/plymouth/themes/default.plymouth default.plymouth "$dst/tty-mocha.plymouth" 200
update-alternatives --set default.plymouth "$dst/tty-mocha.plymouth"
update-initramfs -u
echo "installed $dst. Reboot to see it."
