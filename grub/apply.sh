#!/usr/bin/env bash
# Install the tty-mocha Catppuccin Mocha GRUB 2 theme (root). Safe to re-run. See grub/README.md.
#   pkexec bash ~/ai/grub/apply.sh                          install theme + 1920x1080,auto gfxmode
#   pkexec bash ~/ai/grub/apply.sh --gfxmode 2560x1440,auto override GRUB resolution
#   pkexec bash ~/ai/grub/apply.sh --timeout 5              also override menu timeout (seconds)
#   pkexec bash ~/ai/grub/apply.sh --undo                   remove theme and drop-in config
set -euo pipefail

if [ "${1:-}" = "-h" ] || [ "${1:-}" = "--help" ]; then
  sed -n '2,6p' "$0" | sed 's/^# \?//'
  exit 0
fi

[ "$(id -u)" = 0 ] || { echo "run as root: pkexec bash ~/ai/grub/apply.sh" >&2; exit 1; }

SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
THEME_NAME="tty-mocha"
THEME_SRC="$SCRIPT_DIR/theme/$THEME_NAME"
THEME_DST="/boot/grub/themes/$THEME_NAME"
DROPIN_DIR="/etc/default/grub.d"
DROPIN="$DROPIN_DIR/90-tty-theme.cfg"

GFXMODE="1920x1080,auto"
TIMEOUT_OVERRIDE=""
ACTION="install"

while [ $# -gt 0 ]; do
  case "$1" in
    --undo)
      ACTION="undo"
      shift
      ;;
    --gfxmode)
      GFXMODE="${2:?--gfxmode requires a value (e.g. 1920x1080,auto)}"
      shift 2
      ;;
    --timeout)
      TIMEOUT_OVERRIDE="${2:?--timeout requires seconds (e.g. 5)}"
      shift 2
      ;;
    -h|--help)
      sed -n '2,6p' "$0" | sed 's/^# \?//'
      exit 0
      ;;
    *)
      echo "unknown option: $1" >&2
      exit 1
      ;;
  esac
done

rebuild_grub_cfg() {
  if command -v update-grub >/dev/null 2>&1; then
    update-grub
  elif command -v grub-mkconfig >/dev/null 2>&1; then
    grub-mkconfig -o /boot/grub/grub.cfg
  else
    echo "neither update-grub nor grub-mkconfig found" >&2
    exit 1
  fi
}

if [ "$ACTION" = "undo" ]; then
  rm -f "$DROPIN"
  rm -rf "$THEME_DST"
  rebuild_grub_cfg
  echo "reverted GRUB to default look (reboot to verify)."
  exit 0
fi

[ -f "$THEME_SRC/theme.txt" ] || { echo "missing theme at $THEME_SRC/theme.txt" >&2; exit 1; }

mkdir -p /boot/grub/themes "$DROPIN_DIR"
rm -rf "$THEME_DST"
cp -a "$THEME_SRC" "$THEME_DST"
chown -R root:root "$THEME_DST"
chmod -R a+rX "$THEME_DST"

{
  echo "# Managed by grub/apply.sh (tty-mocha Catppuccin Mocha GRUB theme)."
  echo "# Revert with: pkexec bash ~/ai/grub/apply.sh --undo"
  echo "GRUB_THEME=\"$THEME_DST/theme.txt\""
  echo "GRUB_GFXMODE=\"$GFXMODE\""
  echo "GRUB_GFXPAYLOAD_LINUX=\"keep\""
  echo "GRUB_TERMINAL_OUTPUT=\"gfxterm\""
  if [ -n "$TIMEOUT_OVERRIDE" ]; then
    echo "GRUB_TIMEOUT=\"$TIMEOUT_OVERRIDE\""
  fi
} > "$DROPIN"
chmod 644 "$DROPIN"

rebuild_grub_cfg

echo
echo "Installed theme: $THEME_DST"
echo "Config drop-in:  $DROPIN"
echo "done. Reboot to see the new GRUB boot menu."
