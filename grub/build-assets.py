#!/usr/bin/env python3
"""Build all visual assets for the tty-mocha GRUB theme and render a 1:1 preview.

Matches the Catppuccin Mocha TTY Desktop palette and rules from
gnome/extensions/tty@aiyu.local/stylesheet.css and catppuccin/rofi/catppuccin-mocha.rasi:
  crust    #11111b   mantle   #181825   base     #1e1e2e
  surface0 #313244   surface1 #45475a   overlay0 #6c7086
  subtext0 #a6adc8   text     #cdd6f4   mauve    #cba6f7
  blue     #89b4fa   sky      #89dceb   green    #a6e3a1
  yellow   #f9e2af   peach    #fab387   red      #f38ba8
"""

from __future__ import annotations

import argparse
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageEnhance, ImageFont

ROOT = Path(__file__).resolve().parent
THEME_DIR = ROOT / "theme" / "tty-mocha"
ICONS_DIR = THEME_DIR / "icons"
DEFAULT_SRC = ROOT / "wallpaper-src.jpg"

# Catppuccin Mocha palette
CRUST = (17, 17, 27)        # #11111b
MANTLE = (24, 24, 37)       # #181825
BASE = (30, 30, 46)         # #1e1e2e
SURFACE0 = (49, 50, 68)     # #313244
SURFACE1 = (69, 71, 90)     # #45475a
OVERLAY0 = (108, 112, 134)  # #6c7086
SUBTEXT0 = (166, 173, 200)  # #a6adc8
TEXT = (205, 214, 244)      # #cdd6f4
MAUVE = (203, 166, 247)     # #cba6f7
BLUE = (137, 180, 250)      # #89b4fa
SKY = (137, 220, 235)       # #89dceb
GREEN = (166, 227, 161)     # #a6e3a1
YELLOW = (249, 226, 175)    # #f9e2af
PEACH = (250, 179, 135)     # #fab387
RED = (243, 139, 168)       # #f38ba8


def build_background(src: Path, out: Path, brightness: float = 0.62) -> None:
    """Resize wallpaper to 1920x1080 and darken with Catppuccin crust tint + subtle vignette."""
    img = Image.open(src).convert("RGB")
    target_w, target_h = 1920, 1080

    # Center-crop to 16:9 if needed, then scale cleanly
    src_ratio = img.width / img.height
    tgt_ratio = target_w / target_h
    if abs(src_ratio - tgt_ratio) > 0.005:
        if src_ratio > tgt_ratio:
            new_w = int(img.height * tgt_ratio)
            left = (img.width - new_w) // 2
            img = img.crop((left, 0, left + new_w, img.height))
        else:
            new_h = int(img.width / tgt_ratio)
            top = (img.height - new_h) // 2
            img = img.crop((0, top, img.width, top + new_h))

    img = img.resize((target_w, target_h), Image.Resampling.LANCZOS)

    # Darken exposure slightly while preserving contrast
    img = ImageEnhance.Brightness(img).enhance(brightness)
    img = ImageEnhance.Contrast(img).enhance(1.06)

    # Blend subtle Catppuccin Mocha crust tint (#11111b)
    crust_layer = Image.new("RGB", (target_w, target_h), CRUST)
    img = Image.blend(img, crust_layer, alpha=0.22)

    # Soft edge vignette + gentle bottom scrim so the lower boot menu reads effortlessly
    overlay = Image.new("RGBA", (target_w, target_h), (0, 0, 0, 0))
    px = overlay.load()
    cx, cy = target_w * 0.5, target_h * 0.42
    max_d = math.hypot(cx, cy)

    for y in range(target_h):
        # Gentle bottom darkening ramp from y=55% to y=100%
        y_frac = y / target_h
        bottom_a = 0.0
        if y_frac > 0.55:
            t = (y_frac - 0.55) / 0.45
            bottom_a = 0.34 * (t ** 1.4)
        dy = (y - cy) / max_d
        dy2 = dy * dy
        for x in range(target_w):
            dx = (x - cx) / max_d
            dist = math.sqrt(dx * dx + dy2)
            vig_a = max(0.0, (dist - 0.45) / 0.65) ** 1.8 * 0.32
            alpha = min(0.58, vig_a + bottom_a)
            if alpha > 0.004:
                px[x, y] = (*CRUST, int(alpha * 255))

    final = Image.alpha_composite(img.convert("RGBA"), overlay).convert("RGB")
    final.save(out, format="PNG", optimize=True)


def save_nine_slice(
    prefix: str,
    fill: tuple[int, int, int, int],
    border: tuple[int, int, int, int],
    left_accent: tuple[int, int, int, int] | None = None,
    corner: int = 4,
) -> None:
    """Generate GRUB 9-slice box PNGs (<prefix>_{nw,n,ne,w,c,e,sw,s,se}.png)."""
    size = 32
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Outer box with crisp 2px rounded corner (radius=2) or square
    radius = 2 if left_accent is None else 0
    if radius > 0:
        draw.rounded_rectangle([0, 0, size - 1, size - 1], radius=radius, fill=fill, outline=border, width=1)
    else:
        draw.rectangle([0, 0, size - 1, size - 1], fill=fill, outline=border, width=1)

    if left_accent is not None:
        # 3px mauve bar on the left edge (matches catppuccin/rofi selected row)
        draw.rectangle([0, 0, 2, size - 1], fill=left_accent)

    c = corner
    regions = {
        "nw": (0, 0, c, c),
        "n": (c, 0, size - c, c),
        "ne": (size - c, 0, size, c),
        "w": (0, c, c, size - c),
        "c": (c, c, size - c, size - c),
        "e": (size - c, c, size, size - c),
        "sw": (0, size - c, c, size),
        "s": (c, size - c, size - c, size),
        "se": (size - c, size - c, size, size),
    }
    for suffix, box in regions.items():
        img.crop(box).save(THEME_DIR / f"{prefix}_{suffix}.png", format="PNG")


def build_ui_chrome() -> None:
    """Build 9-slice panels, top statusline bar, and scrollbar assets."""
    # Main boot menu container: Catppuccin Mantle (~90% opacity), 1px Surface1 border
    save_nine_slice(
        "menu",
        fill=(*MANTLE, 232),
        border=(*SURFACE1, 255),
        left_accent=None,
        corner=4,
    )

    # Selected menu row: Surface0 fill + 3px Mauve left bar (exact match for rofi)
    save_nine_slice(
        "select",
        fill=(*SURFACE0, 244),
        border=(*SURFACE0, 244),
        left_accent=(*MAUVE, 255),
        corner=4,
    )

    # Terminal / edit console box: Crust fill + 1px Mauve border
    save_nine_slice(
        "terminal",
        fill=(*CRUST, 246),
        border=(*MAUVE, 255),
        left_accent=None,
        corner=4,
    )

    # Scrollbar thumb (thin 4px mauve/surface1 rail)
    for suffix, h in (("n", 4), ("c", 16), ("s", 4)):
        thumb = Image.new("RGBA", (4, h), (*SURFACE1, 220))
        thumb.save(THEME_DIR / f"scrollbar_thumb_{suffix}.png", format="PNG")

    # Top statusline bar (matches #panel#panel: #11111b, 1px #313244 bottom border)
    topbar = Image.new("RGBA", (1920, 32), (*CRUST, 246))
    d = ImageDraw.Draw(topbar)
    d.line([(0, 31), (1919, 31)], fill=(*SURFACE0, 255), width=1)
    topbar.save(THEME_DIR / "topbar.png", format="PNG")

    # Active workspace-style badge on top-left (matches .tty-ws-active: #cba6f7)
    badge = Image.new("RGBA", (112, 31), (*MAUVE, 255))
    badge.save(THEME_DIR / "topbar_badge.png", format="PNG")

    # Bottom statusline bar: mirror of the top bar (1px #313244 rule on top)
    bottombar = Image.new("RGBA", (1920, 32), (*CRUST, 246))
    ImageDraw.Draw(bottombar).line([(0, 0), (1919, 0)], fill=(*SURFACE0, 255), width=1)
    bottombar.save(THEME_DIR / "bottombar.png", format="PNG")

    # Menu window title strip (solid, so GRUB can stretch it to any width)
    Image.new("RGBA", (4, 4), (*SURFACE0, 250)).save(THEME_DIR / "title.png", format="PNG")


def _new_icon_canvas() -> tuple[Image.Image, ImageDraw.ImageDraw]:
    """Create a 4x supersampled (96x96) icon canvas for crisp 24x24 anti-aliasing."""
    im = Image.new("RGBA", (96, 96), (0, 0, 0, 0))
    return im, ImageDraw.Draw(im)


def _save_icon(im: Image.Image, name: str) -> None:
    out = im.resize((24, 24), Image.Resampling.LANCZOS)
    out.save(ICONS_DIR / f"{name}.png", format="PNG")


def build_icons() -> None:
    """Generate clean, minimalist Catppuccin Mocha 24x24 OS icons."""
    ICONS_DIR.mkdir(parents=True, exist_ok=True)

    # 1. Ubuntu: crisp minimalist circle-of-friends ring in Peach (#fab387)
    im, d = _new_icon_canvas()
    c = (*PEACH, 255)
    d.ellipse([20, 20, 76, 76], outline=c, width=8)
    for angle_deg in (0, 120, 240):
        rad = math.radians(angle_deg)
        nx = 48 + 30 * math.cos(rad)
        ny = 48 + 30 * math.sin(rad)
        d.ellipse([nx - 11, ny - 11, nx + 11, ny + 11], fill=(*MANTLE, 255))
        d.ellipse([nx - 7, ny - 7, nx + 7, ny + 7], fill=c)
    _save_icon(im, "ubuntu")

    # 2. Windows: crisp 4-pane grid in Blue (#89b4fa)
    im, d = _new_icon_canvas()
    c = (*BLUE, 255)
    d.rounded_rectangle([16, 16, 44, 44], radius=4, fill=c)
    d.rounded_rectangle([52, 16, 80, 44], radius=4, fill=c)
    d.rounded_rectangle([16, 52, 44, 80], radius=4, fill=c)
    d.rounded_rectangle([52, 52, 80, 80], radius=4, fill=c)
    _save_icon(im, "windows")
    _save_icon(im, "windows10")
    _save_icon(im, "windows11")

    # 3. Linux Mint: rounded shield with 'M' monogram in Green (#a6e3a1)
    im, d = _new_icon_canvas()
    c = (*GREEN, 255)
    d.rounded_rectangle([14, 18, 82, 78], radius=14, outline=c, width=7)
    d.line([(30, 62), (30, 34), (48, 52), (66, 34), (66, 62)], fill=c, width=7, joint="curve")
    _save_icon(im, "linuxmint")

    # 4. GNU/Linux (generic): terminal prompt `>_` in Mauve (#cba6f7)
    im, d = _new_icon_canvas()
    c = (*MAUVE, 255)
    d.rounded_rectangle([12, 18, 84, 78], radius=8, outline=c, width=6)
    d.line([(26, 36), (42, 48), (26, 60)], fill=c, width=7, joint="curve")
    d.line([(48, 60), (68, 60)], fill=c, width=7)
    _save_icon(im, "gnu-linux")
    _save_icon(im, "linux")

    # 5. UEFI / EFI / Firmware: microchip icon in Sky (#89dceb)
    im, d = _new_icon_canvas()
    c = (*SKY, 255)
    d.rounded_rectangle([26, 26, 70, 70], radius=6, outline=c, width=6)
    d.rectangle([40, 40, 56, 56], fill=c)
    for pos in (36, 48, 60):
        d.line([(pos, 12), (pos, 26)], fill=c, width=5)
        d.line([(pos, 70), (pos, 84)], fill=c, width=5)
        d.line([(12, pos), (26, pos)], fill=c, width=5)
        d.line([(70, pos), (84, pos)], fill=c, width=5)
    for name in ("efi", "uefi", "firmware", "fwupd"):
        _save_icon(im, name)

    # 6. Recovery / Tools: diamond/warning badge in Yellow (#f9e2af)
    im, d = _new_icon_canvas()
    c = (*YELLOW, 255)
    d.polygon([(48, 14), (82, 48), (48, 82), (14, 48)], outline=c, width=6)
    d.line([(48, 32), (48, 52)], fill=c, width=7)
    d.ellipse([44, 60, 52, 68], fill=c)
    _save_icon(im, "recovery")

    # 7. Submenu / Fallback OS: layered chevron in Subtext0 (#a6adc8)
    im, d = _new_icon_canvas()
    c = (*SUBTEXT0, 255)
    d.rounded_rectangle([16, 22, 80, 74], radius=6, outline=c, width=6)
    d.line([(30, 40), (66, 40)], fill=c, width=6)
    d.line([(30, 56), (54, 56)], fill=c, width=6)
    _save_icon(im, "os")
    _save_icon(im, "submenu")

    # 8. Restart / Shutdown
    im, d = _new_icon_canvas()
    c = (*RED, 255)
    d.arc([18, 20, 78, 80], start=-55, end=235, fill=c, width=7)
    d.line([(48, 12), (48, 46)], fill=c, width=7)
    _save_icon(im, "shutdown")

    im, d = _new_icon_canvas()
    c = (*YELLOW, 255)
    d.arc([18, 18, 78, 78], start=35, end=325, fill=c, width=7)
    d.polygon([(66, 16), (82, 34), (60, 36)], fill=c)
    _save_icon(im, "restart")


def _draw_nine_slice(canvas: Image.Image, prefix: str, x: int, y: int, w: int, h: int) -> None:
    """Composite a 9-slice box onto canvas at (x, y, w, h) matching GRUB's layout."""
    parts = {
        k: Image.open(THEME_DIR / f"{prefix}_{k}.png").convert("RGBA")
        for k in ("nw", "n", "ne", "w", "c", "e", "sw", "s", "se")
    }
    cw, ch = parts["nw"].size
    iw, ih = max(1, w - 2 * cw), max(1, h - 2 * ch)

    canvas.alpha_composite(parts["nw"], (x, y))
    canvas.alpha_composite(parts["n"].resize((iw, ch), Image.Resampling.NEAREST), (x + cw, y))
    canvas.alpha_composite(parts["ne"], (x + cw + iw, y))
    canvas.alpha_composite(parts["w"].resize((cw, ih), Image.Resampling.NEAREST), (x, y + ch))
    canvas.alpha_composite(parts["c"].resize((iw, ih), Image.Resampling.NEAREST), (x + cw, y + ch))
    canvas.alpha_composite(parts["e"].resize((cw, ih), Image.Resampling.NEAREST), (x + cw + iw, y + ch))
    canvas.alpha_composite(parts["sw"], (x, y + ch + ih))
    canvas.alpha_composite(parts["s"].resize((iw, ch), Image.Resampling.NEAREST), (x + cw, y + ch + ih))
    canvas.alpha_composite(parts["se"], (x + cw + iw, y + ch + ih))


def render_preview(out: Path) -> None:
    """Render a faithful 1920x1080 preview of the tty-mocha GRUB theme."""
    bg = Image.open(THEME_DIR / "background.png").convert("RGBA")
    w, h = bg.size
    draw = ImageDraw.Draw(bg)

    font_dir = Path.home() / ".fonts"
    f_reg_16 = ImageFont.truetype(str(font_dir / "JetBrainsMono-Regular.ttf"), 16)
    f_med_16 = ImageFont.truetype(str(font_dir / "JetBrainsMono-Medium.ttf"), 16)
    f_bold_14 = ImageFont.truetype(str(font_dir / "JetBrainsMono-Bold.ttf"), 14)
    f_reg_14 = ImageFont.truetype(str(font_dir / "JetBrainsMono-Regular.ttf"), 14)

    # Top TTY statusline bar (32px height)
    topbar = Image.open(THEME_DIR / "topbar.png").convert("RGBA").resize((w, 32), Image.Resampling.NEAREST)
    badge = Image.open(THEME_DIR / "topbar_badge.png").convert("RGBA")
    bg.alpha_composite(topbar, (0, 0))
    bg.alpha_composite(badge, (0, 0))

    bb = draw.textbbox((0, 0), "0: GRUB", font=f_bold_14)
    draw.text(((112 - (bb[2] - bb[0])) // 2, 7), "0: GRUB", fill=(*CRUST, 255), font=f_bold_14)
    draw.text((128, 7), "TTY DESKTOP // BOOTLOADER", fill=(*SUBTEXT0, 255), font=f_reg_14)
    right_txt = "UEFI  |  CATPPUCCIN MOCHA"
    rb = draw.textbbox((0, 0), right_txt, font=f_reg_14)
    draw.text((w - (rb[2] - rb[0]) - 20, 7), right_txt, fill=(*OVERLAY0, 255), font=f_reg_14)

    # Window title strip: top=64%, left=24%, width=52%, height=30 (tmux-style tab + prompt)
    mx = int(w * 0.24)
    mw = int(w * 0.52)
    ty = int(h * 0.64)
    draw.rectangle([mx, ty, mx + mw - 1, ty + 29], fill=(*SURFACE0, 255))
    draw.rectangle([mx, ty, mx + 95, ty + 29], fill=(*MAUVE, 255))
    tb = draw.textbbox((0, 0), "1:boot", font=f_bold_14)
    draw.text((mx + (96 - (tb[2] - tb[0])) // 2, ty + 6), "1:boot", fill=(*CRUST, 255), font=f_bold_14)
    draw.text((mx + 112, ty + 6), "aiyu@tty-desktop:~$ select-target", fill=(*TEXT, 255), font=f_reg_14)

    # Boot menu box under the strip: top=64%+30, height=22%
    my = ty + 30
    mh = int(h * 0.22)
    _draw_nine_slice(bg, "menu", mx, my, mw, mh)

    entries = [
        ("ubuntu", "Ubuntu", True),
        ("gnu-linux", "Advanced options for Ubuntu", False),
        ("windows", "Windows Boot Manager (on /dev/nvme0n1p1)", False),
        ("efi", "UEFI Firmware Settings", False),
    ]

    pad_x = 14
    pad_y = 14
    item_h = 42
    spacing = 4
    cur_y = my + pad_y
    for icon_name, label, selected in entries:
        if selected:
            _draw_nine_slice(bg, "select", mx + pad_x, cur_y, mw - 2 * pad_x, item_h)
        icon = Image.open(ICONS_DIR / f"{icon_name}.png").convert("RGBA")
        bg.alpha_composite(icon, (mx + pad_x + 16, cur_y + (item_h - 24) // 2))
        txt_color = (*MAUVE, 255) if selected else (*TEXT, 255)
        font_use = f_med_16 if selected else f_reg_16
        draw.text((mx + pad_x + 54, cur_y + 11), label, fill=txt_color, font=font_use)
        cur_y += item_h + spacing

    # Bottom statusline: bar, NORMAL badge, hints, countdown line + seconds
    bottom = Image.open(THEME_DIR / "bottombar.png").convert("RGBA").resize((w, 32), Image.Resampling.NEAREST)
    bg.alpha_composite(bottom, (0, h - 32))
    bg.alpha_composite(badge, (0, h - 31))
    nb = draw.textbbox((0, 0), "NORMAL", font=f_bold_14)
    draw.text(((112 - (nb[2] - nb[0])) // 2, h - 25), "NORMAL", fill=(*CRUST, 255), font=f_bold_14)
    draw.text((128, h - 25), "↑/↓ select   enter boot   e edit   c cmdline   esc back",
              fill=(*SUBTEXT0, 255), font=f_reg_14)
    draw.rectangle([0, h - 34, w - 1, h - 33], fill=(*SURFACE0, 255))
    draw.rectangle([0, h - 34, int(w * 0.66), h - 33], fill=(*MAUVE, 255))
    cd = "auto-boot in 2s"
    cb = draw.textbbox((0, 0), cd, font=f_reg_14)
    draw.text((w - 20 - (cb[2] - cb[0]), h - 25), cd, fill=(*MAUVE, 255), font=f_reg_14)

    bg.convert("RGB").save(out, format="PNG", optimize=True)


def main() -> None:
    parser = argparse.ArgumentParser(description="Build tty-mocha GRUB theme assets.")
    parser.add_argument("--src", type=Path, default=DEFAULT_SRC, help="Source wallpaper path")
    parser.add_argument("--brightness", type=float, default=0.62, help="Wallpaper brightness multiplier")
    parser.add_argument("--preview", action="store_true", help="Also render grub/preview.png")
    args = parser.parse_args()

    THEME_DIR.mkdir(parents=True, exist_ok=True)
    build_background(args.src, THEME_DIR / "background.png", brightness=args.brightness)
    build_ui_chrome()
    build_icons()
    if args.preview:
        render_preview(ROOT / "preview.png")
    print(f"Built assets in {THEME_DIR}")


if __name__ == "__main__":
    main()
