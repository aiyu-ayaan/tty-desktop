# Plymouth kit (`tty-mocha`)

Boot splash that continues the [GRUB `tty-mocha` theme](../grub/README.md): same darkened wallpaper and, under the
logo, one centred block: a 2 px mauve progress line with boot status and percent, and a shell prompt, `aiyu@tty-desktop:~$ systemctl start graphical.target` with a blinking block cursor. On
shutdown it reads `systemctl poweroff` / `systemctl reboot`. A disk-unlock prompt looks like the tty polkit
dialog: `[sudo] <prompt>: ****`. Needs root.

```bash
pkexec bash ~/ai/plymouth/apply.sh          # install, make it the default splash, rebuild the initramfs
pkexec bash ~/ai/plymouth/apply.sh --undo   # back to the stock Ubuntu splash
```

Reboot to see it. The kernel command line must contain `splash` (Ubuntu's default).

**Several displays:** Plymouth's script plugin overlays every display, centred, on one canvas as big as the largest.
The wallpaper covers that canvas and the prompt block stays centred and inside the smallest display, so a portrait
monitor, the laptop panel and a 1440p screen all show the same splash. Nothing is anchored to one display's edge.

## What `apply.sh` installs

| Path | Purpose |
|---|---|
| `/usr/share/plymouth/themes/tty-mocha/` | `tty-mocha.plymouth`, `tty-mocha.script`, the progress line images, and `background.png` copied from `grub/theme/tty-mocha/` |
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
