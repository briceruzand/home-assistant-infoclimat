# Infoclimat

Une intégration Home Assistant moderne et performante pour récupérer en temps réel les observations météorologiques des stations du réseau **Infoclimat (StatIC et SYNOP)**.

## Caractéristiques
- **Configuration Simplifiée (Config Flow)** : Configuration graphique via l'interface utilisateur de Home Assistant.
- **Mises à jour intelligentes (DataUpdateCoordinator)** : Toutes les entités d'une même station sont mises à jour en un seul appel API toutes les 10 minutes (respect du *fair-use* d'Infoclimat).
- **Conversions automatiques** : Températures en °C, pressions en hPa, vent en km/h.

## Configuration
1. Installez l'intégration depuis HACS.
2. Redémarrez Home Assistant.
3. Allez dans **Paramètres > Appareils et services > Ajouter l'intégration** et recherchez **Infoclimat**.
4. Renseignez votre **Token API** et l'**ID de la station** (ex: `000YF` pour Malintrat).
