# Collecte des déchets Rueil-Malmaison — intégration Home Assistant

Affiche les **prochaines collectes de déchets** selon votre adresse à
Rueil-Malmaison (92), pour les 5 flux (ordures ménagères, emballages, verre,
encombrants, déchets verts) collectés en porte-à-porte.

Les données proviennent d'une **source officielle de la ville**. Vous saisissez
votre adresse une seule fois à la configuration : l'intégration la géocode (Base
Adresse Nationale), la source détermine le secteur de collecte de ce point (un par
flux), et l'intégration calcule les prochaines dates.

> [!NOTE]
> Depuis la **v0.3.0**, l'intégration s'appuie sur une **nouvelle source de
> données** officielle, plus fiable et à jour que la précédente. L'ancienne source
> avait cessé de publier certains flux (dont les ordures ménagères).

## Flux pris en charge

| Flux | Particularité gérée |
|------|---------------------|
| Déchets verts | saison mi-mars → mi-décembre |
| Ordures ménagères | plusieurs jours par semaine |
| Emballages | hebdomadaire |
| Encombrants | semaine paire / impaire |
| Verre | semaine paire / impaire |

## Ce que ça crée

Un appareil **« Rueil-Malmaison »** regroupant :

- **5 capteurs** `sensor.rueil_malmaison_*` (un par flux), de type *date*, indiquant
  la prochaine collecte. Attributs : `jour`, `frequence`, `periode`, `moment`
  (Matin/Soir), `heure_collecte`, `heure_sortie` (heure de sortie du bac),
  `jours_avant`, `prochaines_collectes` (6 prochaines dates).
- **1 calendrier** `calendar.rueil_malmaison_collectes` regroupant toutes les
  collectes à venir, tous flux confondus.

## Installation via HACS

### 1. Ajouter le dépôt personnalisé dans HACS

1. HACS → menu ⋮ en haut à droite → **Dépôts personnalisés**
2. URL : `https://github.com/milimilo/ha-collecte-dechets-rueil`
3. Type : **Intégration** → **Ajouter**
4. Cherchez « Collecte des déchets Rueil-Malmaison » → **Télécharger**
5. **Redémarrez Home Assistant**

### 2. Configurer

**Paramètres → Appareils et services → Ajouter une intégration** →
« Collecte des déchets Rueil-Malmaison » → saisissez votre adresse.

## Installation manuelle (sans HACS)

Copiez le dossier `custom_components/collecte_dechets/` dans le dossier
`config/custom_components/` de votre Home Assistant, puis redémarrez.

## Notes

- Couvre uniquement Rueil-Malmaison.
- Source : une source de données officielle de la ville ; aucune clé API requise.
- Rafraîchissement toutes les 12 h, plus un recalcul automatique à minuit (bascule
  des libellés « Aujourd'hui / Demain »).
- Les attributs `heure_collecte` et `heure_sortie` indiquent l'heure de ramassage
  et l'heure conseillée de sortie du bac (ex. « veille au soir à partir de 19h »).
- Hors saison, le capteur des déchets verts pointe automatiquement vers la
  première collecte de l'année suivante.
