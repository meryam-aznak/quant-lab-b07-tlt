# D04 — Module de risque

**Quant Lab | B07 – TLT | Présentation du livrable**

## 1. Objectif

Dans le D03, nous avons prédit les rendements de TLT avec ARIMA(1,0,1). Mais prévoir une hausse ne suffit pas pour décider d’investir : il faut aussi connaître le risque associé.

**Notre objectif : prévoir la volatilité de la prochaine séance et estimer les pertes potentielles.**

## 2. Démarche suivie

```mermaid
flowchart TD
    A[D02 - Données TLT] --> B[D03 - ARIMA]
    B --> C[Résidus ARIMA]
    C --> D[Test ARCH-LM]
    D --> E[GARCH 1,1]
    E --> F[Volatilité prévue]
    B --> G[VaR et Expected Shortfall]
    F --> G
    G --> H[Vérification des prévisions]
    H --> I[D06 - Stratégie filtrée par risque]
```

## 3. Analyse des résidus et test ARCH-LM

Les résidus sont les écarts entre les rendements réels et les rendements prévus par ARIMA. Nous les avons analysés pour vérifier si les fortes variations ont tendance à se regrouper dans le temps.

Le test ARCH-LM permet de détecter ce phénomène. Une p-value inférieure à 0,05 indique un effet ARCH significatif. Les valeurs obtenues avant GARCH sont proches de zéro : cela justifie l’utilisation d’un modèle de volatilité.

## 4. Mise en place de GARCH(1,1)

GARCH prévoit la volatilité de la prochaine séance en tenant compte des chocs passés et de la volatilité précédente.

Nous avons choisi GARCH(1,1) parce qu’il est simple, interprétable et adapté aux séries financières.

| ARIMA | GARCH |
|---|---|
| Prévoit le rendement attendu | Prévoit la volatilité |
| Estime la direction et l’ampleur du rendement | Estime l’incertitude autour de la prévision |

### Paramètres du modèle final

| Paramètre | Valeur | Interprétation |
|---|---:|---|
| Oméga | 0,01973 | Constante de variance (en points de pourcentage au carré) |
| Alpha | 0,09353 | Réaction aux chocs récents |
| Bêta | 0,88787 | Persistance de la volatilité précédente |
| Alpha + bêta | 0,98140 | Les chocs de volatilité peuvent persister |

## 5. Comment avons-nous vérifié GARCH ?

Nous avons réalisé le test ARCH-LM une deuxième fois sur les résidus standardisés, c’est-à-dire les erreurs ajustées selon la volatilité estimée.

| Historique d’estimation | P-value avant GARCH | P-value après GARCH |
|---|---:|---:|
| 2018–2022 (modèle de validation) | 1,896 × 10⁻⁸⁶ | 0,9823 |
| 2018–2024 (modèle final) | 3,083 × 10⁻¹⁰⁹ | 0,9738 |

**Interprétation :** après GARCH, aucun effet ARCH résiduel significatif n’est détecté au seuil de 5 %. Cela ne signifie pas que le modèle est parfait.

Les diagnostics ci-dessus portent sur les historiques d’estimation, et non sur les observations futures du test final.

### Comparaison des prévisions de variance hors échantillon

| Période | Variance constante (MSE) | GARCH (MSE) | Réduction de l’erreur |
|---|---:|---:|---:|
| Validation | 2,423887 × 10⁻⁸ | 2,409496 × 10⁻⁸ | 0,59 % |
| Test final | 9,982741 × 10⁻⁹ | 6,822984 × 10⁻⁹ | 31,65 % |

GARCH améliore la prévision de variance sur le test final, mais son avantage est beaucoup plus faible en validation. La variance réelle n’étant pas directement observable, nous utilisons les erreurs de prévision au carré comme approximation.

[Consulter les diagnostics](reports/D04/diagnostics.csv) · [Paramètres](reports/D04/parametres.csv)

## 6. VaR et Expected Shortfall

À partir du rendement prévu par ARIMA et de la volatilité prévue par GARCH, nous calculons deux indicateurs de risque sur une séance.

| Indicateur | Rôle |
|---|---|
| VaR | Estimer un seuil de perte potentielle |
| Expected Shortfall (ES) | Estimer la perte moyenne lorsque ce seuil est dépassé |

**Exemple fictif :** pour une exposition de 100 000 USD, une VaR à 95 % de 2 000 USD signifie que le modèle estime à 5 % la probabilité de perdre plus de 2 000 USD. Un ES de 3 000 USD signifie que la perte moyenne estimée au-delà du seuil est de 3 000 USD.

Nous utilisons 95 % et 99 % pour étudier les pertes importantes et les pertes plus rares et plus graves. Ces pourcentages sont des niveaux de confiance, pas des taux de précision du modèle.

## 7. Vérification sur les données réelles

### VaR — test final (459 séances)

| Indicateur | VaR 95 % | VaR 99 % |
|---|---:|---:|
| Dépassements attendus | 22,95 | 4,59 |
| Dépassements observés | 15 | 4 |
| Fréquence observée | 3,27 % | 0,87 % |
| P-value du test binomial | 0,1066 | 1,0000 |

Les tests ne rejettent pas les fréquences attendues au seuil de 5 %. Ils ne prouvent cependant ni une calibration parfaite ni l’indépendance des dépassements.

### Expected Shortfall — test final

| Niveau | ES moyenne les jours de dépassement | Perte moyenne observée ces jours |
|---|---:|---:|
| 95 % | 1,490 % | 1,607 % |
| 99 % | 1,867 % | 2,012 % |

Les pertes extrêmes observées sont légèrement supérieures aux estimations. Notre hypothèse de distribution normale peut expliquer cette sous-estimation, mais ce n’est pas une cause démontrée. Le contrôle de l’ES reste descriptif, notamment avec seulement quatre dépassements à 99 %.

![Graphique des prévisions de risque sur le test](reports/D04/risque_test.png)

[Tableau de vérification](reports/D04/verification.csv) · [Prévisions datées](reports/D04/previsions_risque.csv)

## 8. Protocole temporel et tests

| Période | Utilisation |
|---|---|
| 2018–2022 | Apprentissage initial |
| 2023–2024 | Validation |
| 2018–2024 | Estimation du modèle final |
| 2025–30 octobre 2026 | Test hors échantillon |

Chaque prévision utilise uniquement les informations disponibles avant la séance cible afin d’éviter la fuite de données.

Depuis la racine du dépôt :

```bash
python -m pip install -r requirements_d04.txt
python -m src.risk
python -m pytest tests/test_risk.py -v
```

| Test automatisé | Résultat local |
|---|---|
| `test_causal_variance` — causalité des prévisions | Réussi |
| `test_risk_units` — cohérence des unités | Réussi |

**2 tests réussis en 4,64 s.** Les 22 avertissements concernaient des fonctionnalités dépréciées de bibliothèques ; aucun test n’a échoué.

## 9. Conclusion et lien avec D06

Nous avons développé un module ARIMA-GARCH capable de fournir des prévisions de rendement, de volatilité et de pertes potentielles. Les résultats montrent une amélioration de la prévision de variance face à une référence constante sur le test final, avec une limite concernant les pertes extrêmes.

Dans D06, nous comparerons une stratégie directionnelle à une stratégie filtrée par le risque. Nous chercherons à déterminer si la prise en compte du risque améliore les décisions de trading et la protection du capital. D04 ne démontre pas encore cette valeur économique.
