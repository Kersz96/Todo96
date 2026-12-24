# SPDX-License-Identifier: GPL-3.0-or-later
# -*- coding: utf-8 -*-
"""Génère icon.ico dans la direction artistique rétro-éditoriale de Todo96."""

from PIL import Image, ImageDraw

SIZE = 256

# Palette alignée sur theme.py & « Le coût de la transition »
PAGE_BG = (243, 233, 219, 255)   # #f3e9db
SURFACE = (255, 250, 240, 255)   # #fffaf0
PURE = (255, 253, 248, 255)      # #fffdf8
ORANGE = (234, 115, 23, 255)     # #ea7317
INK = (28, 25, 23, 255)          # #1c1917
GAIN = (22, 121, 75, 255)        # #16794b
INDIGO = (79, 75, 201, 255)      # #4f4bc9
MUTED = (104, 98, 91, 255)       # #68625b
YELLOW = (245, 190, 45, 255)     # #f5be2d


def generate_icon(output_path: str = "icon.ico") -> None:
    img = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    # Ombre portée dure OS 96 (décalage bas-droite)
    d.rounded_rectangle([20, 20, SIZE - 6, SIZE - 6], radius=26, fill=INK)

    # Cadre fenêtre principal (remplissage parchemin)
    d.rounded_rectangle([10, 10, SIZE - 18, SIZE - 18], radius=26, fill=PAGE_BG)

    # Barre de titre orange signature (sans ligne horizontale parasite au milieu)
    d.rounded_rectangle([10, 10, SIZE - 18, 76], radius=26, fill=ORANGE)
    d.rectangle([10, 44, SIZE - 18, 76], fill=ORANGE)

    # Contour extérieur net + filet de séparation sous la barre de titre
    d.rounded_rectangle([10, 10, SIZE - 18, SIZE - 18], radius=26, fill=None, outline=INK, width=9)
    d.line([14, 76, SIZE - 22, 76], fill=INK, width=9)

    # Damier 2×2 (.brand-mark) à gauche de la barre de titre
    bx, by, cell, gap = 36, 30, 13, 4
    d.rectangle([bx, by, bx + cell, by + cell], fill=INK)
    d.rectangle([bx + cell + gap, by, bx + 2 * cell + gap, by + cell], fill=SURFACE)
    d.rectangle([bx, by + cell + gap, bx + cell, by + 2 * cell + gap], fill=SURFACE)
    d.rectangle([bx + cell + gap, by + cell + gap, bx + 2 * cell + gap, by + 2 * cell + gap], fill=INK)

    # Boutons carrés OS 96 à droite de la barre de titre
    for ox, fill in ((SIZE - 58, SURFACE), (SIZE - 90, YELLOW)):
        d.rectangle([ox, 33, ox + 22, 55], fill=fill, outline=INK, width=4)

    # Carte papier ivoire + ombre portée dure interne
    d.rounded_rectangle([38, 102, SIZE - 36, SIZE - 36], radius=12, fill=INK)
    d.rounded_rectangle([32, 96, SIZE - 42, SIZE - 42], radius=12, fill=SURFACE, outline=INK, width=7)

    # Ligne 1 : case cochée vert émeraude (#16794b) + barre texte encre
    d.rectangle([54, 118, 98, 162], fill=GAIN, outline=INK, width=6)
    d.line([65, 141, 75, 151, 89, 130], fill=SURFACE, width=8, joint="curve")
    d.rounded_rectangle([114, 127, SIZE - 62, 141], radius=5, fill=INK)
    d.rounded_rectangle([114, 149, SIZE - 90, 159], radius=4, fill=MUTED)

    # Ligne 2 : case ouverte + barre accent indigo (#4f4bc9)
    d.rectangle([54, 174, 98, 204], fill=PURE, outline=INK, width=6)
    d.rounded_rectangle([114, 182, SIZE - 74, 196], radius=5, fill=INDIGO)

    sizes = [256, 128, 64, 48, 32, 16]
    icons = [img.resize((s, s), Image.Resampling.LANCZOS) for s in sizes]
    icons[0].save(output_path, format="ICO", sizes=[(s, s) for s in sizes])
    print("icon.ico généré :", sizes)


if __name__ == "__main__":
    generate_icon()
