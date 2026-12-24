# SPDX-License-Identifier: GPL-3.0-or-later
# -*- coding: utf-8 -*-
"""
Direction artistique rétro-éditoriale (OS 96) calée sur « Le coût de la transition ».
Palettes clair/sombre, polices, mise à l'échelle DPI et micro-composants Tkinter.
"""

from __future__ import annotations

import sys
import tkinter as tk
from tkinter import font as tkfont
from typing import Callable

# ---------------- Palette claire de référence (« Le coût de la transition ») ----------------
PAGE_BG = "#f3e9db"         # --page-bg        : fond parchemin chaud
SURFACE = "#fffaf0"         # --surface        : cartes & panneaux ivoire
SURFACE_PURE = "#fffdf8"    # --surface-pure   : papier pur & champs de saisie
SURFACE_SUBTLE = "#f7eedf"  # --surface-subtle : en-têtes & chrome secondaire
SURFACE_HOVER = "#efe2cc"   # --surface-hover  : survol discret de ligne

INK = "#1c1917"             # --ink / --border : encre & contours nets 2 px
INK_SOFT = "#44403c"        # --ink-soft       : texte secondaire
MUTED = "#68625b"           # --muted          : tâches terminées / repères
BORDER_SOFT = "#d9cfc0"     # séparateur léger (équiv. rgba(28,25,23,0.22))

ORANGE = "#ea7317"          # --orange         : barre de titre signature
ORANGE_DEEP = "#c75a09"     # --orange-deep
ORANGE_SOFT = "#ffedd8"     # --orange-soft

TEAL = "#2799a8"            # --teal           : accent catégories
TEAL_SOFT = "#e3f5f7"       # --teal-soft

YELLOW = "#f5be2d"          # --yellow         : badge / mise en valeur
YELLOW_SOFT = "#fef6db"     # --yellow-soft    : survol boutons secondaires

INDIGO = "#4f4bc9"          # --c-projected    : sélection active & bouton principal
INDIGO_BG = "#eeeefc"       # --c-projected-bg

GAIN = "#16794b"            # --c-gain         : cases cochées & progression
GAIN_BG = "#e7f6ee"         # --c-gain-bg

DANGER = "#c9412b"          # --c-current      : suppression / fermeture au survol
DANGER_BG = "#fdeee9"       # --c-current-bg

WHITE = "#ffffff"

Palette = dict[str, str]

LIGHT_PALETTE: Palette = {
    "name": "light",
    "page_bg": PAGE_BG,
    "surface": SURFACE,
    "surface_pure": SURFACE_PURE,
    "surface_subtle": SURFACE_SUBTLE,
    "ink": INK,
    "ink_soft": INK_SOFT,
    "muted": MUTED,
    "border": INK,
    "checkbox_border": INK,
    "window_border": INK,
    "shadow": INK,
    "border_soft": BORDER_SOFT,
    "scroll_trough": SURFACE_SUBTLE,
    "scroll_thumb": "#bfb5a6",
    "scroll_thumb_hover": INDIGO,
    "grip": "#b5aba0",
    "titlebar_bg": ORANGE,
    "titlebar_fg": INK,
    "brand_a": INK,
    "brand_b": SURFACE,
    "badge_bg": YELLOW,
    "badge_fg": INK,
    "badge_border": INK,
    "win_btn_bg": SURFACE,
    "win_btn_fg": INK,
    "win_btn_hover_bg": YELLOW_SOFT,
    "win_btn_hover_fg": INK,
    "teal": TEAL,
    "indigo": INDIGO,
    "indigo_bg": INDIGO_BG,
    "indigo_fg": INDIGO,
    "sel_bg": INDIGO,
    "sel_fg": WHITE,
    "gain": GAIN,
    "gain_bg": GAIN_BG,
    "gain_fg": GAIN,
    "check_mark": SURFACE,
    "danger": DANGER,
    "danger_bg": DANGER_BG,
    "yellow": YELLOW,
    "yellow_soft": YELLOW_SOFT,
    "cat_drop_bg": YELLOW_SOFT,
    "cat_drop_fg": INK,
    "drag_ind": ORANGE,
    "status_bg": INK,
    "status_fg": SURFACE,
    "status_meta": "#c9bfb2",
    "btn_primary_bg": INDIGO,
    "btn_primary_fg": WHITE,
    "btn_primary_hbg": ORANGE,
    "btn_primary_hfg": INK,
    "btn_ink_bg": INK,
    "btn_ink_fg": SURFACE,
    "btn_ink_hbg": INDIGO,
    "btn_ink_hfg": WHITE,
    "btn_ghost_bg": SURFACE_PURE,
    "btn_ghost_fg": INK,
    "btn_ghost_hbg": YELLOW_SOFT,
    "btn_ghost_hfg": INK,
    "btn_danger_bg": SURFACE_PURE,
    "btn_danger_fg": INK,
    "btn_danger_hbg": DANGER_BG,
    "btn_danger_hfg": DANGER,
    "snap_bg": INDIGO_BG,
    "snap_border": INDIGO,
}

DARK_PALETTE: Palette = {
    "name": "dark",
    "page_bg": "#181614",
    "surface": "#23201d",
    "surface_pure": "#2c2824",
    "surface_subtle": "#2a2622",
    "ink": "#f3e9db",
    "ink_soft": "#cfc5b8",
    "muted": "#8f867b",
    "border": "#4a433c",
    "checkbox_border": "#7a7066",
    "window_border": "#4a433c",
    "shadow": "#0c0a09",
    "border_soft": "#36302a",
    "scroll_trough": "#1d1a17",
    "scroll_thumb": "#4f4740",
    "scroll_thumb_hover": "#6b68e8",
    "grip": "#645c53",
    "titlebar_bg": "#c75a09",
    "titlebar_fg": "#fffaf0",
    "brand_a": "#1c1917",
    "brand_b": "#fffaf0",
    "badge_bg": "#f5be2d",
    "badge_fg": "#1c1917",
    "badge_border": "#1c1917",
    "win_btn_bg": "#23201d",
    "win_btn_fg": "#f3e9db",
    "win_btn_hover_bg": "#38322c",
    "win_btn_hover_fg": "#fffaf0",
    "teal": "#34b3c4",
    "indigo": "#6b68e8",
    "indigo_bg": "#252447",
    "indigo_fg": "#c2c0ff",
    "sel_bg": "#5d59db",
    "sel_fg": WHITE,
    "gain": "#239660",
    "gain_bg": "#173426",
    "gain_fg": "#7de2b2",
    "check_mark": "#fffaf0",
    "danger": "#e25d48",
    "danger_bg": "#3e201b",
    "yellow": "#f5be2d",
    "yellow_soft": "#3a3325",
    "cat_drop_bg": "#3f341f",
    "cat_drop_fg": "#fffaf0",
    "drag_ind": ORANGE,
    "status_bg": "#11100e",
    "status_fg": "#efe5d8",
    "status_meta": "#9b9185",
    "btn_primary_bg": "#5d59db",
    "btn_primary_fg": WHITE,
    "btn_primary_hbg": ORANGE,
    "btn_primary_hfg": INK,
    "btn_ink_bg": "#f3e9db",
    "btn_ink_fg": "#1c1917",
    "btn_ink_hbg": "#5d59db",
    "btn_ink_hfg": WHITE,
    "btn_ghost_bg": "#2c2824",
    "btn_ghost_fg": "#f3e9db",
    "btn_ghost_hbg": "#3a3325",
    "btn_ghost_hfg": "#fffaf0",
    "btn_danger_bg": "#2c2824",
    "btn_danger_fg": "#f3e9db",
    "btn_danger_hbg": "#3e201b",
    "btn_danger_hfg": "#f07a67",
    "snap_bg": "#252447",
    "snap_border": "#6b68e8",
}


def get_palette(dark: bool) -> Palette:
    return DARK_PALETTE if dark else LIGHT_PALETTE


def enable_dpi_awareness() -> None:
    """Active la prise en charge DPI native sous Windows avant la création de Tk."""
    if not sys.platform.startswith("win"):
        return
    import ctypes

    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(1)  # PROCESS_SYSTEM_DPI_AWARE
    except Exception:
        try:
            ctypes.windll.user32.SetProcessDPIAware()
        except Exception:
            pass


def detect_dpi(root: tk.Misc) -> tuple[float, float]:
    """Retourne (dpi, ui_scale) où ui_scale=1.0 à 96 DPI (100 % Windows)."""
    try:
        dpi = float(root.winfo_fpixels("1i"))
    except Exception:
        dpi = 96.0
    if dpi < 72.0 or dpi > 384.0:
        dpi = 96.0
    ui_scale = max(1.0, min(2.0, dpi / 96.0))
    return dpi, ui_scale


def _pick_family(candidates: tuple[str, ...], available: set[str], fallback: str) -> str:
    for name in candidates:
        if name in available:
            return name
    return fallback


def build_fonts(root: tk.Misc) -> dict[str, tuple]:
    """Sélectionne la hiérarchie typographique (Display / Body / Mono) la plus proche du site."""
    try:
        available = set(tkfont.families(root))
    except Exception:
        available = set()

    display = _pick_family(
        (
            "Space Grotesk",
            "Segoe UI Variable Display",
            "Bahnschrift SemiBold",
            "Segoe UI Semibold",
            "Segoe UI",
            "Helvetica",
        ),
        available,
        "TkDefaultFont",
    )
    body = _pick_family(
        (
            "Inter",
            "Segoe UI Variable Text",
            "Segoe UI",
            "Helvetica",
            "Arial",
        ),
        available,
        "TkDefaultFont",
    )
    mono = _pick_family(
        (
            "JetBrains Mono",
            "Cascadia Mono",
            "Consolas",
            "DejaVu Sans Mono",
            "Liberation Mono",
            "Courier New",
        ),
        available,
        "TkFixedFont",
    )

    return {
        "title": (mono, 10, "bold"),
        "section": (mono, 9, "bold"),
        "heading": (display, 11, "bold"),
        "cat": (body, 10),
        "task": (body, 10),
        "task_done": (body, 10, "overstrike"),
        "input": (body, 10),
        "btn": (display, 9, "bold"),
        "mono_sm": (mono, 8, "bold"),
        "grip": (mono, 9, "bold"),
    }


def px(value: float, scale: float, minimum: int = 1) -> int:
    """Convertit une taille de référence (à 96 DPI) en pixels physiques arrondis."""
    return max(minimum, int(round(value * scale)))


class BrandMark(tk.Canvas):
    """Damier 2×2 signature (identique à `.brand-mark` sur le site)."""

    def __init__(self, parent: tk.Misc, scale: float, palette: Palette = LIGHT_PALETTE) -> None:
        self._cell = px(6, scale, 5)
        self._gap = px(2, scale, 1)
        size = self._cell * 2 + self._gap
        super().__init__(
            parent,
            width=size,
            height=size,
            bg=palette["titlebar_bg"],
            bd=0,
            highlightthickness=0,
        )
        self.apply_palette(palette)

    def apply_palette(self, palette: Palette) -> None:
        self.configure(bg=palette["titlebar_bg"])
        self.delete("all")
        c, g = self._cell, self._gap
        s = c * 2 + g
        a, b = palette["brand_a"], palette["brand_b"]
        self.create_rectangle(0, 0, c, c, fill=a, outline="")
        self.create_rectangle(c + g, 0, s, c, fill=b, outline="")
        self.create_rectangle(0, c + g, c, s, fill=b, outline="")
        self.create_rectangle(c + g, c + g, s, s, fill=a, outline="")


class ThemeSwitch(tk.Canvas):
    """Switch gauche-droite OS 96 pour basculer entre mode clair (gauche) et mode sombre (droite)."""

    def __init__(
        self,
        parent: tk.Misc,
        *,
        dark: bool,
        command: Callable[[bool], None],
        scale: float = 1.0,
        palette: Palette = LIGHT_PALETTE,
    ) -> None:
        self._width = px(44, scale, 40)
        self._height = px(22, scale, 20)
        self._scale = scale
        self._dark = dark
        self._hovered = False
        self._command = command
        self._palette = palette

        super().__init__(
            parent,
            width=self._width,
            height=self._height,
            bg=palette["titlebar_bg"],
            bd=0,
            highlightthickness=0,
            cursor="hand2",
            takefocus=True,
        )
        self._draw()
        self.bind("<ButtonRelease-1>", self._on_click)
        self.bind("<Enter>", self._on_enter)
        self.bind("<Leave>", self._on_leave)
        self.bind("<Return>", lambda _e: self.toggle())
        self.bind("<space>", lambda _e: self.toggle())

    def set(self, dark: bool, palette: Palette | None = None) -> None:
        self._dark = dark
        if palette is not None:
            self._palette = palette
        self._draw()

    def apply_palette(self, palette: Palette) -> None:
        self._palette = palette
        self._dark = palette["name"] == "dark"
        self._draw()

    def toggle(self) -> None:
        self._dark = not self._dark
        self._command(self._dark)

    def _on_click(self, e: tk.Event) -> None:
        if 0 <= e.x <= self._width and 0 <= e.y <= self._height:
            self.toggle()

    def _on_enter(self, _e: tk.Event) -> None:
        self._hovered = True
        self._draw()

    def _on_leave(self, _e: tk.Event) -> None:
        self._hovered = False
        self._draw()

    def _draw(self) -> None:
        self.configure(bg=self._palette["titlebar_bg"])
        self.delete("all")
        w, h, s = self._width, self._height, self._scale
        bw = px(2, s, 2)
        p = bw // 2

        track_bg = "#1d1a18" if self._dark else (YELLOW_SOFT if self._hovered else SURFACE)
        border_col = INK
        self.create_rectangle(p, p, w - p, h - p, fill=track_bg, outline=border_col, width=bw)

        # Repères visuels discrets dans les deux moitiés (soleil à gauche, lune à droite)
        cy = h / 2.0
        left_cx = w * 0.27
        right_cx = w * 0.73
        r_icon = max(3.0, 3.6 * s)

        if self._dark:
            # Petit soleil discret à gauche (mode clair inactif)
            self.create_oval(
                left_cx - r_icon * 0.75,
                cy - r_icon * 0.75,
                left_cx + r_icon * 0.75,
                cy + r_icon * 0.75,
                fill="#8f867b",
                outline="",
            )
            # Curseur à droite (mode sombre actif)
            tx0 = w // 2 + px(1, s, 1)
            tx1 = w - bw - px(2, s, 1)
            thumb_bg = "#6b68e8" if not self._hovered else "#7f7cf0"
            self.create_rectangle(tx0, bw + 1, tx1, h - bw - 1, fill=thumb_bg, outline=INK, width=max(1, bw - 1))
            # Croissant de lune ivoire sur le curseur droit
            mcx = (tx0 + tx1) / 2.0
            self.create_oval(
                mcx - r_icon, cy - r_icon, mcx + r_icon, cy + r_icon, fill=SURFACE, outline=""
            )
            self.create_oval(
                mcx - r_icon * 0.25,
                cy - r_icon * 1.05,
                mcx + r_icon * 1.15,
                cy + r_icon * 0.75,
                fill=thumb_bg,
                outline="",
            )
        else:
            # Petit croissant discret à droite (mode sombre inactif)
            self.create_oval(
                right_cx - r_icon * 0.9,
                cy - r_icon * 0.9,
                right_cx + r_icon * 0.9,
                cy + r_icon * 0.9,
                fill="#8a7f74",
                outline="",
            )
            self.create_oval(
                right_cx - r_icon * 0.2,
                cy - r_icon * 0.95,
                right_cx + r_icon * 1.05,
                cy + r_icon * 0.7,
                fill=track_bg,
                outline="",
            )
            # Curseur à gauche (mode clair actif)
            tx0 = bw + px(2, s, 1)
            tx1 = w // 2 - px(1, s, 1)
            thumb_bg = YELLOW if not self._hovered else "#ffd24c"
            self.create_rectangle(tx0, bw + 1, tx1, h - bw - 1, fill=thumb_bg, outline=INK, width=max(1, bw - 1))
            # Point soleil encre sur le curseur gauche
            scx = (tx0 + tx1) / 2.0
            self.create_oval(
                scx - r_icon * 0.72,
                cy - r_icon * 0.72,
                scx + r_icon * 0.72,
                cy + r_icon * 0.72,
                fill=INK,
                outline="",
            )


class ShadowCard(tk.Frame):
    """Carte OS 96 à bordure 2 px et ombre portée dure (`3px 3px 0`)."""

    def __init__(
        self,
        parent: tk.Misc,
        *,
        scale: float = 1.0,
        palette: Palette = LIGHT_PALETTE,
        shadow_px: int = 3,
        border_px: int = 2,
        width: int | None = None,
    ) -> None:
        super().__init__(parent, bg=palette["page_bg"], bd=0, highlightthickness=0)
        offset = px(shadow_px, scale, 2)
        border = px(border_px, scale, 1)

        self._shadow = tk.Frame(self, bg=palette["shadow"], bd=0, highlightthickness=0)
        self._shadow.place(x=offset, y=offset, relwidth=1.0, relheight=1.0, width=-offset, height=-offset)

        body_opts: dict = {
            "bg": palette["surface"],
            "bd": 0,
            "highlightthickness": border,
            "highlightbackground": palette["border"],
            "highlightcolor": palette["border"],
        }
        if width is not None:
            body_opts["width"] = width

        self.body = tk.Frame(self, **body_opts)
        self.body.pack(fill=tk.BOTH, expand=True, padx=(0, offset), pady=(0, offset))
        if width is not None:
            self.body.pack_propagate(False)
        self.body.lift()

    def apply_palette(self, palette: Palette) -> None:
        self.configure(bg=palette["page_bg"])
        self._shadow.configure(bg=palette["shadow"])
        self.body.configure(
            bg=palette["surface"],
            highlightbackground=palette["border"],
            highlightcolor=palette["border"],
        )


class RetroButton(tk.Frame):
    """Bouton plat OS 96 avec bordure nette et ombre portée dure (`2px 2px 0`)."""

    def __init__(
        self,
        parent: tk.Misc,
        *,
        text: str,
        command: Callable[[], None],
        font: tuple,
        variant: str = "ghost",
        scale: float = 1.0,
        palette: Palette = LIGHT_PALETTE,
        outer_key: str = "surface",
        padx: int = 10,
        pady: int = 4,
    ) -> None:
        super().__init__(parent, bg=palette[outer_key], bd=0, highlightthickness=0)
        self._command = command
        self._variant = variant
        self._outer_key = outer_key
        self._hovered = False

        offset = px(2, scale, 1)
        border = px(2, scale, 1)

        self._shadow = tk.Frame(self, bg=palette["shadow"], bd=0, highlightthickness=0)
        self._shadow.place(x=offset, y=offset, relwidth=1.0, relheight=1.0, width=-offset, height=-offset)

        self.btn = tk.Label(
            self,
            text=text,
            font=font,
            padx=px(padx, scale, 4),
            pady=px(pady, scale, 2),
            bd=0,
            highlightthickness=border,
            cursor="hand2",
            takefocus=True,
        )
        self.btn.pack(fill=tk.BOTH, expand=True, padx=(0, offset), pady=(0, offset))
        self.btn.lift()

        self.apply_palette(palette)

        self.btn.bind("<Enter>", self._on_enter)
        self.btn.bind("<Leave>", self._on_leave)
        self.btn.bind("<ButtonRelease-1>", self._on_click)
        self.btn.bind("<Return>", lambda _e: self.invoke())
        self.btn.bind("<space>", lambda _e: self.invoke())

    def apply_palette(self, palette: Palette) -> None:
        v = self._variant
        self._bg = palette[f"btn_{v}_bg"]
        self._fg = palette[f"btn_{v}_fg"]
        self._hbg = palette[f"btn_{v}_hbg"]
        self._hfg = palette[f"btn_{v}_hfg"]

        self.configure(bg=palette[self._outer_key])
        self._shadow.configure(bg=palette["shadow"])
        self.btn.configure(
            bg=self._hbg if self._hovered else self._bg,
            fg=self._hfg if self._hovered else self._fg,
            highlightbackground=palette["border"],
            highlightcolor=palette["border"],
        )

    def _on_enter(self, _e: tk.Event) -> None:
        self._hovered = True
        self.btn.configure(bg=self._hbg, fg=self._hfg)

    def _on_leave(self, _e: tk.Event) -> None:
        self._hovered = False
        self.btn.configure(bg=self._bg, fg=self._fg)

    def _on_click(self, e: tk.Event) -> None:
        if 0 <= e.x <= self.btn.winfo_width() and 0 <= e.y <= self.btn.winfo_height():
            self.invoke()

    def invoke(self) -> None:
        self._command()


class Checkbox(tk.Canvas):
    """Case à cocher vectorielle carrée : fond net + contour encre, cochée en vert émeraude."""

    def __init__(
        self,
        parent: tk.Misc,
        *,
        checked: bool,
        command: Callable[[], None],
        scale: float = 1.0,
        palette: Palette = LIGHT_PALETTE,
        bg: str | None = None,
    ) -> None:
        size = px(18, scale, 16)
        self._size = size
        self._scale = scale
        self._checked = checked
        self._hovered = False
        self._command = command
        self._palette = palette

        super().__init__(
            parent,
            width=size,
            height=size,
            bg=bg or palette["surface"],
            bd=0,
            highlightthickness=0,
            cursor="hand2",
        )
        self._draw()
        self.bind("<Button-1>", lambda _e: self._command())
        self.bind("<Enter>", self._on_enter)
        self.bind("<Leave>", self._on_leave)

    def set(self, checked: bool) -> None:
        """Met à jour l'état visuel en place sans recréer le widget."""
        if self._checked != checked:
            self._checked = checked
            self._draw()

    def set_bg(self, bg: str) -> None:
        self.configure(bg=bg)

    def apply_palette(self, palette: Palette, bg: str | None = None) -> None:
        self._palette = palette
        self.configure(bg=bg or palette["surface"])
        self._draw()

    def _on_enter(self, _e: tk.Event) -> None:
        self._hovered = True
        self._draw()

    def _on_leave(self, _e: tk.Event) -> None:
        self._hovered = False
        self._draw()

    def _draw(self) -> None:
        self.delete("all")
        s = self._size
        p = self._palette
        bw = px(2, self._scale, 2)
        pad = bw // 2 + 1
        fill = p["gain"] if self._checked else (p["yellow_soft"] if self._hovered else p["surface_pure"])
        self.create_rectangle(
            pad,
            pad,
            s - pad,
            s - pad,
            fill=fill,
            outline=p["border"] if self._checked else p["checkbox_border"],
            width=bw,
        )
        if self._checked:
            self.create_line(
                s * 0.27,
                s * 0.52,
                s * 0.44,
                s * 0.70,
                s * 0.75,
                s * 0.32,
                fill=p["check_mark"],
                width=max(2, px(2.3, self._scale, 2)),
                capstyle=tk.ROUND,
                joinstyle=tk.ROUND,
            )


class RetroScrollbar(tk.Canvas):
    """Barre de défilement verticale légère et thématisée (clair & sombre, sans blanc natif Windows)."""

    def __init__(
        self,
        parent: tk.Misc,
        *,
        command: Callable[..., None],
        scale: float = 1.0,
        palette: Palette = LIGHT_PALETTE,
    ) -> None:
        self._bar_w = px(12, scale, 10)
        self._scale = scale
        self._command = command
        self._palette = palette
        self._lo = 0.0
        self._hi = 1.0
        self._hovered = False
        self._drag_y: int | None = None
        self._drag_lo = 0.0

        super().__init__(
            parent,
            width=self._bar_w,
            bg=palette["scroll_trough"],
            bd=0,
            highlightthickness=0,
            cursor="hand2",
        )
        self.bind("<Configure>", lambda _e: self._draw())
        self.bind("<Enter>", self._on_enter)
        self.bind("<Leave>", self._on_leave)
        self.bind("<ButtonPress-1>", self._on_press)
        self.bind("<B1-Motion>", self._on_drag)
        self.bind("<ButtonRelease-1>", self._on_release)

    def set(self, first: str | float, last: str | float) -> None:
        self._lo = max(0.0, min(1.0, float(first)))
        self._hi = max(0.0, min(1.0, float(last)))
        self._draw()

    def apply_palette(self, palette: Palette) -> None:
        self._palette = palette
        self.configure(bg=palette["scroll_trough"])
        self._draw()

    def _on_enter(self, _e: tk.Event) -> None:
        self._hovered = True
        self._draw()

    def _on_leave(self, _e: tk.Event) -> None:
        self._hovered = False
        self._draw()

    def _on_press(self, e: tk.Event) -> None:
        if self._lo <= 0.0 and self._hi >= 1.0:
            return
        h = max(1, self.winfo_height())
        y0, y1 = self._thumb_bounds(h)
        if y0 <= e.y <= y1:
            self._drag_y = e.y
            self._drag_lo = self._lo
        else:
            frac = max(0.0, min(1.0 - (self._hi - self._lo), e.y / h - (self._hi - self._lo) / 2))
            self._command("moveto", frac)

    def _on_drag(self, e: tk.Event) -> None:
        if self._drag_y is None:
            return
        h = max(1, self.winfo_height())
        delta = (e.y - self._drag_y) / h
        target = max(0.0, min(1.0 - (self._hi - self._lo), self._drag_lo + delta))
        self._command("moveto", target)

    def _on_release(self, _e: tk.Event) -> None:
        self._drag_y = None
        self._draw()

    def _thumb_bounds(self, h: int) -> tuple[float, float]:
        min_h = px(28, self._scale, 22)
        y0 = self._lo * h
        y1 = self._hi * h
        if y1 - y0 < min_h:
            center = (y0 + y1) / 2.0
            y0 = max(0.0, min(h - min_h, center - min_h / 2.0))
            y1 = y0 + min_h
        return y0, y1

    def _draw(self) -> None:
        self.delete("all")
        p = self._palette
        w = max(1, self.winfo_width())
        h = max(1, self.winfo_height())
        self.configure(bg=p["scroll_trough"])
        # Filet vertical discret à gauche
        self.create_line(0, 0, 0, h, fill=p["border_soft"], width=1)
        if self._lo <= 0.0 and self._hi >= 1.0:
            return
        y0, y1 = self._thumb_bounds(h)
        pad = px(2, self._scale, 2)
        col = p["scroll_thumb_hover"] if (self._hovered or self._drag_y is not None) else p["scroll_thumb"]
        self.create_rectangle(pad + 1, y0 + pad, w - pad, y1 - pad, fill=col, outline="")
