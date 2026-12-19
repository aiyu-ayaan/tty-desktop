# GRUB kit (`tty-mocha`)

Catppuccin Mocha bootloader theme that extends the **TTY Desktop** look (`gnome/extensions/tty@aiyu.local` and
`catppuccin/rofi`) into GRUB 2. Needs root. Safe to re-run, leaves `/etc/default/grub` untouched by installing a
clean drop-in under `/etc/default/grub.d/`.

![tty-mocha GRUB theme preview](preview.png)

## Quick start

```bash
pkexec bash ~/ai/grub/apply.sh                          # install theme + 1920x1080,auto gfxmode
pkexec bash ~/ai/grub/apply.sh --gfxmode 2560x1440,auto # override GRUB resolution
pkexec bash ~/ai/grub/apply.sh --timeout 5              # optionally override menu timeout (seconds)
pkexec bash ~/ai/grub/apply.sh --undo                   # remove theme and drop-in config
```

Reboot to see the new boot menu. Your existing `GRUB_TIMEOUT` and `GRUB_DEFAULT` in `/etc/default/grub`
(including the 3 s timeout set by [`perf/apply.sh`](../perf/README.md)) are preserved unless `--timeout` is passed.

## How it matches the desktop

| Desktop surface | GRUB counterpart | Tokens / files |
|---|---|---|
| GNOME `tty` statusline (`#panel`) | Top statusbar (`0: GRUB` badge + `TTY DESKTOP // BOOTLOADER`) | crust `#11111b`, 1 px `#313244` bottom rule, mauve `#cba6f7` active badge |
| `rofi` & `tty` popup menus | Lower-center boot menu as a terminal window: tmux-style title strip (`1:boot` mauve tab + `aiyu@tty-desktop:~$ select-target`) over the menu box | strip surface0 `#313244`; box mantle `#181825` (~91% opacity), 1 px `#45475a` border |
| `rofi` selected row | Highlighted OS entry | surface0 `#313244` fill, 3 px `#cba6f7` left accent bar, mauve bold text |
| Neovim statusline | Bottom statusline: `NORMAL` mode badge, key hints, `auto-boot in Ns` on the right; the countdown is a 2 px mauve line along its top edge (`__timeout__`) | crust `#11111b`, 1 px `#313244` top rule, mauve `#cba6f7` |
| Monospace shell typography | Precompiled GRUB `.pf2` bitmap fonts | `JetBrains Mono` Regular & Bold (`13`, `14`, `16` px) |
| Custom desktop wallpaper | Darkened `1920x1080` PNG background | `wallpaper-src.jpg` → 0.62 brightness, 22% `#11111b` crust tint, soft bottom scrim |
| Semantic status colours | Minimalist 24×24 OS icons | Peach (`ubuntu`), Blue (`windows`), Green (`linuxmint`), Mauve (`gnu-linux`), Sky (`uefi`/`efi`), Yellow (`recovery`) |

## What `apply.sh` installs

| Path | Purpose |
|---|---|
| `/boot/grub/themes/tty-mocha/` | Theme definition (`theme.txt`), darkened `background.png`, 9-slice UI panels, JetBrains Mono `.pf2` fonts, and 24×24 icons |
| `/etc/default/grub.d/90-tty-theme.cfg` | Sets `GRUB_THEME`, `GRUB_GFXMODE`, `GRUB_GFXPAYLOAD_LINUX=keep`, and `GRUB_TERMINAL_OUTPUT=gfxterm` |

Using a drop-in under `/etc/default/grub.d/` keeps `/etc/default/grub` clean and avoids conflicts with `perf/apply.sh`
or distro package upgrades. `apply.sh` then runs `update-grub` (falling back to `grub-mkconfig -o /boot/grub/grub.cfg`).

## Customising or swapping the wallpaper

`build-assets.py` regenerates the darkened `background.png`, all 9-slice PNGs, the OS icons, and `preview.png`:

```bash
# Re-darken with a different wallpaper or brightness level (default: 0.62)
python3 grub/build-assets.py --src /path/to/wallpaper.jpg --brightness 0.55 --preview

# Re-apply to /boot/grub
pkexec bash ~/ai/grub/apply.sh
```

To regenerate the `.pf2` fonts from a different TTF (for example if you switch fonts or sizes):

```bash
grub-mkfont -s 16 -o grub/theme/tty-mocha/jetbrains_mono_16.pf2 ~/.fonts/JetBrainsMono-Regular.ttf
grub-mkfont -s 16 -o grub/theme/tty-mocha/jetbrains_mono_bold_16.pf2 ~/.fonts/JetBrainsMono-Bold.ttf
grub-mkfont -s 14 -o grub/theme/tty-mocha/jetbrains_mono_14.pf2 ~/.fonts/JetBrainsMono-Regular.ttf
grub-mkfont -s 14 -o grub/theme/tty-mocha/jetbrains_mono_bold_14.pf2 ~/.fonts/JetBrainsMono-Bold.ttf
grub-mkfont -s 13 -o grub/theme/tty-mocha/jetbrains_mono_13.pf2 ~/.fonts/JetBrainsMono-Regular.ttf
```

## Files

- `apply.sh` — Root installer and `--undo` script.
- `build-assets.py` — Generates `background.png`, 9-slice boxes, OS icons, and `preview.png` (needs Python + Pillow).
- `wallpaper-src.jpg` — Original source wallpaper kept for reproducible rebuilds.
- `preview.png` — 1:1 1920×1080 preview of the theme layout.
- `theme/tty-mocha/` — Self-contained GRUB theme copied to `/boot/grub/themes/tty-mocha/`.

## Troubleshooting

- **Low resolution or stretched menu**: Press `c` at the GRUB screen and run `videoinfo` to see modes your UEFI GOP
  driver exposes, then re-run with `pkexec bash ~/ai/grub/apply.sh --gfxmode <WxH>,auto`.
- **Theme not showing**: Confirm `GRUB_TERMINAL=console` is commented out in `/etc/default/grub` and that
  `update-grub` printed `Found theme: /boot/grub/themes/tty-mocha/theme.txt`.
- **Undo completely**: `pkexec bash ~/ai/grub/apply.sh --undo` removes `/etc/default/grub.d/90-tty-theme.cfg` and
  `/boot/grub/themes/tty-mocha/`, then rebuilds `grub.cfg`.
