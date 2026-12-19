"""Constantes de l'intégration Collecte des déchets Rueil-Malmaison."""

DOMAIN = "collecte_dechets"

# Serveur SIG de la Ville de Rueil-Malmaison (« Ma carto à Rueil »),
# la source utilisée par l'application officielle « Vivre Rueil ».
# Chaque flux est une couche ArcGIS ; la requête spatiale par point renvoie
# directement le secteur de collecte de l'adresse (point-dans-polygone côté serveur).
ARCGIS_LAYER_URL = (
    "https://geo.mairie-rueilmalmaison.fr/server/rest/services/"
    "Public/Macartoarueil_s/MapServer/{layer}/query"
)

# Base Adresse Nationale (géocodage gratuit, sans clé)
GEOCODE_URL = "https://api-adresse.data.gouv.fr/search/"

CONF_ADDRESS = "address"
CONF_LAT = "latitude"
CONF_LON = "longitude"

MANUFACTURER = "Ville de Rueil-Malmaison"
DEVICE_NAME = "Rueil-Malmaison"

# Les 5 flux collectés en porte-à-porte, chacun sur sa couche ArcGIS.
FLOWS: dict[str, dict] = {
    "dechets_verts": {"layer": 3, "label": "Déchets verts", "icon": "mdi:leaf"},
    "ordures_menageres": {
        "layer": 1,
        "label": "Ordures ménagères",
        "icon": "mdi:trash-can",
    },
    "emballages": {"layer": 4, "label": "Emballages", "icon": "mdi:recycle"},
    "encombrants": {"layer": 5, "label": "Encombrants", "icon": "mdi:sofa"},
    "verre": {"layer": 2, "label": "Verre", "icon": "mdi:bottle-wine"},
}
