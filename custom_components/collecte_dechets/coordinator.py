"""Coordinateur : interroge le SIG de la mairie (une couche par flux)."""

from __future__ import annotations

import asyncio
import logging
from datetime import timedelta

import aiohttp

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed
from homeassistant.util import dt as dt_util

from .const import ARCGIS_LAYER_URL, CONF_ADDRESS, CONF_LAT, CONF_LON, DOMAIN, FLOWS
from .helpers import is_collection, moment_from_hcollecte, next_dates

_LOGGER = logging.getLogger(__name__)
SCAN_INTERVAL = timedelta(hours=12)


class DechetsVertsCoordinator(DataUpdateCoordinator):
    """Interroge le SIG de Rueil-Malmaison et calcule les prochaines collectes."""

    def __init__(self, hass: HomeAssistant, entry: ConfigEntry) -> None:
        super().__init__(
            hass,
            _LOGGER,
            name=DOMAIN,
            update_interval=SCAN_INTERVAL,
        )
        self.entry = entry
        self.lat: float = entry.data[CONF_LAT]
        self.lon: float = entry.data[CONF_LON]
        self.address: str = entry.data[CONF_ADDRESS]

    async def _fetch_flow(
        self, session: aiohttp.ClientSession, key: str, layer: int
    ) -> dict:
        """Interroge la couche d'un flux pour l'adresse (requête spatiale)."""
        params = {
            "geometry": f"{self.lon},{self.lat}",
            "geometryType": "esriGeometryPoint",
            "inSR": "4326",
            "spatialRel": "esriSpatialRelIntersects",
            "outFields": "jours,frequenc,perioann,periojou,hcollecte,hsortie",
            "returnGeometry": "false",
            "f": "json",
        }
        async with session.get(
            ARCGIS_LAYER_URL.format(layer=layer),
            params=params,
            timeout=aiohttp.ClientTimeout(total=30),
        ) as resp:
            resp.raise_for_status()
            data = await resp.json(content_type=None)

        features = data.get("features") or []
        if not features:
            # Adresse hors de tout secteur pour ce flux.
            return {"available": True, "collecte": False, "prochaines": []}

        attrs = features[0].get("attributes", {})
        jours = attrs.get("jours")
        frequence = attrs.get("frequenc")
        periode = attrs.get("perioann")
        heure_collecte = attrs.get("hcollecte")
        collecte = is_collection(jours)
        today = dt_util.now().date()
        upcoming = (
            next_dates(jours, frequence, periode, 6, today) if collecte else []
        )
        return {
            "available": True,
            "collecte": collecte,
            "jours": jours,
            "frequence": frequence,
            "periode": periode,
            "moment": attrs.get("periojou") or moment_from_hcollecte(heure_collecte),
            "heure_collecte": heure_collecte,
            "heure_sortie": attrs.get("hsortie"),
            "prochaines": upcoming,
        }

    async def _async_update_data(self) -> dict:
        session = async_get_clientsession(self.hass)
        results = await asyncio.gather(
            *(
                self._fetch_flow(session, key, cfg["layer"])
                for key, cfg in FLOWS.items()
            ),
            return_exceptions=True,
        )

        flows: dict[str, dict] = {}
        previous = (self.data or {}).get("flows", {})
        failures = 0
        for key, result in zip(FLOWS, results):
            if isinstance(result, Exception):
                failures += 1
                # On journalise seulement le type d'erreur : le message aiohttp
                # peut contenir l'URL avec les coordonnées du domicile.
                _LOGGER.warning(
                    "Flux %s indisponible : %s", key, type(result).__name__
                )
                # Conserve la dernière valeur connue si elle existe
                flows[key] = previous.get(key, {"available": False, "prochaines": []})
            else:
                flows[key] = result

        if failures == len(FLOWS):
            raise UpdateFailed("SIG de Rueil-Malmaison injoignable")

        return {"adresse": self.address, "flows": flows}
