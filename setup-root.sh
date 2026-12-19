#!/usr/bin/env bash
# Every root kit of the tty-mocha look, one polkit prompt: GRUB theme, Plymouth splash, login screen.
#   pkexec bash ~/ai/setup-root.sh          install all three
#   pkexec bash ~/ai/setup-root.sh --undo   remove all three
# perf/apply.sh stays separate: it asks questions (mitigations) and is not part of the look.
set -euo pipefail

[ "$(id -u)" = 0 ] || { echo "run as root: pkexec bash ~/ai/setup-root.sh" >&2; exit 1; }
case "${1:-}" in ""|--undo) ;; *) echo "usage: pkexec bash ~/ai/setup-root.sh [--undo]" >&2; exit 1;; esac

here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
failed=()
for kit in grub/apply.sh plymouth/apply.sh gnome/login-screen.sh; do
  echo "== $kit ${1:-}"
  bash "$here/$kit" ${1:+"$1"} || failed+=("$kit") # keep going: one kit failing should not block the others
done

if [ ${#failed[@]} -gt 0 ]; then
  echo "failed: ${failed[*]}" >&2
  exit 1
fi
echo "done. Reboot to see GRUB and the splash; the login screen shows at the next logout."
