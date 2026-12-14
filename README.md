# Cartographie interactive — Cagny / Symbiose Data Park

Référentiel de veille initial au **14 décembre 2026** sur le projet de campus technologique de SEPIA Infrastructure à Cagny (Calvados). Deux applications statiques consomment les mêmes données JSON, sans serveur applicatif, CDN, installation JavaScript ni clé API.

## Publication sur GitHub Pages

1. Créer un dépôt `cartographies_Cagny` dans votre compte GitHub (ou sélectionner le dépôt vide prévu pour le projet).
2. Décompresser l’archive et placer **le contenu de son dossier racine** à la racine du dépôt, sur `main`. Conserver l’arborescence et le fichier `.nojekyll` (fichier caché).
3. Dans **Settings → Pages**, choisir **Deploy from a branch**, `main`, puis `/ (root)` et enregistrer.
4. Après le déploiement, ouvrir `https://Zoruohorse.github.io/cartographies_Cagny/` si le compte et le nom du dépôt sont bien ceux indiqués. L’adresse n’est pas encore publiée par la livraison de cette archive.

Alternative Git en ligne de commande (depuis le dossier décompressé, avec un dépôt distant préalablement créé et vide) :

```bash
git init -b main
git add .
git commit -m "Initialise la cartographie de Cagny"
git remote add origin https://github.com/Zoruohorse/cartographies_Cagny.git
git push -u origin main
```

## Prévisualisation locale

```bash
python -m http.server 8000
```

Ouvrir `http://localhost:8000/`. Ne pas ouvrir les fichiers directement en `file://` : le navigateur peut bloquer le chargement des JSON. Si Python est installé sous le nom `python3`, utiliser celui-ci.

## Fonctionnalités

La structure, la charte graphique, les cinq onglets et les interactions reprennent la version riche Fos–Jonquières (`Zoruohorse/cartographies_Fos`, commit `5dc8484f0ce40d782e61d230ad4ca42ac8566f68`). Les fichiers d’interface ont été adaptés localement à Cagny ; il ne s’agit pas d’une copie binaire du dépôt de référence. Les différences de contenu et les correctifs mineurs d’accessibilité et de comptage sont intentionnels.

- Accueil : choix de la vue cartes ou de la vue réseau ; accès croisés et retour à l’accueil.
- Vue cartes : recherche insensible aux accents sur noms, rôles, positions et preuves ; filtres combinables de catégorie et position avec compteurs ; réinitialisation ; fiches détaillées, degrés de certitude, preuves et sources cliquables ; navigation entre fiches liées et justification des relations.
- Synthèse des oppositions : axes thématiques et éléments documentaires.
- Points de vigilance et sources : notices, qualification, liens et dates séparant collecte/publication.
- Chronologie : jalons documentés et prévisionnels, repères techniques sourcés.
- Évolution des acteurs : histogramme empilé mensuel ; nouveaux acteurs, cumulés et par position ; choix du périmètre direct ou contextuel ; légende filtrante, sélection de période, recherche, liste des acteurs et sources, liste des dates non établies.
- Vue réseau : nœuds et arêtes interactifs, implantation dynamique, filtres, recherche, infobulles, surbrillance du voisinage, panneau de détail acteur et lien avec preuves, déplacement des nœuds, zoom, panoramique et recentrage.

## Arborescence et maintenance

```
index.html                        Accueil
apps/cards/index.html             Vue en cartes et cinq onglets
apps/network/index.html           Vue réseau
assets/css/                       Styles séparés (accueil, cartes, réseau, évolution)
assets/js/                        Chargeur partagé et trois modules d’interface
config/taxonomy.json              Catégories, positions, types de relations et évolution
 data/actors.json                  Entités, rôles, descriptions et preuves
 data/claims.json                  Qualifications de positions
 data/evidence.json                Éléments documentaires reformulés
 data/relations.json               Relations et preuves associées
 data/sources.json                 Notices et URL
 data/timeline.json                Première occurrence qualifiée de chaque acteur
 data/content.json                 État, chronologie et repères techniques
 data/cards-content.json           Synthèse et points de vigilance
 data/meta.json                    Métadonnées, date et empreinte du classeur
 data/qualification-audit-*.json   Traçabilité de l’analyse initiale / des mises à jour
 data.schema.json                  Inventaire du référentiel
validate.py                        Validation Python sans dépendances
 tests/                            Tests locaux navigateur (facultatifs)
```

Pour actualiser : identifier les sources nouvelles et leurs reprises, créer les preuves, actualiser les fiches et les liens, ne jamais modifier un identifiant stable, conserver la première date réellement documentée, compléter les jalons et vigilances, enregistrer la date de mise à jour dans `meta.json` et créer un audit daté. Les vues se recalculent à partir des JSON. Exécuter `python validate.py` avant tout commit. Le validateur contrôle les références, les identifiants, les types, la chronologie, les sources et la présence des cinq onglets.

## Méthode documentaire

11 ressources du classeur transmis ont été qualifiées, enrichies par neuf références publiques. L'audit donne un résumé par ligne, le lien, la date de collecte, la date de publication lorsqu’établie et la méthode de qualification. Le classeur brut et ses textes intégraux ne sont pas publiés. Les sources de presse non rouvertes sont signalées ; les pages 1–3 de l’annexe Hypathie et la délibération d’une page ont été vérifiées visuellement. Les positions inconnues restent « non établies ». Les annonces industrielles ne sont pas des autorisations, des engagements contractuels ou des impacts mesurés. Les dates sans preuve ne sont pas inventées ; les acteurs contextuels et agrégats sont distingués. Les nombres de signatures sont dynamiques. Aucune responsabilité pour les dégradations n’est inférée.

## Tests

`python validate.py` vérifie les données et les fichiers. Le test facultatif `tests/smoke_test.py` requiert Playwright Python et Chromium (ou le navigateur Chromium installé via Playwright). Il lance son propre serveur HTTP temporaire et vérifie les principales interactions. Le résultat de validation de la livraison est consigné dans `tests/validation-result.json`. Dans l’environnement de création, la navigation HTTP locale a été bloquée par le navigateur (`ERR_BLOCKED_BY_ADMINISTRATOR`) ; les 27 contrôles ont donc été exécutés dans Chromium via injection de HTML/CSS/JS et simulation des réponses JSON locales (`CAGNY_OFFLINE_TEST=1 python tests/smoke_test.py`). Ce mode ne teste pas le chargement des modules par HTTP, ni la navigation entre URL. Le mode normal du test reste disponible pour votre environnement. Aucun déploiement distant n’a été réalisé par cette archive.
