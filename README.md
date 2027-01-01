# veille-formation
Veille formation mensuelle e-Déaux, affichée sur edeaux.com/veille.html

- `editions/AAAA-MM.json` : contenu d'une édition
- `generer.py` : fabrique `index.html` et refuse de publier un article hors fenêtre (mois précédent), sans date, ou déjà cité
- `gabarit.json` : mise en page

Règles de sources contrôlées par `generer.py` : 2 articles maximum par média et par rubrique. Champ facultatif `"recoupe": {"source": "...", "url": "..."}` : seconde source, sur un autre site, affichée sur la carte.
Champ facultatif `libelle` dans `recoupe` : mettre "À compléter avec" quand la seconde source éclaire le sujet sans confirmer l'article (la confiance reste alors `probable`).
