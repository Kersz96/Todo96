# SPDX-License-Identifier: GPL-3.0-or-later
# -*- coding: utf-8 -*-
"""
Todo96 — liste de tâches libre (GNU GPLv3), simple, sobre et légère.

Direction artistique rétro-éditoriale (OS 96) calée sur « Le coût de la transition ».
100 % locale, zéro dépendance runtime externe (Python + Tkinter), sauvegarde atomique JSON,
mode clair/sombre intégré et aimantation aux bords d'écran façon Windows (Aero Snap).
"""

from __future__ import annotations

import os
import re
import sys
import tkinter as tk
from pathlib import Path
from typing import Any

from storage import load_data, resolve_data_path, save_data
from theme import (
    BrandMark,
    Checkbox,
    Palette,
    RetroButton,
    RetroScrollbar,
    ShadowCard,
    ThemeSwitch,
    build_fonts,
    detect_dpi,
    enable_dpi_awareness,
    get_palette,
    px,
)

APP_TITLE = "Todo96"
APP_CREATOR = "AZ96"
MUTEX_NAME = "Global\\Todo96_SingleInstance"
AUMID = "AZ96.Todo96"  # Identique à l'AppUserModelID posé par make_shortcut.ps1

_MUTEX_HANDLE: Any = None
_GEO_RE = re.compile(r"^(\d+)x(\d+)")

RESIZE_CURSORS: dict[str, str] = {
    "n": "size_ns",
    "s": "size_ns",
    "e": "size_we",
    "w": "size_we",
    "ne": "size_nesw",
    "nw": "size_nwse",
    "se": "size_nwse",
    "sw": "size_nesw",
}


# ---------------- Ressources & intégration OS ----------------
def resource_path(name: str) -> str:
    base = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base, name)


def _window_hwnd(root: tk.Misc) -> int:
    frame = root.wm_frame()
    return int(frame, 16) if frame else int(root.winfo_id())


def _focus_existing_window() -> None:
    import ctypes
    from ctypes import wintypes

    user32 = ctypes.windll.user32
    hwnd = user32.FindWindowW("TkTopLevel", APP_TITLE)
    if not hwnd:
        found = [0]
        enum_cb = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)

        def cb(h: int, _l: int) -> bool:
            length = user32.GetWindowTextLengthW(h)
            if length > 0:
                buf = ctypes.create_unicode_buffer(length + 1)
                user32.GetWindowTextW(h, buf, length + 1)
                if buf.value == APP_TITLE:
                    found[0] = h
                    return False
            return True

        user32.EnumWindows(enum_cb(cb), 0)
        hwnd = found[0]
    if hwnd:
        user32.ShowWindow(hwnd, 9)  # SW_RESTORE
        user32.SetForegroundWindow(hwnd)


def ensure_single_instance() -> None:
    """Garantit une seule instance sous Windows : un second lancement réveille la fenêtre existante."""
    global _MUTEX_HANDLE
    if not sys.platform.startswith("win"):
        return
    import ctypes
    from ctypes import wintypes

    kernel32 = ctypes.windll.kernel32
    kernel32.CreateMutexW.restype = wintypes.HANDLE
    _MUTEX_HANDLE = kernel32.CreateMutexW(None, False, MUTEX_NAME)
    if kernel32.GetLastError() == 183:  # ERROR_ALREADY_EXISTS
        _focus_existing_window()
        sys.exit(0)
    try:
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(AUMID)
    except Exception:
        pass


def force_taskbar_button(root: tk.Misc) -> None:
    """Force WS_EX_APPWINDOW sous Windows pour afficher la fenêtre dans la barre des tâches."""
    if not sys.platform.startswith("win"):
        return
    import ctypes

    try:
        root.update_idletasks()
        hwnd = _window_hwnd(root)
        GWL_EXSTYLE = -20
        WS_EX_APPWINDOW = 0x00040000
        WS_EX_TOOLWINDOW = 0x00000080
        user32 = ctypes.windll.user32
        ex = user32.GetWindowLongW(hwnd, GWL_EXSTYLE)
        user32.SetWindowLongW(hwnd, GWL_EXSTYLE, (ex | WS_EX_APPWINDOW) & ~WS_EX_TOOLWINDOW)
    except Exception:
        pass


def _monitor_work_area_from_handle(hmon: int) -> tuple[int, int, int, int] | None:
    import ctypes
    from ctypes import wintypes

    class RECT(ctypes.Structure):
        _fields_ = [
            ("left", wintypes.LONG),
            ("top", wintypes.LONG),
            ("right", wintypes.LONG),
            ("bottom", wintypes.LONG),
        ]

    class MONITORINFO(ctypes.Structure):
        _fields_ = [
            ("cbSize", wintypes.DWORD),
            ("rcMonitor", RECT),
            ("rcWork", RECT),
            ("dwFlags", wintypes.DWORD),
        ]

    if not hmon:
        return None
    info = MONITORINFO()
    info.cbSize = ctypes.sizeof(MONITORINFO)
    if ctypes.windll.user32.GetMonitorInfoW(hmon, ctypes.byref(info)):
        r = info.rcWork
        return r.left, r.top, r.right - r.left, r.bottom - r.top
    return None


def monitor_work_area(root: tk.Misc) -> tuple[int, int, int, int]:
    """Retourne (x, y, width, height) de la zone utile de l'écran contenant la fenêtre."""
    if not sys.platform.startswith("win"):
        return 0, 0, root.winfo_screenwidth(), root.winfo_screenheight()

    import ctypes
    from ctypes import wintypes

    user32 = ctypes.windll.user32
    try:
        hmon = user32.MonitorFromWindow(_window_hwnd(root), 2)  # MONITOR_DEFAULTTONEAREST
        area = _monitor_work_area_from_handle(hmon)
        if area:
            return area
    except Exception:
        pass

    class RECT(ctypes.Structure):
        _fields_ = [
            ("left", wintypes.LONG),
            ("top", wintypes.LONG),
            ("right", wintypes.LONG),
            ("bottom", wintypes.LONG),
        ]

    rect = RECT()
    user32.SystemParametersInfoW(0x0030, 0, ctypes.byref(rect), 0)
    return rect.left, rect.top, rect.right - rect.left, rect.bottom - rect.top


def monitor_work_area_at(x: int, y: int, root: tk.Misc) -> tuple[int, int, int, int]:
    """Retourne (x, y, width, height) de la zone utile de l'écran situé sous le point (x, y)."""
    if not sys.platform.startswith("win"):
        return 0, 0, root.winfo_screenwidth(), root.winfo_screenheight()

    import ctypes
    from ctypes import wintypes

    class POINT(ctypes.Structure):
        _fields_ = [("x", wintypes.LONG), ("y", wintypes.LONG)]

    try:
        user32 = ctypes.windll.user32
        user32.MonitorFromPoint.argtypes = [POINT, wintypes.DWORD]
        user32.MonitorFromPoint.restype = wintypes.HMONITOR
        hmon = user32.MonitorFromPoint(POINT(int(x), int(y)), 2)  # MONITOR_DEFAULTTONEAREST
        area = _monitor_work_area_from_handle(hmon)
        if area:
            return area
    except Exception:
        pass

    return monitor_work_area(root)


def compute_snap_zone(
    x: int,
    y: int,
    work_area: tuple[int, int, int, int],
    *,
    edge_margin: int = 14,
    corner_margin: int = 90,
    min_w: int = 560,
    min_h: int = 380,
) -> tuple[str, tuple[int, int, int, int]] | None:
    """
    Calcule la zone d'aimantation façon Windows (Aero Snap) pour la position curseur (x, y).
    Retourne `(zone, (rx, ry, rw, rh))` ou `None` hors des bords d'écran.
    """
    wx, wy, ww, wh = work_area
    wr = wx + ww
    wb = wy + wh

    near_left = x <= wx + edge_margin
    near_right = x >= wr - edge_margin
    near_top = y <= wy + edge_margin

    left_w = ww // 2
    right_w = ww - left_w
    top_h = wh // 2
    bottom_h = wh - top_h
    can_quarter = top_h >= min_h and left_w >= min_w

    if near_left:
        if can_quarter and y <= wy + corner_margin:
            return "top_left", (wx, wy, left_w, top_h)
        if can_quarter and y >= wb - corner_margin:
            return "bottom_left", (wx, wy + top_h, left_w, bottom_h)
        return "left", (wx, wy, max(left_w, min_w), wh)

    if near_right:
        if can_quarter and y <= wy + corner_margin:
            return "top_right", (wx + left_w, wy, right_w, top_h)
        if can_quarter and y >= wb - corner_margin:
            return "bottom_right", (wx + left_w, wy + top_h, right_w, bottom_h)
        rw = max(right_w, min_w)
        return "right", (wr - rw, wy, rw, wh)

    if near_top:
        return "max", (wx, wy, ww, wh)

    return None


def _parse_geo_size(geo: str | None, fallback: tuple[int, int]) -> tuple[int, int]:
    if not geo:
        return fallback
    match = _GEO_RE.match(geo)
    if not match:
        return fallback
    return int(match.group(1)), int(match.group(2))


# ---------------- Application principale ----------------
class Todo96(tk.Tk):
    """Fenêtre principale Todo96 (design OS 96 clair/sombre, 100 % locale, Windows Aero Snap)."""

    def __init__(self, data_file: Path | str | None = None) -> None:
        enable_dpi_awareness()
        super().__init__()

        dpi, self._scale = detect_dpi(self)
        try:
            self.tk.call("tk", "scaling", dpi / 72.0)
        except Exception:
            pass

        self.fonts = build_fonts(self)
        self.data_file = Path(data_file) if data_file is not None else resolve_data_path()
        self.data = load_data(self.data_file)
        self._dark = self.data.get("theme") == "dark"
        self.p: Palette = get_palette(self._dark)

        self.rows: list[tk.Frame] = []
        self._row_refs: list[dict[str, Any]] = []
        self._ind_frame: tk.Frame | None = None
        self._ind: int | None = None
        self._drag_index: int | None = None
        self._dragging = False
        self._press_xy: tuple[int, int] | None = None
        self._drop_cat: int | None = None
        self._hover_cat: int | None = None

        # État fenêtre : maximisation, aimantation (Aero Snap) et redimensionnement
        self._maximized = False
        self._snap_state: str | None = None
        self._saved_geo: str | None = None
        self._pre_drag_geo: str | None = None
        self._win_drag_active = False
        self._win_press_root: tuple[int, int] = (0, 0)
        self._win_drag_ratio = 0.5
        self._drag_win_offset: tuple[int, int] = (0, 0)
        self._pending_snap: tuple[str, tuple[int, int, int, int]] | None = None
        self._snap_preview: tk.Toplevel | None = None
        self._snap_preview_box: tk.Frame | None = None
        self._resize_state: tuple[int, int, int, int, int, int] | None = None

        self._taskbar_after: str | None = None
        self._sync_after: str | None = None

        self._edge = px(3, self._scale, 3)
        self._min_w = px(560, self._scale, 560)
        self._min_h = px(380, self._scale, 380)
        self._default_size = (px(880, self._scale, 820), px(580, self._scale, 540))

        self.title(APP_TITLE)
        self.configure(bg=self.p["window_border"])
        self.overrideredirect(True)

        self.geometry(f"{self._default_size[0]}x{self._default_size[1]}")
        self.minsize(self._min_w, self._min_h)
        try:
            icon_file = resource_path("icon.ico")
            if os.path.exists(icon_file):
                self.iconbitmap(icon_file)
        except Exception:
            pass

        self._edge_widgets: list[tk.Frame] = []
        self._entry_boxes: list[tuple[tk.Frame, tk.Entry]] = []
        self._win_btns: list[tuple[tk.Label, bool]] = []

        self._build_edges()
        self._shell = tk.Frame(self, bg=self.p["page_bg"], bd=0, highlightthickness=0)
        self._shell.pack(fill=tk.BOTH, expand=True, padx=self._edge, pady=0)

        self._build_titlebar(self._shell)
        self._build_body(self._shell)
        self._build_statusbar(self._shell)

        self.cat_list.bind("<<ListboxSelect>>", lambda _e: self._on_cat_select())
        self.cat_list.bind("<Double-Button-1>", lambda _e: self._rename_cat())
        self.task_entry.bind("<Return>", lambda _e: self._add_task())
        self.newcat_entry.bind("<Return>", lambda _e: self._add_cat())

        self._refresh_cats(select_first=True)
        force_taskbar_button(self)
        self._taskbar_after = self.after(400, self._deferred_taskbar)

    def _deferred_taskbar(self) -> None:
        self._taskbar_after = None
        if self.winfo_exists():
            force_taskbar_button(self)

    def destroy(self) -> None:
        for attr in ("_taskbar_after", "_sync_after"):
            after_id = getattr(self, attr, None)
            if after_id:
                try:
                    self.after_cancel(after_id)
                except Exception:
                    pass
                setattr(self, attr, None)
        self._destroy_snap_preview()
        super().destroy()

    # ---------- thème clair / sombre ----------
    def set_dark_mode(self, dark: bool, *, persist: bool = True) -> None:
        """Active ou désactive le mode sombre instantanément sur toute l'interface."""
        self._dark = bool(dark)
        self.p = get_palette(self._dark)
        if persist:
            self.data["theme"] = "dark" if self._dark else "light"
            self._save()
        self._apply_theme()

    def _apply_theme(self) -> None:
        p = self.p
        self.configure(bg=p["window_border"])
        for edge in self._edge_widgets:
            edge.configure(bg=p["window_border"])

        self._shell.configure(bg=p["page_bg"])
        self._body.configure(bg=p["page_bg"])

        # Barre de titre
        self._titlebar.configure(bg=p["titlebar_bg"])
        self.theme_switch.apply_palette(p)
        self._brand_mark.apply_palette(p)
        self.title_lbl.configure(bg=p["titlebar_bg"], fg=p["titlebar_fg"])
        self._license_badge.configure(
            bg=p["badge_bg"],
            fg=p["badge_fg"],
            highlightbackground=p["badge_border"],
        )
        self._title_sep.configure(bg=p["border"])
        for btn, _is_close in self._win_btns:
            btn.configure(bg=p["win_btn_bg"], fg=p["win_btn_fg"], highlightbackground=p["border"])

        # Panneau gauche (catégories)
        self._left_card.apply_palette(p)
        self._cat_hdr.configure(bg=p["surface_subtle"])
        self._cat_swatch.configure(bg=p["teal"], highlightbackground=p["border"])
        self._cat_hdr_lbl.configure(bg=p["surface_subtle"], fg=p["ink"])
        self.cat_count_lbl.configure(bg=p["surface_subtle"], fg=p["muted"])
        self._cat_sep_top.configure(bg=p["border"])
        self._list_wrap.configure(bg=p["surface"])
        self.cat_list.configure(
            bg=p["surface"],
            fg=p["ink"],
            selectbackground=p["sel_bg"],
            selectforeground=p["sel_fg"],
        )
        self._cat_sep_bot.configure(bg=p["border"])
        self._cat_footer.configure(bg=p["surface_subtle"])
        self._cat_inner.configure(bg=p["surface_subtle"])
        self._cat_btns.configure(bg=p["surface_subtle"])
        self.btn_add_cat.apply_palette(p)
        self.btn_del_cat.apply_palette(p)

        # Panneau droit (tâches)
        self._right_card.apply_palette(p)
        self._task_hdr.configure(bg=p["surface_subtle"])
        self._task_swatch.configure(bg=p["indigo"], highlightbackground=p["border"])
        self.cat_title.configure(bg=p["surface_subtle"], fg=p["ink"])
        self._task_sep_top.configure(bg=p["border"])
        self._scroll_wrap.configure(bg=p["surface"])
        self.canvas.configure(bg=p["surface"])
        self._scrollbar.apply_palette(p)
        self.inner.configure(bg=p["surface"])
        self._task_sep_bot.configure(bg=p["border"])
        self._add_bar.configure(bg=p["surface_subtle"])
        self._add_row.configure(bg=p["surface_subtle"])
        self.btn_add_task.apply_palette(p)

        # Champs de saisie
        focused = self.focus_get()
        for box, entry in self._entry_boxes:
            border_col = p["indigo"] if focused is entry else p["border"]
            box.configure(bg=p["surface_pure"], highlightbackground=border_col, highlightcolor=p["indigo"])
            entry.configure(
                bg=p["surface_pure"],
                fg=p["ink"],
                insertbackground=p["indigo"],
                selectbackground=p["sel_bg"],
                selectforeground=p["sel_fg"],
            )

        # Barre de statut
        self._status_strip.configure(bg=p["status_bg"])
        self.status.configure(bg=p["status_bg"], fg=p["status_fg"])
        self._status_meta.configure(bg=p["status_bg"], fg=p["status_meta"])

        # Re-rendu propre des tâches en conservant la position de scroll et les éditions en cours
        for i, ref in enumerate(self._row_refs):
            self._commit_text(i, ref["txt"])
        y_pos = self.canvas.yview()[0]
        self._render_tasks()
        self.update_idletasks()
        self.canvas.yview_moveto(y_pos)

    # ---------- bords de redimensionnement (8 directions) ----------
    def _build_edges(self) -> None:
        e = self._edge
        corner = px(8, self._scale, 6)
        col = self.p["window_border"]

        self.edge_n = tk.Frame(self, bg=col, height=e)
        self.edge_n.pack(side=tk.TOP, fill=tk.X)
        self.edge_s = tk.Frame(self, bg=col, height=e)
        self.edge_s.pack(side=tk.BOTTOM, fill=tk.X)
        self.edge_w = tk.Frame(self, bg=col, width=e)
        self.edge_w.place(x=0, y=0, relheight=1.0, width=e)
        self.edge_e = tk.Frame(self, bg=col, width=e)
        self.edge_e.place(relx=1.0, y=0, relheight=1.0, width=e, anchor="ne")

        self._edge_widgets.extend([self.edge_n, self.edge_s, self.edge_w, self.edge_e])

        for name, place_opts in (
            ("nw", {"x": 0, "y": 0, "anchor": "nw"}),
            ("ne", {"relx": 1.0, "y": 0, "anchor": "ne"}),
            ("sw", {"x": 0, "rely": 1.0, "anchor": "sw"}),
            ("se", {"relx": 1.0, "rely": 1.0, "anchor": "se"}),
        ):
            frame = tk.Frame(self, bg=col, width=corner, height=corner)
            frame.place(width=corner, height=corner, **place_opts)
            setattr(self, f"edge_{name}", frame)
            self._edge_widgets.append(frame)
            self._bind_edge(frame, name)

        for widget, direction in (
            (self.edge_n, "n"),
            (self.edge_s, "s"),
            (self.edge_w, "w"),
            (self.edge_e, "e"),
        ):
            self._bind_edge(widget, direction)

    def _bind_edge(self, widget: tk.Widget, direction: str) -> None:
        widget.bind("<Enter>", lambda _e, d=direction: self.configure(cursor=RESIZE_CURSORS[d]))
        widget.bind("<Leave>", lambda _e: self.configure(cursor=""))
        widget.bind("<ButtonPress-1>", self._rs_press)
        widget.bind("<B1-Motion>", lambda e, d=direction: self._rs_move(e, d))
        widget.bind("<ButtonRelease-1>", lambda _e: setattr(self, "_resize_state", None))

    def _rs_press(self, e: tk.Event) -> None:
        if self._maximized:
            return
        self._resize_state = (
            e.x_root,
            e.y_root,
            self.winfo_x(),
            self.winfo_y(),
            self.winfo_width(),
            self.winfo_height(),
        )

    def _rs_move(self, e: tk.Event, direction: str) -> None:
        if not self._resize_state or self._maximized:
            return
        if self._snap_state is not None:
            self._snap_state = None
        x0, y0, wx, wy, w, h = self._resize_state
        dx, dy = e.x_root - x0, e.y_root - y0
        nw, nh, nx, ny = w, h, wx, wy
        if "e" in direction:
            nw = w + dx
        if "s" in direction:
            nh = h + dy
        if "w" in direction:
            nw = w - dx
            nx = wx + dx
        if "n" in direction:
            nh = h - dy
            ny = wy + dy
        if nw < self._min_w:
            if "w" in direction:
                nx -= self._min_w - nw
            nw = self._min_w
        if nh < self._min_h:
            if "n" in direction:
                ny -= self._min_h - nh
            nh = self._min_h
        self.geometry(f"{nw}x{nh}+{nx}+{ny}")

    # ---------- barre de titre (switch mode sombre en haut à gauche + Aero Snap) ----------
    def _build_titlebar(self, parent: tk.Frame) -> None:
        s = self._scale
        p = self.p
        bar = tk.Frame(parent, bg=p["titlebar_bg"], height=px(38, s, 34), bd=0, highlightthickness=0)
        bar.pack(side=tk.TOP, fill=tk.X)
        bar.pack_propagate(False)
        self._titlebar = bar

        # Switch gauche-droite clair/sombre en haut à gauche
        self.theme_switch = ThemeSwitch(
            bar,
            dark=self._dark,
            command=self.set_dark_mode,
            scale=s,
            palette=p,
        )
        self.theme_switch.pack(side=tk.LEFT, padx=(px(10, s), px(10, s)))

        self._brand_mark = BrandMark(bar, s, palette=p)
        self._brand_mark.pack(side=tk.LEFT, padx=(0, px(7, s)))

        self.title_lbl = tk.Label(
            bar, text=APP_TITLE, bg=p["titlebar_bg"], fg=p["titlebar_fg"], font=self.fonts["title"]
        )
        self.title_lbl.pack(side=tk.LEFT)

        self._license_badge = tk.Label(
            bar,
            text="LIBRE · GPLv3",
            bg=p["badge_bg"],
            fg=p["badge_fg"],
            font=self.fonts["mono_sm"],
            padx=px(6, s, 4),
            pady=px(1, s, 1),
            bd=0,
            highlightthickness=px(1, s, 1),
            highlightbackground=p["badge_border"],
        )
        self._license_badge.pack(side=tk.LEFT, padx=(px(10, s), 0))

        # Déplacement + Aero Snap sur la barre de titre (hors switch et boutons)
        for widget in (bar, self._brand_mark, self.title_lbl, self._license_badge):
            widget.bind("<ButtonPress-1>", self._win_press)
            widget.bind("<B1-Motion>", self._win_move)
            widget.bind("<ButtonRelease-1>", self._win_release)
            widget.bind("<Double-Button-1>", lambda _e: self._toggle_max())

        self.btn_x = self._win_btn(bar, "✕", self.destroy, close=True)
        self.btn_max = self._win_btn(bar, "□", self._toggle_max)
        self.btn_min = self._win_btn(bar, "—", self._minimize)

        for idx, btn in enumerate((self.btn_x, self.btn_max, self.btn_min)):
            btn.pack(side=tk.RIGHT, padx=(px(4, s), px(10, s) if idx == 0 else 0), pady=px(6, s))

        self._title_sep = tk.Frame(parent, bg=p["border"], height=px(2, s, 2))
        self._title_sep.pack(side=tk.TOP, fill=tk.X)

    def _win_btn(
        self,
        parent: tk.Frame,
        text: str,
        cmd: Any,
        *,
        close: bool = False,
    ) -> tk.Label:
        s = self._scale
        p = self.p
        lbl = tk.Label(
            parent,
            text=text,
            font=self.fonts["mono_sm"],
            bg=p["win_btn_bg"],
            fg=p["win_btn_fg"],
            width=3,
            pady=px(2, s, 1),
            bd=0,
            highlightthickness=px(2, s, 1),
            highlightbackground=p["border"],
            cursor="hand2",
        )
        self._win_btns.append((lbl, close))

        def on_enter(_e: tk.Event) -> None:
            cur = self.p
            lbl.configure(
                bg=cur["danger"] if close else cur["win_btn_hover_bg"],
                fg="#ffffff" if close else cur["win_btn_hover_fg"],
            )

        def on_leave(_e: tk.Event) -> None:
            cur = self.p
            lbl.configure(bg=cur["win_btn_bg"], fg=cur["win_btn_fg"])

        lbl.bind("<Enter>", on_enter)
        lbl.bind("<Leave>", on_leave)
        lbl.bind(
            "<ButtonRelease-1>",
            lambda e: cmd() if 0 <= e.x <= lbl.winfo_width() and 0 <= e.y <= lbl.winfo_height() else None,
        )
        return lbl

    # ---------- déplacement & aimantation aux bords d'écran (Windows Aero Snap) ----------
    def _ensure_snap_preview(self) -> tk.Toplevel:
        if self._snap_preview is None or not self._snap_preview.winfo_exists():
            ov = tk.Toplevel(self)
            ov.withdraw()
            ov.overrideredirect(True)
            try:
                ov.attributes("-alpha", 0.28)
            except Exception:
                pass
            box = tk.Frame(
                ov,
                bg=self.p["snap_bg"],
                highlightthickness=px(3, self._scale, 2),
                highlightbackground=self.p["snap_border"],
            )
            box.pack(fill=tk.BOTH, expand=True)
            self._snap_preview = ov
            self._snap_preview_box = box

            if sys.platform.startswith("win"):
                import ctypes

                try:
                    ov.update_idletasks()
                    hwnd = _window_hwnd(ov)
                    GWL_EXSTYLE = -20
                    WS_EX_TRANSPARENT = 0x00000020
                    WS_EX_TOOLWINDOW = 0x00000080
                    WS_EX_NOACTIVATE = 0x08000000
                    user32 = ctypes.windll.user32
                    ex = user32.GetWindowLongW(hwnd, GWL_EXSTYLE)
                    user32.SetWindowLongW(
                        hwnd,
                        GWL_EXSTYLE,
                        ex | WS_EX_TRANSPARENT | WS_EX_TOOLWINDOW | WS_EX_NOACTIVATE,
                    )
                except Exception:
                    pass
        return self._snap_preview

    def _show_snap_preview(self, rect: tuple[int, int, int, int]) -> None:
        ov = self._ensure_snap_preview()
        if self._snap_preview_box is not None:
            self._snap_preview_box.configure(
                bg=self.p["snap_bg"],
                highlightbackground=self.p["snap_border"],
            )
        inset = px(6, self._scale, 4)
        rx, ry, rw, rh = rect
        ov.geometry(f"{max(40, rw - 2 * inset)}x{max(40, rh - 2 * inset)}+{rx + inset}+{ry + inset}")
        if sys.platform.startswith("win"):
            import ctypes

            try:
                ov.update_idletasks()
                ctypes.windll.user32.ShowWindow(_window_hwnd(ov), 4)  # SW_SHOWNOACTIVATE
            except Exception:
                ov.deiconify()
        else:
            ov.deiconify()
        self.lift()

    def _hide_snap_preview(self) -> None:
        if self._snap_preview is not None and self._snap_preview.winfo_exists():
            self._snap_preview.withdraw()

    def _destroy_snap_preview(self) -> None:
        if self._snap_preview is not None and self._snap_preview.winfo_exists():
            try:
                self._snap_preview.destroy()
            except Exception:
                pass
        self._snap_preview = None
        self._snap_preview_box = None

    def _apply_snap(self, zone: str, rect: tuple[int, int, int, int]) -> None:
        """Applique une aimantation (moitié gauche/droite, quart de coin ou plein écran utile)."""
        if self._snap_state is None:
            self._saved_geo = self._pre_drag_geo or self.geometry()
        rx, ry, rw, rh = rect
        self.geometry(f"{rw}x{rh}+{rx}+{ry}")
        self._snap_state = zone
        self._maximized = zone == "max"
        self.btn_max.configure(text="❐" if self._maximized else "□")

    def _win_press(self, e: tk.Event) -> None:
        self._win_drag_active = True
        self._win_press_root = (e.x_root, e.y_root)
        self._pending_snap = None
        self._pre_drag_geo = self.geometry() if self._snap_state is None else None
        wx, wy = self.winfo_x(), self.winfo_y()
        ww = max(1, self.winfo_width())
        self._drag_win_offset = (e.x_root - wx, e.y_root - wy)
        self._win_drag_ratio = max(0.1, min(0.9, (e.x_root - wx) / ww))

    def _win_move(self, e: tk.Event) -> None:
        if not self._win_drag_active:
            return

        # Si la fenêtre est maximisée ou aimantée : un glissement > 6 px la détache sous le curseur
        if self._snap_state is not None:
            dx = e.x_root - self._win_press_root[0]
            dy = e.y_root - self._win_press_root[1]
            if dx * dx + dy * dy < 36:
                return
            sw, sh = _parse_geo_size(self._saved_geo, self._default_size)
            work = monitor_work_area_at(e.x_root, e.y_root, self)
            ox_new = int(round(sw * self._win_drag_ratio))
            oy_new = min(max(px(10, self._scale), self._drag_win_offset[1]), px(32, self._scale))
            nx = e.x_root - ox_new
            ny = max(work[1], e.y_root - oy_new)
            self._snap_state = None
            self._maximized = False
            self.btn_max.configure(text="□")
            self.geometry(f"{sw}x{sh}+{nx}+{ny}")
            self._drag_win_offset = (e.x_root - nx, e.y_root - ny)
            self._pre_drag_geo = f"{sw}x{sh}+{nx}+{ny}"

        ox, oy = self._drag_win_offset
        self.geometry(f"+{e.x_root - ox}+{e.y_root - oy}")

        work = monitor_work_area_at(e.x_root, e.y_root, self)
        zone = compute_snap_zone(
            e.x_root,
            e.y_root,
            work,
            edge_margin=px(14, self._scale, 12),
            corner_margin=px(90, self._scale, 80),
            min_w=self._min_w,
            min_h=self._min_h,
        )
        if zone != self._pending_snap:
            self._pending_snap = zone
            if zone is None:
                self._hide_snap_preview()
            else:
                self._show_snap_preview(zone[1])

    def _win_release(self, _e: tk.Event) -> None:
        if not self._win_drag_active:
            return
        self._win_drag_active = False
        self._hide_snap_preview()
        pending = self._pending_snap
        self._pending_snap = None
        if pending is not None:
            self._apply_snap(pending[0], pending[1])
        self._pre_drag_geo = None

    def _minimize(self) -> None:
        if sys.platform.startswith("win"):
            import ctypes

            try:
                ctypes.windll.user32.ShowWindow(_window_hwnd(self), 6)  # SW_MINIMIZE
                return
            except Exception:
                pass
        try:
            self.iconify()
        except Exception:
            self.withdraw()

    def _toggle_max(self) -> None:
        self._hide_snap_preview()
        self._pending_snap = None
        if self._maximized:
            if self._saved_geo:
                self.geometry(self._saved_geo)
            self._maximized = False
            self._snap_state = None
            self.btn_max.configure(text="□")
        else:
            if self._snap_state is None:
                self._saved_geo = self.geometry()
            self._pre_drag_geo = self._saved_geo
            self._apply_snap("max", monitor_work_area(self))

    # ---------- corps à 2 panneaux OS 96 ----------
    def _build_body(self, parent: tk.Frame) -> None:
        s = self._scale
        p = self.p
        pad = px(12, s, 8)
        body = tk.Frame(parent, bg=p["page_bg"], bd=0, highlightthickness=0)
        body.pack(fill=tk.BOTH, expand=True, padx=pad, pady=pad)
        self._body = body

        # ---- Panneau gauche : Catégories ----
        self._left_card = ShadowCard(body, scale=s, palette=p, width=px(228, s, 200))
        self._left_card.pack(side=tk.LEFT, fill=tk.Y, padx=(0, px(12, s, 8)))
        left = self._left_card.body

        self._cat_hdr = tk.Frame(left, bg=p["surface_subtle"], height=px(34, s, 30))
        self._cat_hdr.pack(fill=tk.X)
        self._cat_hdr.pack_propagate(False)
        self._cat_swatch = tk.Frame(
            self._cat_hdr,
            bg=p["teal"],
            width=px(10, s, 8),
            height=px(10, s, 8),
            highlightthickness=px(1, s, 1),
            highlightbackground=p["border"],
        )
        self._cat_swatch.pack(side=tk.LEFT, padx=(px(10, s), px(7, s)))
        self._cat_hdr_lbl = tk.Label(
            self._cat_hdr, text="CATÉGORIES", bg=p["surface_subtle"], fg=p["ink"], font=self.fonts["section"]
        )
        self._cat_hdr_lbl.pack(side=tk.LEFT)
        self.cat_count_lbl = tk.Label(
            self._cat_hdr, text="0", bg=p["surface_subtle"], fg=p["muted"], font=self.fonts["mono_sm"]
        )
        self.cat_count_lbl.pack(side=tk.RIGHT, padx=(0, px(10, s)))
        self._cat_sep_top = tk.Frame(left, bg=p["border"], height=px(2, s, 2))
        self._cat_sep_top.pack(fill=tk.X)

        self._list_wrap = tk.Frame(left, bg=p["surface"])
        self._list_wrap.pack(fill=tk.BOTH, expand=True, padx=px(6, s), pady=px(6, s))
        # exportselection=False : sélectionner du texte dans une tâche ne désélectionne pas la catégorie
        self.cat_list = tk.Listbox(
            self._list_wrap,
            bg=p["surface"],
            fg=p["ink"],
            font=self.fonts["cat"],
            bd=0,
            relief=tk.FLAT,
            highlightthickness=0,
            selectbackground=p["sel_bg"],
            selectforeground=p["sel_fg"],
            activestyle="none",
            exportselection=False,
            cursor="hand2",
        )
        self.cat_list.pack(fill=tk.BOTH, expand=True)

        self._cat_sep_bot = tk.Frame(left, bg=p["border"], height=px(2, s, 2))
        self._cat_sep_bot.pack(fill=tk.X)
        self._cat_footer = tk.Frame(left, bg=p["surface_subtle"])
        self._cat_footer.pack(fill=tk.X)
        self._cat_inner = tk.Frame(self._cat_footer, bg=p["surface_subtle"])
        self._cat_inner.pack(fill=tk.X, padx=px(8, s), pady=px(8, s))

        self.newcat_entry = self._styled_entry(self._cat_inner)
        self.newcat_entry.master.pack(fill=tk.X, pady=(0, px(6, s)))

        self._cat_btns = tk.Frame(self._cat_inner, bg=p["surface_subtle"])
        self._cat_btns.pack(fill=tk.X)
        self.btn_add_cat = RetroButton(
            self._cat_btns,
            text="+",
            command=self._add_cat,
            font=self.fonts["btn"],
            variant="ink",
            scale=s,
            palette=p,
            outer_key="surface_subtle",
            padx=6,
            pady=3,
        )
        self.btn_add_cat.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, px(4, s)))
        self.btn_del_cat = RetroButton(
            self._cat_btns,
            text="−",
            command=self._del_cat,
            font=self.fonts["btn"],
            variant="danger",
            scale=s,
            palette=p,
            outer_key="surface_subtle",
            padx=6,
            pady=3,
        )
        self.btn_del_cat.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(px(4, s), 0))

        # ---- Panneau droit : Tâches ----
        self._right_card = ShadowCard(body, scale=s, palette=p)
        self._right_card.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        right = self._right_card.body

        self._task_hdr = tk.Frame(right, bg=p["surface_subtle"], height=px(34, s, 30))
        self._task_hdr.pack(fill=tk.X)
        self._task_hdr.pack_propagate(False)
        self._task_swatch = tk.Frame(
            self._task_hdr,
            bg=p["indigo"],
            width=px(10, s, 8),
            height=px(10, s, 8),
            highlightthickness=px(1, s, 1),
            highlightbackground=p["border"],
        )
        self._task_swatch.pack(side=tk.LEFT, padx=(px(12, s), px(8, s)))
        self.cat_title = tk.Label(
            self._task_hdr, text="", bg=p["surface_subtle"], fg=p["ink"], font=self.fonts["heading"], anchor="w"
        )
        self.cat_title.pack(side=tk.LEFT, fill=tk.X, expand=True)
        self.cat_badge = tk.Label(
            self._task_hdr,
            text="0 / 0",
            bg=p["indigo_bg"],
            fg=p["indigo_fg"],
            font=self.fonts["mono_sm"],
            padx=px(7, s, 5),
            pady=px(1, s, 1),
            bd=0,
            highlightthickness=px(1, s, 1),
            highlightbackground=p["border"],
        )
        self.cat_badge.pack(side=tk.RIGHT, padx=(px(8, s), px(10, s)))
        self._task_sep_top = tk.Frame(right, bg=p["border"], height=px(2, s, 2))
        self._task_sep_top.pack(fill=tk.X)

        self._scroll_wrap = tk.Frame(right, bg=p["surface"])
        self._scroll_wrap.pack(fill=tk.BOTH, expand=True)
        self.canvas = tk.Canvas(self._scroll_wrap, bg=p["surface"], bd=0, highlightthickness=0)
        self._scrollbar = RetroScrollbar(
            self._scroll_wrap, command=self.canvas.yview, scale=s, palette=p
        )
        self.canvas.configure(yscrollcommand=self._scrollbar.set)
        self._scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        self.inner = tk.Frame(self.canvas, bg=p["surface"])
        self._win_id = self.canvas.create_window((0, 0), window=self.inner, anchor="nw")
        self.inner.bind("<Configure>", self._on_inner_conf)
        self.canvas.bind("<Configure>", self._on_canvas_conf)
        self._bind_scroll(self.canvas)
        self._bind_scroll(self.inner)
        self.canvas.bind("<Button-1>", lambda _e: self.canvas.focus_set())
        self.inner.bind("<Button-1>", lambda _e: self.canvas.focus_set())

        self._task_sep_bot = tk.Frame(right, bg=p["border"], height=px(2, s, 2))
        self._task_sep_bot.pack(fill=tk.X)
        self._add_bar = tk.Frame(right, bg=p["surface_subtle"])
        self._add_bar.pack(fill=tk.X)
        self._add_row = tk.Frame(self._add_bar, bg=p["surface_subtle"])
        self._add_row.pack(fill=tk.X, padx=px(10, s), pady=px(8, s))

        self.task_entry = self._styled_entry(self._add_row)
        self.task_entry.master.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, px(8, s)))

        self.btn_add_task = RetroButton(
            self._add_row,
            text="Ajouter",
            command=self._add_task,
            font=self.fonts["btn"],
            variant="primary",
            scale=s,
            palette=p,
            outer_key="surface_subtle",
            padx=12,
            pady=4,
        )
        self.btn_add_task.pack(side=tk.LEFT)

    def _styled_entry(self, parent: tk.Frame, *, register: bool = True) -> tk.Entry:
        s = self._scale
        p = self.p
        border = px(2, s, 1)
        box = tk.Frame(
            parent,
            bg=p["surface_pure"],
            bd=0,
            highlightthickness=border,
            highlightbackground=p["border"],
            highlightcolor=p["indigo"],
        )
        entry = tk.Entry(
            box,
            font=self.fonts["input"],
            bg=p["surface_pure"],
            fg=p["ink"],
            insertbackground=p["indigo"],
            selectbackground=p["sel_bg"],
            selectforeground=p["sel_fg"],
            relief=tk.FLAT,
            bd=0,
            highlightthickness=0,
        )
        entry.pack(fill=tk.BOTH, expand=True, padx=px(7, s, 5), pady=px(5, s, 4))
        entry.bind("<FocusIn>", lambda _e: box.configure(highlightbackground=self.p["indigo"]))
        entry.bind("<FocusOut>", lambda _e: box.configure(highlightbackground=self.p["border"]))
        if register:
            self._entry_boxes.append((box, entry))
        return entry

    # ---------- barre de statut (bandeau encre du site) ----------
    def _build_statusbar(self, parent: tk.Frame) -> None:
        s = self._scale
        p = self.p
        strip = tk.Frame(parent, bg=p["status_bg"], height=px(26, s, 24))
        strip.pack(side=tk.BOTTOM, fill=tk.X)
        strip.pack_propagate(False)
        self._status_strip = strip

        self.status = tk.Label(
            strip,
            text="",
            bg=p["status_bg"],
            fg=p["status_fg"],
            font=self.fonts["mono_sm"],
            anchor="w",
        )
        self.status.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(px(12, s), px(8, s)))

        self._status_meta = tk.Label(
            strip,
            text=f"100 % local · GNU GPLv3 · {APP_CREATOR}",
            bg=p["status_bg"],
            fg=p["status_meta"],
            font=self.fonts["mono_sm"],
            anchor="e",
        )
        self._status_meta.pack(side=tk.RIGHT, padx=(px(8, s), px(12, s)))

    # ---------- scroll borné ----------
    def _bind_scroll(self, widget: tk.Widget) -> None:
        widget.bind("<MouseWheel>", self._on_wheel)
        widget.bind("<Button-4>", self._on_wheel_up)
        widget.bind("<Button-5>", self._on_wheel_down)

    def _on_inner_conf(self, _e: tk.Event) -> None:
        self.canvas.configure(scrollregion=self.canvas.bbox("all"))

    def _on_canvas_conf(self, e: tk.Event) -> None:
        self.canvas.itemconfigure(self._win_id, width=e.width)

    def _scroll_units(self, step: int) -> None:
        top, bottom = self.canvas.yview()
        if top <= 0.0 and bottom >= 1.0:
            return
        if step < 0 and top <= 0.0:
            return
        if step > 0 and bottom >= 1.0:
            return
        self.canvas.yview_scroll(step, "units")

    def _on_wheel(self, e: tk.Event) -> None:
        delta = getattr(e, "delta", 0)
        if delta == 0:
            return
        step = -max(1, abs(delta) // 120) if delta > 0 else max(1, abs(delta) // 120)
        self._scroll_units(step)

    def _on_wheel_up(self, _e: tk.Event) -> None:
        self._scroll_units(-1)

    def _on_wheel_down(self, _e: tk.Event) -> None:
        self._scroll_units(1)

    # ---------- persistance ----------
    def _save(self) -> None:
        save_data(self.data, self.data_file)

    # ---------- catégories ----------
    def _refresh_cats(self, *, select_first: bool = False, select_index: int | None = None) -> None:
        self.cat_list.delete(0, tk.END)
        for cat in self.data["categories"]:
            self.cat_list.insert(tk.END, f"  {cat['name']}")
        self.cat_count_lbl.configure(text=str(len(self.data["categories"])))

        if not self.data["categories"]:
            self.cat_title.configure(text="(aucune catégorie)")
            self._render_tasks()
            return

        if select_index is not None:
            idx = max(0, min(select_index, len(self.data["categories"]) - 1))
            self.cat_list.selection_clear(0, tk.END)
            self.cat_list.selection_set(idx)
            self._on_cat_select()
        elif select_first:
            self.cat_list.selection_clear(0, tk.END)
            self.cat_list.selection_set(0)
            self._on_cat_select()

    def _cur_cat_index(self) -> int | None:
        sel = self.cat_list.curselection()
        if not sel or not self.data["categories"]:
            return None
        idx = int(sel[0])
        return idx if 0 <= idx < len(self.data["categories"]) else None

    def _cur_cat(self) -> dict[str, Any] | None:
        idx = self._cur_cat_index()
        return self.data["categories"][idx] if idx is not None else None

    def _on_cat_select(self) -> None:
        cat = self._cur_cat()
        self.cat_title.configure(text=cat["name"] if cat else "(aucune catégorie)")
        self._render_tasks()
        self.canvas.yview_moveto(0.0)

    def _add_cat(self) -> None:
        name = self.newcat_entry.get().strip()
        if not name:
            return
        if any(c["name"].lower() == name.lower() for c in self.data["categories"]):
            self._info_dialog("Catégorie existante", f"La catégorie « {name} » existe déjà.")
            return
        self.data["categories"].append({"name": name, "tasks": []})
        self._save()
        self.newcat_entry.delete(0, tk.END)
        self._refresh_cats(select_index=len(self.data["categories"]) - 1)

    def _del_cat(self) -> None:
        idx = self._cur_cat_index()
        if idx is None:
            return
        cat = self.data["categories"][idx]
        count = len(cat["tasks"])
        detail = f" et ses {count} tâche(s)" if count else ""
        if not self._confirm_dialog(
            "Supprimer la catégorie",
            f"Supprimer « {cat['name']} »{detail} ?",
            confirm_label="Supprimer",
            danger=True,
        ):
            return
        del self.data["categories"][idx]
        self._save()
        self._refresh_cats(select_index=min(idx, len(self.data["categories"]) - 1))

    def _rename_cat(self) -> None:
        idx = self._cur_cat_index()
        if idx is None:
            return
        cat = self.data["categories"][idx]
        new_name = self._prompt_dialog("Renommer la catégorie", "Nouveau nom :", cat["name"])
        if not new_name or new_name == cat["name"]:
            return
        duplicate = any(
            i != idx and c["name"].lower() == new_name.lower()
            for i, c in enumerate(self.data["categories"])
        )
        if duplicate:
            self._info_dialog("Nom déjà utilisé", f"La catégorie « {new_name} » existe déjà.")
            return
        cat["name"] = new_name
        self._save()
        self._refresh_cats(select_index=idx)

    # ---------- dialogues modaux OS 96 ----------
    def _make_modal(self, title: str) -> tuple[tk.Toplevel, tk.Frame]:
        s = self._scale
        p = self.p
        top = tk.Toplevel(self)
        top.title(title)
        top.configure(bg=p["page_bg"])
        top.resizable(False, False)
        top.transient(self)
        try:
            icon_file = resource_path("icon.ico")
            if os.path.exists(icon_file):
                top.iconbitmap(icon_file)
        except Exception:
            pass

        card = ShadowCard(top, scale=s, palette=p)
        card.pack(fill=tk.BOTH, expand=True, padx=px(12, s), pady=px(12, s))
        return top, card.body

    def _center_modal(self, top: tk.Toplevel) -> None:
        top.update_idletasks()
        w = max(top.winfo_reqwidth(), px(320, self._scale, 300))
        h = top.winfo_reqheight()
        x = self.winfo_rootx() + max(0, (self.winfo_width() - w) // 2)
        y = self.winfo_rooty() + max(0, (self.winfo_height() - h) // 2)
        top.geometry(f"{w}x{h}+{x}+{y}")
        top.grab_set()
        top.focus_force()

    def _info_dialog(self, title: str, message: str) -> None:
        s = self._scale
        p = self.p
        top, body = self._make_modal(title)
        tk.Label(
            body,
            text=message,
            bg=p["surface"],
            fg=p["ink"],
            font=self.fonts["task"],
            wraplength=px(280, s, 260),
            justify=tk.LEFT,
        ).pack(padx=px(14, s), pady=(px(14, s), px(12, s)), anchor="w")
        bar = tk.Frame(body, bg=p["surface"])
        bar.pack(fill=tk.X, padx=px(14, s), pady=(0, px(12, s)))
        RetroButton(
            bar, text="OK", command=top.destroy, font=self.fonts["btn"], variant="ink", scale=s, palette=p
        ).pack(side=tk.RIGHT)
        top.bind("<Return>", lambda _e: top.destroy())
        top.bind("<Escape>", lambda _e: top.destroy())
        self._center_modal(top)
        self.wait_window(top)

    def _confirm_dialog(
        self,
        title: str,
        message: str,
        *,
        confirm_label: str = "Confirmer",
        danger: bool = False,
    ) -> bool:
        s = self._scale
        p = self.p
        result = [False]
        top, body = self._make_modal(title)
        tk.Label(
            body,
            text=message,
            bg=p["surface"],
            fg=p["ink"],
            font=self.fonts["task"],
            wraplength=px(300, s, 280),
            justify=tk.LEFT,
        ).pack(padx=px(14, s), pady=(px(14, s), px(14, s)), anchor="w")

        def accept() -> None:
            result[0] = True
            top.destroy()

        bar = tk.Frame(body, bg=p["surface"])
        bar.pack(fill=tk.X, padx=px(14, s), pady=(0, px(12, s)))
        RetroButton(
            bar,
            text=confirm_label,
            command=accept,
            font=self.fonts["btn"],
            variant="danger" if danger else "primary",
            scale=s,
            palette=p,
        ).pack(side=tk.RIGHT, padx=(px(6, s), 0))
        RetroButton(
            bar,
            text="Annuler",
            command=top.destroy,
            font=self.fonts["btn"],
            variant="ghost",
            scale=s,
            palette=p,
        ).pack(side=tk.RIGHT)
        top.bind("<Return>", lambda _e: accept())
        top.bind("<Escape>", lambda _e: top.destroy())
        self._center_modal(top)
        self.wait_window(top)
        return result[0]

    def _prompt_dialog(self, title: str, label: str, initial: str) -> str | None:
        s = self._scale
        p = self.p
        result: list[str | None] = [None]
        top, body = self._make_modal(title)
        tk.Label(body, text=label, bg=p["surface"], fg=p["ink_soft"], font=self.fonts["section"]).pack(
            padx=px(14, s), pady=(px(12, s), px(6, s)), anchor="w"
        )
        ent = self._styled_entry(body, register=False)
        ent.master.pack(fill=tk.X, padx=px(14, s), pady=(0, px(12, s)))
        ent.insert(0, initial)
        ent.select_range(0, tk.END)

        def accept() -> None:
            val = ent.get().strip()
            if val:
                result[0] = val
            top.destroy()

        bar = tk.Frame(body, bg=p["surface"])
        bar.pack(fill=tk.X, padx=px(14, s), pady=(0, px(12, s)))
        RetroButton(
            bar, text="Enregistrer", command=accept, font=self.fonts["btn"], variant="primary", scale=s, palette=p
        ).pack(side=tk.RIGHT, padx=(px(6, s), 0))
        RetroButton(
            bar, text="Annuler", command=top.destroy, font=self.fonts["btn"], variant="ghost", scale=s, palette=p
        ).pack(side=tk.RIGHT)
        ent.bind("<Return>", lambda _e: accept())
        top.bind("<Escape>", lambda _e: top.destroy())
        self._center_modal(top)
        ent.focus_set()
        self.wait_window(top)
        return result[0]

    # ---------- tâches ----------
    def _add_task(self) -> None:
        cat = self._cur_cat()
        if not cat:
            return
        text = " ".join(self.task_entry.get().splitlines()).strip()
        if not text:
            return
        cat["tasks"].append({"text": text, "done": False})
        self._save()
        self.task_entry.delete(0, tk.END)
        self._render_tasks()
        self.update_idletasks()
        self.canvas.yview_moveto(1.0)

    def _toggle(self, index: int) -> None:
        """Bascule l'état terminé en place sans détruire ni reconstruire la liste."""
        cat = self._cur_cat()
        if not cat or not (0 <= index < len(cat["tasks"])):
            return
        done = not cat["tasks"][index]["done"]
        cat["tasks"][index]["done"] = done
        self._save()

        if 0 <= index < len(self._row_refs):
            ref = self._row_refs[index]
            ref["chk"].set(done)
            txt: tk.Text = ref["txt"]
            txt.configure(
                fg=self.p["muted"] if done else self.p["ink"],
                font=self.fonts["task_done"] if done else self.fonts["task"],
            )
            self._sync_text_height(txt)
        self._update_status()

    def _del_task(self, index: int) -> None:
        cat = self._cur_cat()
        if not cat or not (0 <= index < len(cat["tasks"])):
            return
        del cat["tasks"][index]
        self._save()
        self._render_tasks()

    def _commit_text(self, index: int, widget: tk.Text) -> None:
        """Sauvegarde le texte édité ; restaure l'ancien texte si le champ a été vidé."""
        try:
            if not widget.winfo_exists():
                return
            cat = self._cur_cat()
            if not cat or not (0 <= index < len(cat["tasks"])):
                return
            raw = widget.get("1.0", "end-1c")
            cleaned = " ".join(raw.splitlines()).strip()
            current = cat["tasks"][index]["text"]
            if not cleaned:
                widget.delete("1.0", tk.END)
                widget.insert("1.0", current)
                self._sync_text_height(widget)
                return
            if cleaned != raw:
                widget.delete("1.0", tk.END)
                widget.insert("1.0", cleaned)
            if cleaned != current:
                cat["tasks"][index]["text"] = cleaned
                self._save()
                self._update_status()
            self._sync_text_height(widget)
        except Exception:
            pass

    def _sync_text_height(self, txt: tk.Text) -> None:
        """Ajuste la hauteur du widget Text au nombre réel de lignes affichées après retour à la ligne."""
        if not txt.winfo_exists() or txt.winfo_width() <= 1:
            return
        try:
            count = txt.count("1.0", "end", "displaylines")
            lines = int(count[0]) if isinstance(count, tuple) else int(count or 1)
        except Exception:
            lines = 1
        target = max(1, lines)
        if int(txt.cget("height")) != target:
            txt.configure(height=target)
            self.canvas.configure(scrollregion=self.canvas.bbox("all"))

    def _render_tasks(self) -> None:
        for child in self.inner.winfo_children():
            child.destroy()
        self.rows = []
        self._row_refs = []
        self._ind_frame = None
        self._ind = None

        cat = self._cur_cat()
        tasks = cat["tasks"] if cat else []
        s = self._scale
        p = self.p

        if not tasks:
            empty_msg = (
                "Aucune tâche — ajoutez-en une ci-dessous."
                if cat
                else "Ajoutez une catégorie à gauche pour commencer."
            )
            lbl = tk.Label(
                self.inner,
                text=empty_msg,
                bg=p["surface"],
                fg=p["muted"],
                font=self.fonts["task"],
                pady=px(28, s, 20),
            )
            lbl.pack(fill=tk.X)
            self._bind_scroll(lbl)
            self._update_status()
            return

        for idx, task in enumerate(tasks):
            done = bool(task["done"])
            row = tk.Frame(self.inner, bg=p["surface"])
            content = tk.Frame(row, bg=p["surface"])
            content.pack(fill=tk.X, padx=px(8, s, 6), pady=px(7, s, 5))

            grip = tk.Label(
                content,
                text="⋮⋮",
                font=self.fonts["grip"],
                bg=p["surface"],
                fg=p["grip"],
                cursor="fleur",
                padx=px(2, s, 2),
            )
            grip.pack(side=tk.LEFT, anchor="n", padx=(0, px(4, s)))

            chk = Checkbox(
                content,
                checked=done,
                command=lambda i=idx: self._toggle(i),
                scale=s,
                palette=p,
                bg=p["surface"],
            )
            chk.pack(side=tk.LEFT, anchor="n", padx=(0, px(8, s)), pady=(px(3, s, 2), 0))

            # La croix ✕ est packée à droite AVANT le widget Text : toujours visible même à 560 px.
            del_btn = tk.Label(
                content,
                text="✕",
                font=self.fonts["mono_sm"],
                bg=p["surface"],
                fg=p["muted"],
                cursor="hand2",
                padx=px(5, s, 4),
                pady=px(1, s, 1),
            )
            del_btn.pack(side=tk.RIGHT, anchor="n", padx=(px(6, s), 0))
            del_btn.bind("<Button-1>", lambda _e, i=idx: self._del_task(i))
            del_btn.bind(
                "<Enter>",
                lambda _e, b=del_btn: b.configure(bg=self.p["danger_bg"], fg=self.p["danger"]),
            )

            txt = tk.Text(
                content,
                height=1,
                width=1,
                font=self.fonts["task_done"] if done else self.fonts["task"],
                bg=p["surface"],
                fg=p["muted"] if done else p["ink"],
                relief=tk.FLAT,
                bd=0,
                highlightthickness=0,
                wrap="word",
                cursor="xterm",
                selectbackground=p["sel_bg"],
                selectforeground=p["sel_fg"],
                insertbackground=p["indigo"],
                undo=True,
            )
            txt.insert("1.0", task["text"])
            txt.pack(side=tk.LEFT, fill=tk.X, expand=True)

            txt.bind("<FocusOut>", lambda _e, i=idx, w=txt: self._commit_text(i, w))
            txt.bind("<Return>", lambda _e, i=idx, w=txt: self._on_task_return(i, w))
            txt.bind("<Control-a>", lambda _e, w=txt: self._on_task_select_all(w))
            txt.bind("<Configure>", lambda _e, w=txt: self._sync_text_height(w))
            txt.bind("<KeyRelease>", lambda _e, w=txt: self._sync_text_height(w))

            sep = tk.Frame(row, bg=p["border_soft"], height=1)
            sep.pack(fill=tk.X, padx=px(10, s, 6))
            row.pack(fill=tk.X)

            row_widgets = (row, content, grip, txt, del_btn)

            def _row_enter(_e: tk.Event, rw=row_widgets, c=chk, g=grip, db=del_btn) -> None:
                cur = self.p
                for w in rw:
                    if w is not db:
                        w.configure(bg=cur["surface_subtle"])
                db.configure(bg=cur["surface_subtle"])
                c.set_bg(cur["surface_subtle"])
                g.configure(fg=cur["ink_soft"])

            def _row_leave(_e: tk.Event, r=row, rw=row_widgets, c=chk, g=grip, db=del_btn) -> None:
                rx, ry = r.winfo_rootx(), r.winfo_rooty()
                px_m, py_m = self.winfo_pointerxy()
                if rx <= px_m < rx + r.winfo_width() and ry <= py_m < ry + r.winfo_height():
                    return
                cur = self.p
                for w in rw:
                    w.configure(bg=cur["surface"])
                db.configure(fg=cur["muted"])
                c.set_bg(cur["surface"])
                g.configure(fg=cur["grip"])

            del_btn.bind(
                "<Leave>",
                lambda _e, b=del_btn, r=row: b.configure(bg=r.cget("bg"), fg=self.p["muted"]),
            )

            for w in row_widgets:
                w.bind("<Enter>", _row_enter, add="+")
                w.bind("<Leave>", _row_leave, add="+")

            for w in (row, content, grip):
                w.bind("<ButtonPress-1>", lambda e, i=idx: self._drag_start(e, i))
                w.bind("<B1-Motion>", self._drag_motion)
                w.bind("<ButtonRelease-1>", self._drag_end)

            for w in (row, content, grip, chk, txt, del_btn, sep):
                self._bind_scroll(w)

            self.rows.append(row)
            self._row_refs.append({"row": row, "chk": chk, "txt": txt, "del": del_btn})

        self._update_status()
        if self._sync_after:
            try:
                self.after_cancel(self._sync_after)
            except Exception:
                pass
        self._sync_after = self.after_idle(self._sync_all_heights)

    def _sync_all_heights(self) -> None:
        self._sync_after = None
        for ref in self._row_refs:
            self._sync_text_height(ref["txt"])

    def _on_task_return(self, index: int, widget: tk.Text) -> str:
        self._commit_text(index, widget)
        self.task_entry.focus_set()
        return "break"

    @staticmethod
    def _on_task_select_all(widget: tk.Text) -> str:
        widget.tag_add("sel", "1.0", "end-1c")
        return "break"

    def _update_status(self) -> None:
        p = self.p
        cat = self._cur_cat()
        if not cat:
            self.status.configure(text="Aucune catégorie")
            self.cat_badge.configure(
                text="0 / 0", bg=p["surface_subtle"], fg=p["muted"], highlightbackground=p["border"]
            )
            return
        total = len(cat["tasks"])
        done = sum(1 for t in cat["tasks"] if t["done"])
        t_word = "tâche" if total <= 1 else "tâches"
        d_word = "terminée" if done <= 1 else "terminées"
        self.status.configure(text=f"{cat['name']} — {total} {t_word} · {done} {d_word}")

        if total > 0 and done == total:
            self.cat_badge.configure(
                text=f"✓ {done} / {total}",
                bg=p["gain_bg"],
                fg=p["gain_fg"],
                highlightbackground=p["gain"],
            )
        else:
            self.cat_badge.configure(
                text=f"{done} / {total}",
                bg=p["indigo_bg"],
                fg=p["indigo_fg"],
                highlightbackground=p["border"],
            )

    # ---------- drag & drop (réordonnancement & déplacement entre catégories) ----------
    def _make_indicator(self) -> tk.Frame:
        if self._ind_frame is None or not self._ind_frame.winfo_exists():
            self._ind_frame = tk.Frame(self.inner, bg=self.p["drag_ind"], height=px(3, self._scale, 3))
            self._ind_frame.pack_propagate(False)
        else:
            self._ind_frame.configure(bg=self.p["drag_ind"])
        return self._ind_frame

    def _clear_cat_hover(self) -> None:
        if self._hover_cat is not None:
            try:
                self.cat_list.itemconfigure(self._hover_cat, bg="", fg="")
            except Exception:
                pass
            self._hover_cat = None

    def _drag_start(self, e: tk.Event, idx: int) -> None:
        self._drag_index = idx
        self._dragging = False
        self._press_xy = (e.x_root, e.y_root)
        self._ind = idx
        self._drop_cat = None

    def _drag_motion(self, e: tk.Event) -> None:
        if self._drag_index is None:
            return
        if not self._dragging:
            if self._press_xy is None:
                return
            dx = e.x_root - self._press_xy[0]
            dy = e.y_root - self._press_xy[1]
            if dx * dx + dy * dy < 25:  # seuil 5 px
                return
            self._dragging = True
            ind = self._make_indicator()
            ind.pack_forget()
            if self._drag_index < len(self.rows):
                ind.pack(before=self.rows[self._drag_index], fill=tk.X, padx=px(8, self._scale))
            else:
                ind.pack(fill=tk.X, padx=px(8, self._scale))
        if not self.rows:
            return

        cl = self.cat_list
        x0, y0 = cl.winfo_rootx(), cl.winfo_rooty()
        x1, y1 = x0 + cl.winfo_width(), y0 + cl.winfo_height()
        if x0 <= e.x_root <= x1 and y0 <= e.y_root <= y1 and self.data["categories"]:
            idx = max(0, min(cl.nearest(e.y_root - y0), len(self.data["categories"]) - 1))
            if idx != self._hover_cat:
                self._clear_cat_hover()
                cl.itemconfigure(idx, bg=self.p["cat_drop_bg"], fg=self.p["cat_drop_fg"])
                self._hover_cat = idx
            self._drop_cat = idx
        else:
            self._clear_cat_hover()
            self._drop_cat = None

        y = e.y_root - self.inner.winfo_rooty()
        target = len(self.rows)
        for i, row in enumerate(self.rows):
            mid = row.winfo_rooty() - self.inner.winfo_rooty() + row.winfo_height() / 2
            if y < mid:
                target = i
                break
        if target != self._ind:
            self._ind = target
            ind = self._make_indicator()
            ind.pack_forget()
            if target < len(self.rows):
                ind.pack(before=self.rows[target], fill=tk.X, padx=px(8, self._scale))
            else:
                ind.pack(fill=tk.X, padx=px(8, self._scale))

    def _drag_end(self, _e: tk.Event) -> None:
        if self._drag_index is None:
            return
        src = self._drag_index
        was_dragging = self._dragging
        self._drag_index = None
        self._dragging = False
        self._press_xy = None

        if not was_dragging:
            self._drop_cat = None
            self._clear_cat_hover()
            return

        cat = self._cur_cat()
        drop_cat = self._drop_cat
        self._drop_cat = None
        self._clear_cat_hover()

        if cat and 0 <= src < len(cat["tasks"]):
            item = cat["tasks"][src]
            cur_idx = self._cur_cat_index()
            if drop_cat is not None and drop_cat != cur_idx and 0 <= drop_cat < len(self.data["categories"]):
                del cat["tasks"][src]
                self.data["categories"][drop_cat]["tasks"].append(item)
                self._save()
                self.cat_list.selection_clear(0, tk.END)
                self.cat_list.selection_set(drop_cat)
                self._on_cat_select()
                return

            dest = self._ind if self._ind is not None else src
            cat["tasks"].pop(src)
            if dest > src:
                dest -= 1
            dest = max(0, min(dest, len(cat["tasks"])))
            cat["tasks"].insert(dest, item)
            self._save()

        self._render_tasks()


# Alias de compatibilité ascendante
RetroTodo = Todo96


def main() -> None:
    if "--selftest" not in sys.argv:
        ensure_single_instance()
    app = Todo96()
    if "--selftest" in sys.argv:
        def _check() -> None:
            if sys.platform.startswith("win"):
                import ctypes

                ex = ctypes.windll.user32.GetWindowLongW(_window_hwnd(app), -20)
                print("EXSTYLE=0x%x APPWINDOW=%s SCALE=%.2f" % (ex, bool(ex & 0x40000), app._scale))
            else:
                print("SCALE=%.2f" % app._scale)
            app.destroy()

        app.update()
        app.after(500, _check)
    app.mainloop()


if __name__ == "__main__":
    main()
