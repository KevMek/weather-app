"""
Unit tests for the weather application main module.
Tests cover get_coordinates, get_weather, display_weather, and main functions.
"""

import pytest
from unittest.mock import Mock, patch, MagicMock
import requests
from app.main import get_coordinates, get_weather, display_weather, main


class TestGetCoordinates:
    """Test suite for get_coordinates function"""
    
    @patch('app.main.Nominatim')
    def test_should_return_valid_coordinates_for_known_city(self, mock_nominatim):
        """Should return valid latitude and longitude for a known city"""
        # Arrange
        mock_geolocator = Mock()
        mock_location = Mock()
        mock_location.latitude = 4.7110
        mock_location.longitude = -74.0721
        mock_geolocator.geocode.return_value = mock_location
        mock_nominatim.return_value = mock_geolocator
        
        # Act
        result = get_coordinates("Bogotá")
        
        # Assert
        assert result is not None
        assert result == (4.7110, -74.0721)
        mock_geolocator.geocode.assert_called_once_with("Bogotá")
    
    @patch('app.main.Nominatim')
    @patch('builtins.print')
    def test_should_return_none_when_city_not_found(self, mock_print, mock_nominatim):
        """Should return None when city is not found"""
        # Arrange
        mock_geolocator = Mock()
        mock_geolocator.geocode.return_value = None
        mock_nominatim.return_value = mock_geolocator
        
        # Act
        result = get_coordinates("NonExistentCity123")
        
        # Assert
        assert result is None
        mock_print.assert_called_once_with("❌ No se encontró la ciudad: NonExistentCity123")
    
    @patch('app.main.Nominatim')
    @patch('builtins.print')
    def test_should_handle_exceptions_when_geocoding_fails(self, mock_print, mock_nominatim):
        """Should return None and handle exceptions when geocoding service fails"""
        # Arrange
        mock_geolocator = Mock()
        mock_geolocator.geocode.side_effect = Exception("Network error")
        mock_nominatim.return_value = mock_geolocator
        
        # Act
        result = get_coordinates("TestCity")
        
        # Assert
        assert result is None
        assert mock_print.called
        call_args = str(mock_print.call_args)
        assert "Error al obtener coordenadas" in call_args


class TestGetWeather:
    """Test suite for get_weather function"""
    
    @patch('app.main.requests.get')
    def test_should_return_weather_data_for_valid_coordinates(self, mock_get):
        """Should return weather data for valid coordinates"""
        # Arrange
        mock_response = Mock()
        mock_response.json.return_value = {
            "current": {
                "temperature_2m": 20.5,
                "weather_code": 0,
                "humidity": 65,
                "wind_speed_10m": 10.2
            }
        }
        mock_response.raise_for_status = Mock()
        mock_get.return_value = mock_response
        
        # Act
        result = get_weather(4.7110, -74.0721)
        
        # Assert
        assert result is not None
        assert "current" in result
        assert result["current"]["temperature_2m"] == 20.5
        assert result["current"]["humidity"] == 65
        mock_get.assert_called_once()
    
    @patch('app.main.requests.get')
    @patch('builtins.print')
    def test_should_return_none_when_api_request_fails(self, mock_print, mock_get):
        """Should return None when API request fails"""
        # Arrange
        mock_get.side_effect = requests.exceptions.RequestException("API Error")
        
        # Act
        result = get_weather(4.7110, -74.0721)
        
        # Assert
        assert result is None
        assert mock_print.called
        call_args = str(mock_print.call_args)
        assert "Error en la petición a la API" in call_args
    
    @patch('app.main.requests.get')
    @patch('builtins.print')
    def test_should_handle_network_timeout_errors(self, mock_print, mock_get):
        """Should handle network timeout errors gracefully"""
        # Arrange
        mock_get.side_effect = requests.exceptions.Timeout("Request timeout")
        
        # Act
        result = get_weather(4.7110, -74.0721)
        
        # Assert
        assert result is None
        assert mock_print.called
    
    @patch('app.main.requests.get')
    def test_should_include_all_required_weather_parameters(self, mock_get):
        """Should include all required weather parameters in the response"""
        # Arrange
        mock_response = Mock()
        expected_data = {
            "current": {
                "temperature_2m": 18.0,
                "weather_code": 1,
                "humidity": 70,
                "wind_speed_10m": 15.5
            }
        }
        mock_response.json.return_value = expected_data
        mock_response.raise_for_status = Mock()
        mock_get.return_value = mock_response
        
        # Act
        result = get_weather(40.7128, -74.0060)
        
        # Assert
        assert "current" in result
        current = result["current"]
        assert "temperature_2m" in current
        assert "weather_code" in current
        assert "humidity" in current
        assert "wind_speed_10m" in current


class TestDisplayWeather:
    """Test suite for display_weather function"""
    
    @patch('builtins.print')
    def test_should_display_formatted_weather_information(self, mock_print):
        """Should display formatted weather information for valid data"""
        # Arrange
        weather_data = {
            "current": {
                "temperature_2m": 22.5,
                "humidity": 60,
                "wind_speed_10m": 12.3
            }
        }
        
        # Act
        display_weather("Madrid", weather_data)
        
        # Assert
        assert mock_print.call_count >= 5
        printed_output = ' '.join([str(call[0][0]) for call in mock_print.call_args_list])
        assert "Madrid" in printed_output
        assert "22.5" in printed_output
        assert "60" in printed_output
        assert "12.3" in printed_output
    
    @patch('builtins.print')
    def test_should_handle_missing_weather_data_gracefully(self, mock_print):
        """Should handle missing weather data gracefully"""
        # Arrange
        weather_data = {
            "current": {
                "temperature_2m": 20.0
                # Missing humidity and wind_speed_10m
            }
        }
        
        # Act
        display_weather("Paris", weather_data)
        
        # Assert
        printed_output = ' '.join([str(call[0][0]) for call in mock_print.call_args_list])
        assert "Paris" in printed_output
        assert "20.0" in printed_output
        assert "N/A" in printed_output  # For missing values
    
    @patch('builtins.print')
    def test_should_display_error_when_weather_data_is_none(self, mock_print):
        """Should display error message when weather_data is None"""
        # Act
        display_weather("London", None)
        
        # Assert
        mock_print.assert_called_once_with("❌ No se pudo obtener los datos del clima")
    
    @patch('builtins.print')
    def test_should_display_error_when_current_key_missing(self, mock_print):
        """Should display error message when 'current' key is missing"""
        # Arrange
        weather_data = {"some_other_key": "value"}
        
        # Act
        display_weather("Berlin", weather_data)
        
        # Assert
        mock_print.assert_called_once_with("❌ No se pudo obtener los datos del clima")


class TestMain:
    """Test suite for main function"""
    
    @patch('builtins.input', return_value='')
    @patch('builtins.print')
    def test_should_handle_empty_city_input(self, mock_print, mock_input):
        """Should display error message when city input is empty"""
        # Act
        main()
        
        # Assert
        assert any("Debes ingresar un nombre de ciudad" in str(call) for call in mock_print.call_args_list)
    
    @patch('builtins.input', return_value='Tokyo')
    @patch('app.main.get_coordinates', return_value=None)
    @patch('builtins.print')
    def test_should_exit_when_coordinates_not_found(self, mock_print, mock_get_coords, mock_input):
        """Should exit gracefully when coordinates cannot be found"""
        # Act
        main()
        
        # Assert
        mock_get_coords.assert_called_once_with('Tokyo')
        # Function should return early without calling get_weather
    
    @patch('builtins.input', return_value='Barcelona')
    @patch('app.main.get_coordinates', return_value=(41.3851, 2.1734))
    @patch('app.main.get_weather', return_value=None)
    @patch('builtins.print')
    def test_should_handle_weather_api_failure(self, mock_print, mock_get_weather, mock_get_coords, mock_input):
        """Should display error when weather API fails"""
        # Act
        main()
        
        # Assert
        mock_get_coords.assert_called_once_with('Barcelona')
        mock_get_weather.assert_called_once_with(41.3851, 2.1734)
        assert any("No se pudo obtener los datos del clima" in str(call) for call in mock_print.call_args_list)
    
    @patch('builtins.input', return_value='Rome')
    @patch('app.main.get_coordinates', return_value=(41.9028, 12.4964))
    @patch('app.main.get_weather')
    @patch('app.main.display_weather')
    @patch('builtins.print')
    def test_should_complete_full_workflow_successfully(self, mock_print, mock_display, mock_get_weather, mock_get_coords, mock_input):
        """Should complete full workflow when all functions succeed"""
        # Arrange
        weather_data = {
            "current": {
                "temperature_2m": 25.0,
                "humidity": 55,
                "wind_speed_10m": 8.5
            }
        }
        mock_get_weather.return_value = weather_data
        
        # Act
        main()
        
        # Assert
        mock_get_coords.assert_called_once_with('Rome')
        mock_get_weather.assert_called_once_with(41.9028, 12.4964)
        mock_display.assert_called_once_with('Rome', weather_data)
