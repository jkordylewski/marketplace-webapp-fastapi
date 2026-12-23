import httpx

NOMINATIM_URL = "https://nominatim.openstreetmap.org/search"

# Nominatim's usage policy requires a descriptive User-Agent identifying the
# application (not a browser-style UA) and caps anonymous usage at ~1 req/sec.
# Fine for dev/low-traffic use; a production app at real volume should move
# to a paid provider (Google/Mapbox) or run a self-hosted Nominatim instance.
USER_AGENT = "marketplace-learning-app/0.1"


class GeocodingError(Exception):
    pass


def geocode_location(location_label: str) -> tuple[float, float]:
    """Resolve a human-readable location string to (latitude, longitude)."""
    try:
        response = httpx.get(
            NOMINATIM_URL,
            params={"q": location_label, "format": "json", "limit": 1},
            headers={"User-Agent": USER_AGENT},
            timeout=5.0,
        )
        response.raise_for_status()
    except httpx.HTTPError as exc:
        raise GeocodingError(f"Geocoding request failed: {exc}") from exc

    results = response.json()
    if not results:
        raise GeocodingError(f"Could not resolve location: '{location_label}'")

    result = results[0]
    return float(result["lat"]), float(result["lon"])
