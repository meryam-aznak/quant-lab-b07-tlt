# B07 – améliorations V2 et préparation de la démonstration

Le projet du binôme est la base. La référence B07-v1 (46 configurations, résultats gelés et journal D08 original) est conservée. Les nouveaux essais sont une extension exploratoire, car les résultats du test initial étaient déjà connus lorsque cette extension a été conçue. Aucun nouveau test indépendant prospectif n'est revendiqué.

## Ce qui change

- Accueil en français : clôture TLT, capital, exposition, signal expliqué et calendrier NYSE. BUY = augmenter la position, SELL = la réduire, HOLD = conserver, WAIT = rester en cash ou attendre des données valides (motif affiché). Un HOLD déjà enregistré reste tel quel.
- Deux modes : stratégie de référence ARIMA + GARCH (D08 gelé) ; prévision exploratoire automatique avec choix sur RMSE validation (SARIMAX actuellement), sans écriture dans le journal. Pour cette dernière le risque reste fourni par GARCH sur les résidus ARIMA, pas par EWMA ; on ne prétend pas avoir validé un backtest de cette combinaison.
- Laboratoire : deux essais HistGradientBoosting (validation uniquement, réentraînement sur train+validation, test chronologique) et trois modèles de risque comparés sur les mêmes dates.
- D06/D08 : fonction d'exécution partagée. Les conventions V1 sont préservées : historique en prix ajustés, suivi prospectif en prix bruts sans distributions créditées. Une fonction d'opérations sur titres est disponible pour un futur protocole avec données de dividendes/splits validées ; elle ne modifie pas l'historique gelé.
- Calculateur VaR et ES en USD, export du journal et documentation de lancement.

## Résultats mesurés (source : reports/extensions_v2)
Sur 502 séances de validation et 459 séances de test, les rendements sont décimaux ; RMSE ci-dessous en points de pourcentage :

| Modèle | RMSE validation | RMSE test |
|---|---:|---:|
| SARIMAX | 1,0282 % | 0,7031 % |
| ARIMA | 1,0315 % | 0,6949 % |
| Gradient Boosting | 1,0492 % | 0,7031 % |

SARIMAX reste le choix sur validation ; ARIMA est meilleur au test selon RMSE, mais ne doit pas être choisi rétroactivement en raison de ce score.

| Risque | QLIKE validation | QLIKE test | Violations VaR95 test |
|---|---:|---:|---:|
| Variance constante | 1,062584 | 0,502986 | 6/459 |
| EWMA(0,94) | 1,056857 | 0,249665 | 23/459 |
| GARCH(1,1) | 1,062386 | 0,254128 | 17/459 |

EWMA se classe premier selon QLIKE validation ; la calibration des queues et le nombre de violations doivent aussi être interprétés. La référence GARCH reste inchangée dans D08. Les VaR/ES sont fondées sur une hypothèse normale et ne garantissent pas de perte maximale.

## Démo devant le professeur
1. Ouvrir Accueil en DEMO : expliquer TLT (obligations américaines long terme), SPY (comparateur), dates et signal WAIT.
2. Passer LIVE et actualiser ; vérifier la date réelle de clôture, la date d'acquisition et la prochaine séance. Si Yahoo ne répond pas, montrer DEMO ; ne pas présenter les chiffres gelés comme du temps réel.
3. Présenter Marché, puis le laboratoire : découpage train/validation/test, baselines, comparaison et choix sur validation ; montrer que le meilleur RMSE n'est pas forcément le meilleur rendement net.
4. Présenter risque, VaR/ES et conversion en USD, puis stratégies et backtest net de frais.
5. Montrer portefeuille virtuel et la différence replay/prospectif. Le journal fourni compte 0/5 séances vérifiées ; la séance du 28 décembre est enregistrée en attente. Ne pas créer de séances rétroactives. Le binôme peut lancer `python -m src.paper_daily --status` et, après clôture réelle et récupération validée, `python -m src.paper_daily` selon le guide D08.
6. Montrer les exports, tests et limites. Pas de courtier, pas d'ordre réel.

## Limites
Données quotidiennes Yahoo Finance, non flux tick temps réel. Clôture potentiellement retardée et prix ajustés révisables. Faible nombre d'ordres, coûts hypothétiques, décalage cible clôture-clôture / exécution ouverture, absence de distribution dans le journal prospectif. Première référence gelée intacte. Le PPTX d'origine décrit V1 ; utiliser les chiffres et commentaires de cette note en complément à la soutenance. Aucun déploiement externe ni nouvelle cotation n'a été réalisé dans cette mise à jour.

## Vérifications exécutées
- Suite pytest : 60 tests réussis, 8 sous-tests, 352 avertissements, environnement Linux Python 3.12. Les avertissements sont essentiellement des dépréciations. Log : reports/D09/pytest_results_v2.txt.
- Régression numérique : les dix configurations D06 donnent le même capital final (tolérance 0,000001 USD) et le même nombre d'ordres que V1 sur les 459 séances de test.
- L'état D08 est identique octet par octet à la copie originale, SHA-256 a56409c362cdc74e7dfd2834d786b6d5d6d7b1c7cab2c1ab389b63c146ac53f2.
- Le rapport final comporte 16 pages ; la synthèse tient sur 1 page. Les deux versions V1 sont archivées.
- L'installation Windows et une nouvelle acquisition Yahoo ne sont pas validées dans cet environnement V2.
