# Contribuer à Todo96

Merci de votre intérêt ! Ce projet est un logiciel libre publié sous licence **GNU GPLv3 ou ultérieure (`GPL-3.0-or-later`)** — une licence **Copyleft forte** garantissant que le code et ses dérivés restent libres, auditables et ouverts à toutes et tous.

## Principes directeurs

1. **Simplicité et sobriété** : Todo96 est volontairement minimaliste. Avant de proposer une fonctionnalité, demandez-vous si elle alourdit l’interface ou le code. Privilégiez la fiabilité, la rapidité et la lisibilité.
2. **Zéro dépendance runtime externe** : l’application repose exclusivement sur la bibliothèque standard Python et `tkinter`.
3. **100 % local et confidentiel** : aucun appel réseau, aucune télémétrie, aucune donnée personnelle collectée.
4. **Cohérence visuelle** : respecter la palette et la hiérarchie rétro-éditoriale définies dans `theme.py` (calées sur *Le coût de la transition*).

## Lancer le projet et les tests localement

```bash
# Lancer l'application
python app.py

# Exécuter les tests (aucun paquet tiers requis)
python -m unittest discover -s tests -v

# Reconstruire l'exécutable Windows (optionnel)
pip install -r requirements-dev.txt
python make_icon.py
python -m PyInstaller --noconfirm --clean Todo96.spec
```

## En-têtes SPDX & Licence

Chaque fichier source créé ou modifié porte l’en-tête :

```python
# SPDX-License-Identifier: GPL-3.0-or-later
```

En ouvrant une Pull Request, vous acceptez de publier vos contributions sous licence **GNU GPL-3.0-or-later**.
