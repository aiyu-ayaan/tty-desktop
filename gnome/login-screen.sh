#!/usr/bin/env bash
# Login screen (GDM greeter) in the tty-mocha look: GRUB/Plymouth wallpaper once per monitor (tty-greeter extension),
# dark style, purple accent, JetBrains Mono, Papirus-Dark icons. Root; safe to re-run. Takes effect at the next logout or reboot.
#   pkexec bash ~/ai/gnome/login-screen.sh          install
#   pkexec bash ~/ai/gnome/login-screen.sh --undo   back to the stock greeter
set -euo pipefail

[ "$(id -u)" = 0 ] || { echo "run as root: pkexec bash ~/ai/gnome/login-screen.sh" >&2; exit 1; }

here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
conf=/usr/share/gdm/dconf/95-tty-mocha-settings # drop-in next to 90-debian-settings, as that file asks
bg=/usr/share/backgrounds/tty-mocha.png
ext=/usr/share/gnome-shell/extensions/tty-greeter@aiyu.local
fonts=/usr/local/share/fonts/tty-mocha # shared with plymouth/apply.sh

if [ "${1:-}" = "--undo" ]; then
  rm -f "$conf" "$bg"
  rm -rf "${ext:?}"
  /usr/share/gdm/generate-config
  echo "restored the stock login screen (log out to see it)."
  exit 0
fi

src="$here/../grub/theme/tty-mocha/background.png"
[ -f "$src" ] || { echo "missing $src (run grub/build-assets.py)" >&2; exit 1; }
install -m644 "$src" "$bg"

# Wallpaper per monitor: the greeter loads system extensions that list the gdm session mode.
install -d "$ext"
install -m644 "$here/extensions/tty-greeter@aiyu.local/"* "$ext/"

# JetBrains Mono must be system-wide: the greeter runs as user gdm and cannot read ~/.fonts.
user_home=$(getent passwd "${PKEXEC_UID:-${SUDO_UID:-0}}" | cut -d: -f6)
mkdir -p "$fonts"
for f in JetBrainsMono-Regular.ttf JetBrainsMono-Bold.ttf; do
  [ -f "$fonts/$f" ] || cp "$user_home/.fonts/$f" "$fonts/" 2>/dev/null ||
    echo "warning: $f not found in $user_home/.fonts, greeter keeps the Ubuntu font" >&2
done
fc-cache -f >/dev/null

cat > "$conf" <<EOF
# Managed by gnome/login-screen.sh (tty-mocha login screen). Undo: pkexec bash ~/ai/gnome/login-screen.sh --undo
[org/gnome/desktop/interface]
color-scheme='prefer-dark'
accent-color='purple'
font-name='JetBrains Mono 11'
monospace-font-name='JetBrains Mono 11'
document-font-name='JetBrains Mono 11'
icon-theme='Papirus-Dark'

[org/gnome/shell]
enabled-extensions=['tty-greeter@aiyu.local']

# No background-picture-uri: Ubuntu paints it once across every monitor. tty-greeter draws one per monitor.
[com/ubuntu/login-screen]
background-color='#11111b'
EOF
chmod 644 "$conf"
/usr/share/gdm/generate-config
echo "installed. Log out (or reboot) to see the new login screen."
