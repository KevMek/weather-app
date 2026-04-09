# weather-app
This project is part of a course to learn how to use AI.
# Features
. Get current weather by city name
. Automatic geolocation using geopy
. Caching system with expiration (TTL) to reduce API calls
. Displays:
. Temperature
. Humidity
. Wind speed
. Weather condition (human-readable)
. Error handling for invalid inputs and API issues

# Technologies Used
. Python 3
. requests (API calls)
. geopy (geolocation)
. JSON (local cache storage)

# Project Structure
weather_app/
│
├── main.py                # Main application script
├── weather_cache.json    # Cache file (auto-generated)

# How It Works

1. The user enters a city name
2. The app retrieves latitude and longitude using geopy
3. It determines the timezone
4. It checks if cached weather data exists
    . If valid → uses cache
    . If expired → calls Open-Meteo API
5. Displays formatted weather data

# Installation & Usage
1. Clone the repository
  ```bash
  git clone https://github.com/KevMek/weather-app.git
  cd weather-app
```
2. Install dependencies
  pip install requests geopy
3. Run the application
  python main.py
4. Example
  🌤️  Aplicación del Clima - Open-Meteo

Ingresa el nombre de la ciudad: Bogotá

✓ Coordenadas encontradas: 4.7110, -74.0721
✓ Zona horaria: America/Bogota

🌍 Clima en: Bogotá
🌡️  Temperatura: 18°C
💧 Humedad relativa: 70%
💨 Velocidad del viento: 10 km/h
🌤️  Estado del clima: Parcialmente nublado

# Caching System
The app uses a local JSON file (weather_cache.json) to store API responses.

Default TTL: 600 seconds (10 minutes)
Reduces unnecessary API calls
Improves performance

# Error Handling

The application handles:

Invalid city names
Network errors
API response issues
Missing or corrupted cache

# AI-Assisted Development

This project was developed using AI as a support tool to:

Improve code structure
Perform code reviews
Generate documentation
Debug and fix issues
Apply best practices
