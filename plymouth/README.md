# Plymouth kit (`tty-mocha`)

Boot splash that continues the [GRUB `tty-mocha` theme](../grub/README.md): same darkened wallpaper, the same
bottom statusline (mauve `BOOT` badge, boot status, percent, 2 px mauve progress line on its top edge), and a shell
prompt under the logo, `aiyu@tty-desktop:~$ systemctl start graphical.target` with a blinking block cursor. On
shutdown it reads `systemctl poweroff` / `systemctl reboot`. A disk-unlock prompt looks like the tty polkit
dialog: `[sudo] <prompt>: ****`. Needs root.

```bash
pkexec bash ~/ai/plymouth/apply.sh          # install, make it the default splash, rebuild the initramfs
pkexec bash ~/ai/plymouth/apply.sh --undo   # back to the stock Ubuntu splash
```

Reboot to see it. The kernel command line must contain `splash` (Ubuntu's default).

## What `apply.sh` installs

| Path | Purpose |
|---|---|
| `/usr/share/plymouth/themes/tty-mocha/` | `tty-mocha.plymouth`, `tty-mocha.script`, bar images, and `background.png` / `bottombar.png` / `topbar_badge.png` copied from `grub/theme/tty-mocha/` |
| `/usr/local/share/fonts/tty-mocha/` | JetBrains Mono Regular and Bold from your `~/.fonts` |
| `/etc/initramfs-tools/hooks/tty-mocha-fonts` | Copies those fonts into the initramfs (Ubuntu's hook ships only the Ubuntu fonts) |
| `default.plymouth` alternative | Points at `tty-mocha.plymouth` (priority 200), then `update-initramfs -u` |

Change the wallpaper with `grub/build-assets.py`, then re-run both `grub/apply.sh` and this script.

## Preview without rebooting

Needs the `plymouth-x11` package, which shows the splash in a window:

```bash
pkexec env DISPLAY="$DISPLAY" XAUTHORITY="$XAUTHORITY" bash -c \
  'plymouthd; plymouth show-splash; for p in 20 50 80; do plymouth system-update --progress=$p; sleep 2; done; plymouth quit'
```
