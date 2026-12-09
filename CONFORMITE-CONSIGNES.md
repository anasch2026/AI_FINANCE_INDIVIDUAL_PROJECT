# Contrôle contre les consignes officielles

Sources : instructions/AI_for_Finance_Capstone_Guidelines.pdf, sections 2 à 7 ; instructions/AI_for_Finance_Capstone_Rubric.pdf, critères 1 à 5. Il s'agit d'un contrôle de preuves et de limites, pas d'une auto-attribution de note.

| Exigence | Preuve dans cette version | État |
|---|---|---|
| Type A : objectif économique et benchmark | Section 1 : allocation mensuelle, Sharpe net, alpha, coûts et décision de validation | Présent |
| Résumé de 250 mots maximum, résultats chiffrés | 247 mots ; dataset, modèles, résultats et verdict | Vérifié |
| Corps de 2 000 à 3 000 mots | 2 740 hors références, 2 844 avec références (indiqué sur la couverture) | Vérifié |
| Cinq sections officielles | Abstract ; Introduction and Business Problem ; Data and Methodology ; Empirical Results ; Conclusion and Implementation Risks | Vérifié |
| Traitement des données et modèle | Retards, labels achevés, fenêtre glissante, données manquantes, pooling, hyperparamètres et CV interne | Présent ; limites du scaler et de l'early stopping déclarées |
| Valeur financière et robustesse | Tables 2, 3 et 5 : Sharpe, alpha, coûts, placebos, stabilité, DSR, drawdown, turnover et comparaison appariée | Concordance avec les rapports vérifiée |
| Analyse d'erreurs | Tables 4 et 6, diagnostic par année, coefficients, permutations et optimisation imbriquée | Sources conservées, pas de causalité revendiquée |
| Risques de mise en œuvre | Section 4 : surapprentissage, limites des données, charge de calcul et préparation réglementaire | Présent ; durée du rejeu mesurée, sans prétendre avoir validé une conformité juridique |
| Code documenté et dépendances | README, requirements, framework/tests complets et snapshots gelés | Fourni |
| Reconstruction de tous les tableaux et figures | python -B reproduce.py ; verify_submission.py ; contrôle dans un second dossier | Exécutée et vérifiée depuis les sorties sauvegardées |
| Réexécution des expériences | Rejeu in-sample 2005–2022 des sept cartes exécutées (replay_in_sample.py), autorisé par Anas le 9 décembre 2026 | Les six cartes du capstone reproduisent leurs lignes de registre à six décimales ; aucun holdout rouvert, aucun verdict changé |
| Présentation de deux minutes maximum | 4 diapositives, 249 mots ; estimation à débit explicite | Support prêt ; débit réel à chronométrer par Anas |
| Déclaration IA et travail antérieur | Annexe A, licence MIT et attribution Sami Andaloussi | Conservés |
| Responsabilité individuelle | defence-qa.md et texte oral | À maîtriser personnellement par Anas |

## Limites à conserver

Le drawdown maximal et le turnover, absents des rapports archivés, proviennent du rejeu in-sample (tableau 5 du manuscrit). La comparaison appariée avec la règle utilise la mesure du framework (lab.compare.difference) sur les fenêtres communes ; la règle, dont le commit 9a00fbb manque, est rejouée sous le lab actuel. Ces ajouts sont post-hoc et descriptifs. Une optimisation imbriquée des hyperparamètres des arbres (tableau 6, prévisions seulement, avant 2023) laisse le R² négatif. Les holdouts antérieurs déjà vus et les cartes retirées/non exécutées restent déclarés.

## Rendu visuel

Le manuscrit a été exporté puis rendu par LibreOffice en douze pages ; la couverture et les tableaux 5 et 6 ont été inspectés après les derniers ajouts. Les quatre diapositives principales et les quinze diapositives de secours ont été rendues et inspectées. Les colonnes du Word, la lisibilité des tableaux, les légendes et la présentation des probabilités logistiques ont été corrigées. Il s’agit d’un contrôle du rendu LibreOffice, pas d’une affirmation sur toutes les versions de Microsoft Office.

## Dernière relecture

Voir capstone/RELECTURE-FINALE.md. Les contrôles supplémentaires vérifient aussi la concordance de tous les paragraphes, légendes et figures du Word avec ses sources, le texte oral et le tableau financier des diapositives. Les chiffres des expériences et du diagnostic restent identiques.
