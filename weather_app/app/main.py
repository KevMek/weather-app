import requests
from geopy.geocoders import Nominatim
import json
import os
import time

CACHE_FILE = "weather_cache.json"


def load_cache(cache_key, max_age_seconds=600):
    """
    Recupera datos desde caché si existen y no han expirado.

    Args:
        cache_key (str): Clave única para identificar los datos almacenados.
        max_age_seconds (int): Tiempo máximo de validez en segundos.

    Returns:
        dict | None: Datos almacenados si la caché es válida, o None si no existe
        o ya expiró.
    """
    if not os.path.exists(CACHE_FILE):
        return None

    try:
        with open(CACHE_FILE, "r", encoding="utf-8") as file:
            cache_data = json.load(file)

        if cache_key not in cache_data:
            return None

        entry = cache_data[cache_key]
        timestamp = entry.get("timestamp")
        data = entry.get("data")

        if timestamp is None or data is None:
            return None

        if time.time() - timestamp > max_age_seconds:
            return None

        return data

    except (json.JSONDecodeError, OSError, TypeError):
        return None


def save_cache(cache_key, data):
    """
    Guarda datos en caché con marca de tiempo.

    Args:
        cache_key (str): Clave única para identificar los datos.
        data (dict): Datos a almacenar.

    Returns:
        None
    """
    cache_data = {}

    if os.path.exists(CACHE_FILE):
        try:
            with open(CACHE_FILE, "r", encoding="utf-8") as file:
                cache_data = json.load(file)
        except (json.JSONDecodeError, OSError):
            cache_data = {}

    cache_data[cache_key] = {
        "timestamp": time.time(),
        "data": data
    }

    try:
        with open(CACHE_FILE, "w", encoding="utf-8") as file:
            json.dump(cache_data, file, ensure_ascii=False, indent=4)
    except OSError:
        pass

CITY_TIMEZONE = {
    "caracas": "America/Caracas",
    "bogotá": "America/Bogota",
    "bogota": "America/Bogota",
    "madrid": "Europe/Madrid",
    "barcelona": "Europe/Madrid",
    "tokio": "Asia/Tokyo",
    "tokyo": "Asia/Tokyo",
    "nueva york": "America/New_York",
    "new york": "America/New_York",
    "los ángeles": "America/Los_Angeles",
    "los angeles": "America/Los_Angeles",
    "méxico": "America/Mexico_City",
    "mexico": "America/Mexico_City",
    "buenos aires": "America/Argentina/Buenos_Aires",
    "sao paulo": "America/Sao_Paulo",
    "são paulo": "America/Sao_Paulo",
    "lima": "America/Lima",
    "santiago": "America/Santiago",
    "londres": "Europe/London",
    "london": "Europe/London",
    "parís": "Europe/Paris",
    "paris": "Europe/Paris",
    "berlín": "Europe/Berlin",
    "berlin": "Europe/Berlin",
    "roma": "Europe/Rome",
    "sydney": "Australia/Sydney",
    "sídney": "Australia/Sydney",
    "auckland": "Pacific/Auckland",
    "dubai": "Asia/Dubai",
    "bangkok": "Asia/Bangkok",
    "shanghái": "Asia/Shanghai",
    "shanghai": "Asia/Shanghai",
    "delhi": "Asia/Kolkata",
    "nueva delhi": "Asia/Kolkata",
}

WEATHER_CODES = {
    0: "Despejado",
    1: "Principalmente despejado",
    2: "Parcialmente nublado",
    3: "Nublado",
    45: "Niebla",
    48: "Niebla con escarcha",
    51: "Llovizna ligera",
    53: "Llovizna moderada",
    55: "Llovizna intensa",
    61: "Lluvia ligera",
    63: "Lluvia moderada",
    65: "Lluvia intensa",
    71: "Nevada ligera",
    73: "Nevada moderada",
    75: "Nevada intensa",
    80: "Chubascos ligeros",
    81: "Chubascos moderados",
    82: "Chubascos violentos",
    95: "Tormenta",
}


geolocator = Nominatim(user_agent="weather_app")


def get_coordinates(city_name):
    """Obtiene latitud y longitud de una ciudad."""
    if not city_name or not isinstance(city_name, str):
        raise ValueError("El nombre de la ciudad debe ser un texto no vacío.")

    location = geolocator.geocode(city_name)

    if not location:
        raise ValueError(f"No se encontró la ciudad: {city_name}")

    return location.latitude, location.longitude


def get_weather(latitude, longitude, timezone, cache_ttl=600):
   """
    Fetch current weather data from the Open-Meteo API for a given location.

    This function first checks whether cached weather data is available and still valid.
    If a valid cache entry exists, it returns the cached data instead of performing
    a new HTTP request. Otherwise, it fetches fresh weather data from the Open-Meteo API,
    stores it in cache, and returns the result.

    Args:
        latitude (float):
            Latitude of the location. Must be within the range [-90, 90].

        longitude (float):
            Longitude of the location. Must be within the range [-180, 180].

        timezone (str):
            Timezone in IANA format (e.g., "America/Bogota") or "auto" to let the API detect it.

        cache_ttl (int):
            Cache time-to-live in seconds. Defaults to 600 seconds.

    Returns:
        dict | None:
            A dictionary containing weather data returned by the API or cache.
            Returns None if the request fails.

    Raises:
        ValueError:
            If input parameters are invalid or if the API response does not contain expected data.

    Example:
        >>> latitude = 4.7110
        >>> longitude = -74.0721
        >>> timezone = "America/Bogota"
        >>> weather = get_weather(latitude, longitude, timezone, cache_ttl=600)
        >>> print(weather["current"]["temperature_2m"])
        18.5

    Notes:
        - API documentation: https://open-meteo.com/
        - Cached responses are keyed by latitude, longitude, and timezone.
        - This function does not format output for end users.
    """
   if not (-90 <= latitude <= 90):
        raise ValueError("latitude debe estar entre -90 y 90")

   if not (-180 <= longitude <= 180):
        raise ValueError("longitude debe estar entre -180 y 180")
   if not timezone or not isinstance(timezone, str):
        raise ValueError("timezone debe ser un string no vacío")
   cache_key = f"{latitude},{longitude},{timezone}"    
   cached_data = load_cache(cache_key, max_age_seconds=cache_ttl)
   if cached_data is not None:
        print("📦 Usando datos desde caché")
        return cached_data

   try:
        url = "https://api.open-meteo.com/v1/forecast"
        params = {
            "latitude": latitude,
            "longitude": longitude,
            "current": "temperature_2m,weather_code,relative_humidity_2m,wind_speed_10m",
            "timezone": timezone,
        }

        response = requests.get(url, params=params, timeout=10)

        if response.status_code != 200:
            print("Detalle del error de la API:")
            print(response.text)

        response.raise_for_status()
        data = response.json()

        if "current" not in data:
            raise ValueError("La respuesta de la API no contiene la clave 'current'")

        save_cache(cache_key, data)
        return data

   except requests.exceptions.RequestException as e:
        print(f"❌ Error en la petición a la API: {e}")
        return None


def display_weather(city_name, weather_data):
    """Muestra los datos del clima de forma amigable."""
    current = weather_data["current"]

    temperature = current.get("temperature_2m", "N/A")
    humidity = current.get("relative_humidity_2m", "N/A")
    wind_speed = current.get("wind_speed_10m", "N/A")
    weather_code = current.get("weather_code")
    weather_description = WEATHER_CODES.get(weather_code, f"Código desconocido ({weather_code})")

    print("\n" + "=" * 50)
    print(f"🌍 Clima en: {city_name}")
    print("=" * 50)
    print(f"🌡️  Temperatura: {temperature} °C")
    print(f"💧 Humedad relativa: {humidity}%")
    print(f"💨 Velocidad del viento: {wind_speed} km/h")
    print(f"🌤️  Estado del clima: {weather_description}")
    print("=" * 50 + "\n")

def get_timezone(city_name):
    """Obtiene la zona horaria de una ciudad o devuelve 'auto' si no existe en el mapa."""
    city_lower = city_name.lower().strip()
    return CITY_TIMEZONE.get(city_lower, "auto")
def main():
    print("\n🌤️  Aplicación del Clima - Open-Meteo\n")

    city = input("Ingresa el nombre de la ciudad: ").strip()

    if not city:
        print("❌ Debes ingresar un nombre de ciudad")
        return

    try:
        print(f"\n⏳ Buscando datos para {city}...")

        latitude, longitude = get_coordinates(city)
        print(f"✓ Coordenadas encontradas: {latitude}, {longitude}")

        timezone = get_timezone(city)
        print(f"✓ Zona horaria: {timezone}")

        print("⏳ Obteniendo datos del clima...")
        weather_data = get_weather(latitude, longitude, timezone)

        display_weather(city, weather_data)

    except ValueError as e:
        print(f"❌ {e}")

    except requests.exceptions.Timeout:
        print("❌ La solicitud tardó demasiado. Intenta de nuevo.")

    except requests.exceptions.ConnectionError:
        print("❌ No se pudo conectar al servicio meteorológico.")

    except requests.exceptions.HTTPError as e:
        print(f"❌ Error HTTP: {e}")

    except requests.exceptions.RequestException as e:
        print(f"❌ Error en la petición: {e}")

    except Exception as e:
        print(f"❌ Error inesperado: {e}")


if __name__ == "__main__":
    main()