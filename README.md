# Infoclimat Integration for Home Assistant

[![hacs_badge](https://img.shields.io/badge/HACS-Custom-orange.svg?style=for-the-badge)](https://github.com/hacs/integration)

Une intégration Home Assistant moderne et performante pour récupérer en temps réel les observations météorologiques des stations du réseau **Infoclimat (StatIC et SYNOP)**.

## Caractéristiques
- **Configuration Simplifiée (Config Flow)** : Installation et authentification directes via l'interface utilisateur de Home Assistant.
- **Mises à jour intelligentes (DataUpdateCoordinator)** : Toutes les entités d'une même station sont mises à jour en un seul appel API toutes les 10 minutes (respect de la charte *fair-use* d'Infoclimat).
- **Conversions et calibrages automatiques** :
  - Températures converties automatiquement de Kelvin à Celsius.
  - Pressions converties automatiquement de Pascals à Hectopascals.
  - Vitesses de vent converties de m/s à km/h.
- **Appareil Unifié** : Regroupement de toutes les entités sous un seul appareil représentant la station de mesure dans l'interface de Home Assistant.

## Données Supportées (selon les capteurs de la station)
- Température
- Humidité
- Pression atmosphérique
- Vent Moyen (vitesse & direction)
- Rafales de Vent
- Pluie (cumul du jour & intensité)
- Rayonnement Solaire (Irradiance en W/m²)

---

## Installation via HACS

1. Assurez-vous que [HACS](https://hacs.xyz/) est installé et configuré.
2. Allez dans **HACS** > **Intégrations** > **Dépôts personnalisés** (trois petits points en haut à droite).
3. Ajoutez l'URL de ce dépôt : `https://github.com/nickdesi/home-assistant-infoclimat` et sélectionnez le type **Intégration**.
4. Cliquez sur **Ajouter**, puis recherchez **Infoclimat** et téléchargez-le.
5. Redémarrez Home Assistant.

---

## Configuration dans Home Assistant

1. Allez dans **Paramètres** > **Appareils et services** > **Ajouter l'intégration**.
2. Recherchez et sélectionnez **Infoclimat**.
3. Renseignez :
   - **Jeton d'API (Token)** : Votre clé d'API personnelle obtenue sur [Infoclimat Open Data](https://www.infoclimat.fr/opendata/).
   - **Identifiant de la station (ID)** : L'identifiant de votre station StatIC (ex: `000YF` pour Malintrat ou `07460` pour Clermont-Ferrand Aulnat).
4. Soumettez le formulaire. Vos capteurs apparaîtront instantanément !

---

## Attribution & Licence
Les données proviennent de l'association bénévole **Infoclimat**. Il est recommandé de les citer sur vos tableaux de bord et de soutenir leur travail.

Ce projet est sous licence MIT.
