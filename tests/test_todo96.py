# SPDX-License-Identifier: GPL-3.0-or-later
# -*- coding: utf-8 -*-
"""Suite de tests automatisés Todo96 (stockage atomique + interface Tkinter)."""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import app as app_mod  # noqa: E402
import storage  # noqa: E402
import theme  # noqa: E402


class TestStorage(unittest.TestCase):
    def test_default_data_returns_fresh_copies(self) -> None:
        a = storage.default_data()
        b = storage.default_data()
        a["categories"][0]["name"] = "Modifié"
        self.assertNotEqual(a["categories"][0]["name"], b["categories"][0]["name"])

    def test_load_missing_or_corrupt_falls_back(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "missing.json"
            self.assertEqual(storage.load_data(p)["categories"][0]["name"], "Général")

            p.write_text("{corrupt json", encoding="utf-8")
            self.assertEqual(storage.load_data(p)["categories"][0]["name"], "Général")

            p.write_text("[]", encoding="utf-8")
            self.assertEqual(storage.load_data(p)["categories"][0]["name"], "Général")

    def test_sanitize_filters_invalid_entries(self) -> None:
        raw = {
            "categories": [
                "not-a-dict",
                {"name": "   ", "tasks": []},
                {
                    "name": "  Perso  ",
                    "tasks": [
                        {"text": "Ligne 1\nLigne 2", "done": 1},
                        {"text": "   ", "done": False},
                        "bad",
                    ],
                },
                {"name": "Vide", "tasks": []},
            ]
        }
        cleaned = storage.sanitize_data(raw)
        self.assertIsNotNone(cleaned)
        assert cleaned is not None
        self.assertEqual(len(cleaned["categories"]), 2)
        self.assertEqual(cleaned["categories"][0]["name"], "Perso")
        self.assertEqual(
            cleaned["categories"][0]["tasks"],
            [{"text": "Ligne 1 Ligne 2", "done": True}],
        )
        self.assertEqual(cleaned["categories"][1], {"name": "Vide", "tasks": []})

    def test_save_data_is_atomic_and_roundtrips_utf8(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "todolist_data.json"
            payload = {
                "categories": [
                    {"name": "Été — tâches", "tasks": [{"text": "Café & pain", "done": True}]}
                ]
            }
            self.assertTrue(storage.save_data(payload, p))
            leftovers = [f.name for f in Path(tmp).iterdir() if f.name != p.name]
            self.assertEqual(leftovers, [])
            self.assertEqual(storage.load_data(p), payload)
            self.assertEqual(json.loads(p.read_text(encoding="utf-8")), payload)

    def test_sanitize_preserves_valid_theme_only(self) -> None:
        raw_dark = {"categories": [{"name": "A", "tasks": []}], "theme": "dark"}
        self.assertEqual(storage.sanitize_data(raw_dark)["theme"], "dark")

        raw_bad = {"categories": [{"name": "A", "tasks": []}], "theme": "neon"}
        self.assertNotIn("theme", storage.sanitize_data(raw_bad))

    def test_resolve_data_path_does_not_create_empty_json(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            fake_module = Path(tmp) / "app.py"
            fake_module.write_text("", encoding="utf-8")
            resolved = storage.resolve_data_path(frozen=False, module_file=str(fake_module))
            self.assertEqual(resolved, (Path(tmp) / storage.DATA_FILENAME).resolve())
            self.assertFalse(resolved.exists())


class TestTodo96UI(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.data_file = Path(self._tmp.name) / "todolist_data.json"
        self.app = app_mod.Todo96(data_file=self.data_file)
        self.app.update()

    def tearDown(self) -> None:
        try:
            self.app.destroy()
        except Exception:
            pass
        self._tmp.cleanup()

    def _row_widgets(self, idx: int) -> dict:
        return self.app._row_refs[idx]

    def test_palette_matches_reference_site(self) -> None:
        self.assertEqual(self.app.title_lbl.cget("bg"), theme.ORANGE)
        self.assertEqual(self.app.cat_list.cget("selectbackground"), theme.INDIGO)
        self.assertEqual(self.app.status.cget("bg"), theme.INK)
        self.assertEqual(self.app.canvas.cget("bg"), theme.SURFACE)

    def test_add_edit_toggle_delete_task_and_persistence(self) -> None:
        self.app.task_entry.insert(0, "tâche test")
        self.app._add_task()
        self.app.update()

        cat0 = self.app.data["categories"][0]
        idx = next(i for i, t in enumerate(cat0["tasks"]) if t["text"] == "tâche test")

        # Édition en place via le widget Text
        ref = self._row_widgets(idx)
        w = ref["txt"]
        w.delete("1.0", "end")
        w.insert("1.0", "tâche modifiée")
        self.app._commit_text(idx, w)
        self.app.update()
        self.assertEqual(cat0["tasks"][idx]["text"], "tâche modifiée")

        # Champ vidé -> restauration du texte précédent
        w.delete("1.0", "end")
        self.app._commit_text(idx, w)
        self.assertEqual(w.get("1.0", "end-1c"), "tâche modifiée")

        # Toggle en place : le widget ligne n'est pas recréé
        row_before = self.app.rows[idx]
        self.app._toggle(idx)
        self.app.update()
        self.assertIs(self.app.rows[idx], row_before)
        self.assertTrue(cat0["tasks"][idx]["done"])
        self.assertEqual(w.cget("fg"), theme.MUTED)

        # Persistance vérifiée sur disque
        reloaded = storage.load_data(self.data_file)
        self.assertTrue(reloaded["categories"][0]["tasks"][idx]["done"])

        # Suppression
        before_count = len(cat0["tasks"])
        self.app._del_task(idx)
        self.app.update()
        self.assertEqual(len(cat0["tasks"]), before_count - 1)

    def test_reorder_and_cross_category_drag(self) -> None:
        self.app.task_entry.insert(0, "tâche mobile")
        self.app._add_task()
        self.app.update()

        cat0 = self.app.data["categories"][0]
        idx = len(cat0["tasks"]) - 1
        evt = SimpleNamespace(x_root=0, y_root=0)

        # Réordonnancement vers la position 0
        self.app._drag_index = idx
        self.app._dragging = True
        self.app._ind = 0
        self.app._drop_cat = None
        self.app._drag_end(evt)
        self.app.update()
        self.assertEqual(cat0["tasks"][0]["text"], "tâche mobile")

        # Déplacement vers la catégorie 1
        self.app._drag_index = 0
        self.app._dragging = True
        self.app._ind = 0
        self.app._drop_cat = 1
        self.app._drag_end(evt)
        self.app.update()

        cat1 = self.app.data["categories"][1]
        self.assertIn("tâche mobile", [t["text"] for t in cat1["tasks"]])
        self.assertNotIn("tâche mobile", [t["text"] for t in cat0["tasks"]])
        self.assertEqual(self.app._cur_cat_index(), 1)

    def test_narrow_window_keeps_delete_visible_and_scroll_bounded(self) -> None:
        for k in range(28):
            self.app.task_entry.insert(0, f"tâche numéro {k}")
            self.app._add_task()
        self.app.geometry("560x380")
        self.app.update_idletasks()
        self.app.update()

        del_btn = self._row_widgets(0)["del"]
        self.assertTrue(del_btn.winfo_ismapped())
        self.assertLess(
            del_btn.winfo_rootx() + del_btn.winfo_width(),
            self.app.winfo_rootx() + self.app.winfo_width(),
        )

        # Remonte tout en haut puis vérifie le blocage en haut
        self.app.canvas.yview_moveto(0.0)
        self.app.update()
        self.app._on_wheel(SimpleNamespace(delta=120))
        self.app.update()
        top0, _ = self.app.canvas.yview()
        self.assertEqual(top0, 0.0)

        # Descend jusqu'en bas puis vérifie le blocage en bas
        for _ in range(250):
            self.app._on_wheel(SimpleNamespace(delta=-120))
        self.app.update()
        top1, bottom1 = self.app.canvas.yview()
        self.assertGreaterEqual(bottom1, 1.0)
        self.assertGreater(top1, 0.0)
        for _ in range(40):
            self.app._on_wheel(SimpleNamespace(delta=-120))
        self.app.update()
        self.assertEqual(self.app.canvas.yview(), (top1, bottom1))

    def test_text_selection_preserves_category_selection(self) -> None:
        self.app.task_entry.insert(0, "tâche sélectionnable ici")
        self.app._add_task()
        self.app.update()

        txt = self._row_widgets(len(self.app.rows) - 1)["txt"]
        before = self.app.cat_list.curselection()

        txt.event_generate("<ButtonPress-1>", x=5, y=5)
        txt.event_generate("<B1-Motion>", x=60, y=5)
        txt.event_generate("<B1-Motion>", x=120, y=5)
        txt.event_generate("<ButtonRelease-1>", x=120, y=5)
        self.app.update()

        self.assertEqual(self.app.cat_list.curselection(), before)
        self.assertTrue(bool(txt.tag_ranges("sel")))

    def test_long_text_wraps_and_updates_height(self) -> None:
        self.app.geometry("920x580")
        self.app.update_idletasks()
        self.app.update()

        self.app.task_entry.insert(0, "mot " * 60)
        self.app._add_task()
        self.app.update_idletasks()
        self.app.update()

        txt = self._row_widgets(len(self.app.rows) - 1)["txt"]
        self.app._sync_text_height(txt)
        self.app.update_idletasks()
        h_wide = int(txt.cget("height"))

        self.app.geometry("560x380")
        self.app.update_idletasks()
        self.app.update()
        self.app._sync_text_height(txt)
        self.app.update_idletasks()
        h_narrow = int(txt.cget("height"))

        count = txt.count("1.0", "end", "displaylines")
        lines = int(count[0]) if isinstance(count, tuple) else int(count or 1)
        self.assertGreater(h_narrow, h_wide)
        self.assertEqual(h_narrow, lines)

    def test_add_category_creates_and_selects_it(self) -> None:
        self.app.newcat_entry.insert(0, "Projet libre")
        self.app._add_cat()
        self.app.update()
        self.assertEqual(self.app._cur_cat()["name"], "Projet libre")
        self.assertEqual(self.app.cat_title.cget("text"), "Projet libre")

    def test_dark_mode_switch_applies_and_persists(self) -> None:
        # Démarre en mode clair
        self.assertFalse(self.app._dark)
        self.assertEqual(self.app.canvas.cget("bg"), theme.LIGHT_PALETTE["surface"])

        # Bascule vers le mode sombre via le switch haut-gauche
        self.app.theme_switch.toggle()
        self.app.update()
        self.assertTrue(self.app._dark)
        self.assertEqual(self.app.canvas.cget("bg"), theme.DARK_PALETTE["surface"])
        self.assertEqual(self.app.title_lbl.cget("bg"), theme.DARK_PALETTE["titlebar_bg"])
        self.assertEqual(self.app.status.cget("bg"), theme.DARK_PALETTE["status_bg"])
        self.assertEqual(storage.load_data(self.data_file).get("theme"), "dark")

        # Vérifie que le rechargement restaure bien le mode sombre
        app2 = app_mod.Todo96(data_file=self.data_file)
        try:
            app2.update()
            self.assertTrue(app2._dark)
            self.assertEqual(app2.canvas.cget("bg"), theme.DARK_PALETTE["surface"])
        finally:
            app2.destroy()

        # Retour en mode clair
        self.app.theme_switch.toggle()
        self.app.update()
        self.assertFalse(self.app._dark)
        self.assertEqual(self.app.canvas.cget("bg"), theme.LIGHT_PALETTE["surface"])
        self.assertEqual(storage.load_data(self.data_file).get("theme"), "light")

    def test_aero_snap_drag_left_right_max_and_unsnap(self) -> None:
        work = app_mod.monitor_work_area(self.app)
        wx, wy, ww, wh = work

        # Position normale initiale
        self.app.geometry(f"800x520+{wx + 120}+{wy + 90}")
        self.app.update_idletasks()
        self.app.update()

        # Glisser vers le bord gauche -> aimantation moitié gauche
        self.app._win_press(SimpleNamespace(x_root=wx + 220, y_root=wy + 105))
        self.app._win_move(SimpleNamespace(x_root=wx + 4, y_root=wy + wh // 2))
        self.app.update()
        self.assertIsNotNone(self.app._pending_snap)
        self.assertEqual(self.app._pending_snap[0], "left")
        self.app._win_release(SimpleNamespace(x_root=wx + 4, y_root=wy + wh // 2))
        self.app.update()

        self.assertEqual(self.app._snap_state, "left")
        self.assertFalse(self.app._maximized)
        self.assertEqual(self.app.winfo_x(), wx)
        self.assertEqual(self.app.winfo_width(), max(ww // 2, self.app._min_w))
        self.assertEqual(self.app.winfo_height(), wh)

        # Tirer la barre de titre loin du bord -> détachement et retour à la taille normale
        self.app._win_press(SimpleNamespace(x_root=wx + 200, y_root=wy + 16))
        self.app._win_move(SimpleNamespace(x_root=wx + 420, y_root=wy + 180))
        self.app.update()
        self.app._win_release(SimpleNamespace(x_root=wx + 420, y_root=wy + 180))
        self.app.update()

        self.assertIsNone(self.app._snap_state)
        self.assertEqual(self.app.winfo_width(), 800)
        self.assertEqual(self.app.winfo_height(), 520)

        # Glisser vers le bord haut -> maximisation plein écran utile
        self.app._win_press(SimpleNamespace(x_root=wx + 420, y_root=wy + 180))
        self.app._win_move(SimpleNamespace(x_root=wx + ww // 2, y_root=wy + 2))
        self.app.update()
        self.app._win_release(SimpleNamespace(x_root=wx + ww // 2, y_root=wy + 2))
        self.app.update()

        self.assertEqual(self.app._snap_state, "max")
        self.assertTrue(self.app._maximized)
        self.assertEqual(self.app.btn_max.cget("text"), "❐")
        self.assertEqual(self.app.winfo_width(), ww)
        self.assertEqual(self.app.winfo_height(), wh)


class TestSnapZones(unittest.TestCase):
    def test_snap_zones_multimonitor_and_corners(self) -> None:
        # Second écran décalé à droite (1920..3840 x 0..1040)
        work = (1920, 0, 1920, 1040)
        self.assertEqual(
            app_mod.compute_snap_zone(1925, 500, work),
            ("left", (1920, 0, 960, 1040)),
        )
        self.assertEqual(
            app_mod.compute_snap_zone(3835, 500, work),
            ("right", (2880, 0, 960, 1040)),
        )
        self.assertEqual(
            app_mod.compute_snap_zone(2600, 4, work),
            ("max", (1920, 0, 1920, 1040)),
        )
        self.assertEqual(
            app_mod.compute_snap_zone(1922, 20, work),
            ("top_left", (1920, 0, 960, 520)),
        )
        self.assertEqual(
            app_mod.compute_snap_zone(3838, 1020, work),
            ("bottom_right", (2880, 520, 960, 520)),
        )
        self.assertIsNone(app_mod.compute_snap_zone(2500, 400, work))

    def test_small_monitor_falls_back_from_quarter_to_half(self) -> None:
        work = (0, 0, 1280, 700)  # moitié hauteur = 350 < min_h (380)
        self.assertEqual(
            app_mod.compute_snap_zone(2, 10, work, min_w=560, min_h=380),
            ("left", (0, 0, 640, 700)),
        )


if __name__ == "__main__":
    unittest.main()
