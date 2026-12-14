# Maintenance de la cartographie Cagny

## Règles de mise à jour
- Conserver les deux applications, les cinq onglets, les identifiants stables et les schémas JSON. Ne pas modifier l’interface sauf demande explicite.
- Lire l’intégralité de chaque lot de veille ; dédoublonner les URLs et les reprises éditoriales sans effacer l’historique.
- Conserver les dates de collecte séparément des dates de publication ou des événements. Une date inconnue reste nulle ; aucune date de collecte ne doit servir artificiellement au graphique.
- Chaque acteur, position, relation, jalon, repère et point de vigilance doit renvoyer à des preuves et des sources URL qualifiées. Ne pas déduire une position d’une fonction, présence, contrat ou affiliation.
- Préserver les divergences et les périmètres, distinguer déclarations, études, actes administratifs et résultats constatés.
- Distinguer acteur direct et contextuel ; les médias et agrégats ne sont pas cumulés comme individus dans le graphique.
- Ne pas attribuer une dégradation à des personnes ou organisations sans preuve ; ne pas publier de coordonnées personnelles ou de détails opérationnels sensibles.
- Ajouter un audit daté dans `data/`, actualiser `data/meta.json`, exécuter `python validate.py`, puis les tests navigateur si disponibles. Vérifier le commit final et signaler les limites des contrôles.
