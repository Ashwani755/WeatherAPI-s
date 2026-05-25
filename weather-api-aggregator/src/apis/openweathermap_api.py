"""
OpenWeatherMap API Integration
API Docs:
- One Call 3.0: https://openweathermap.org/api/one-call-3
- 5 day / 3 hour forecast: https://openweathermap.org/forecast5
"""
import requests
from datetime import datetime
from typing import Dict, List
from zoneinfo import ZoneInfo

from config.config import DATA_INTERVAL_HOURS, TIMEZONE
from src.time_utils import (
    format_collection_timestamp,
    is_collection_hour,
    nearest_collection_timestamp,
)


class OpenWeatherMapAPI:
    """Fetch weather data from OpenWeatherMap"""
    
    ONE_CALL_URL = "https://api.openweathermap.org/data/3.0/onecall"
    FORECAST_URL = "https://api.openweathermap.org/data/2.5/forecast"
    
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.session = requests.Session()
    
    def get_today_hourly_data(
        self,
        lat: float,
        lon: float,
        start_hour: int = 9,
        end_hour: int = 21,
        interval_hours: int = DATA_INTERVAL_HOURS,
    ) -> List[Dict]:
        """
        Get weather data for today from OpenWeatherMap.

        One Call 3.0 provides hourly data but requires a separate subscription.
        If the key is not subscribed, fall back to the free 5-day forecast API,
        which provides 3-hour data points.
        """
        try:
            return self._get_one_call_hourly_data(lat, lon, start_hour, end_hour, interval_hours)
        except requests.exceptions.HTTPError as e:
            response = e.response
            if response is not None and response.status_code == 401:
                print("   [WARN] One Call 3.0 is not enabled for this OpenWeatherMap key.")
                print("   [WARN] Falling back to free 5-day / 3-hour forecast data.")
                return self._get_forecast_data(lat, lon, start_hour, end_hour, interval_hours)

            self._print_request_error("OpenWeatherMap Request Error", e)
            return []
        except requests.exceptions.RequestException as e:
            self._print_request_error("OpenWeatherMap Request Error", e)
            return []
        except Exception as e:
            print(f"   [ERROR] OpenWeatherMap Unexpected error: {e}")
            import traceback
            traceback.print_exc()
            return []

    def _get_one_call_hourly_data(
        self,
        lat: float,
        lon: float,
        start_hour: int,
        end_hour: int,
        interval_hours: int,
    ) -> List[Dict]:
        """Get hourly forecast data from One Call 3.0."""
        params = {
            'lat': lat,
            'lon': lon,
            'appid': self.api_key,
            'units': 'metric',
            'exclude': 'current,minutely,daily,alerts'
        }

        response = self.session.get(self.ONE_CALL_URL, params=params, timeout=10)
        response.raise_for_status()

        data = response.json()
        hourly_data = []
        if 'hourly' in data:
            local_tz = ZoneInfo(TIMEZONE)
            target_local_date = datetime.now(local_tz).date()

            for hour_data in data['hourly']:
                utc_time = datetime.fromtimestamp(hour_data['dt'], tz=ZoneInfo('UTC'))
                local_time = utc_time.astimezone(local_tz)

                if (
                    local_time.date() == target_local_date
                    and is_collection_hour(local_time.hour, start_hour, end_hour, interval_hours)
                ):
                    formatted_time = format_collection_timestamp(local_time)
                    parsed = self._parse_one_call_response(hour_data, formatted_time)
                    if parsed:
                        hourly_data.append(parsed)
        else:
            print(f"   [ERROR] No 'hourly' in OpenWeatherMap response")

        return hourly_data

    def _get_forecast_data(
        self,
        lat: float,
        lon: float,
        start_hour: int,
        end_hour: int,
        interval_hours: int,
    ) -> List[Dict]:
        """Get free 5-day forecast data. OpenWeatherMap returns 3-hour intervals."""
        try:
            params = {
                'lat': lat,
                'lon': lon,
                'appid': self.api_key,
                'units': 'metric',
            }

            response = self.session.get(self.FORECAST_URL, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()

            hourly_data = []
            if 'list' in data:
                local_tz = ZoneInfo(TIMEZONE)
                target_local_date = datetime.now(local_tz).date()

                for forecast in data['list']:
                    utc_time = datetime.fromtimestamp(forecast['dt'], tz=ZoneInfo('UTC'))
                    local_time = utc_time.astimezone(local_tz)

                    if local_time.date() == target_local_date:
                        formatted_time = nearest_collection_timestamp(
                            local_time,
                            target_local_date,
                            start_hour,
                            end_hour,
                            interval_hours,
                        )
                    else:
                        formatted_time = None

                    if formatted_time:
                        parsed = self._parse_forecast_response(forecast, formatted_time)
                        if parsed:
                            hourly_data.append(parsed)
            else:
                print(f"   [ERROR] No 'list' in OpenWeatherMap forecast response")

            return hourly_data

        except requests.exceptions.RequestException as e:
            self._print_request_error("OpenWeatherMap Forecast Request Error", e)
            return []
        except Exception as e:
            print(f"   [ERROR] OpenWeatherMap Forecast Unexpected error: {e}")
            import traceback
            traceback.print_exc()
            return []
    
    def _parse_one_call_response(self, hour_data: Dict, formatted_time: str) -> Dict:
        """Parse OpenWeatherMap One Call hourly response."""
        
        # OpenWeatherMap provides pop as 0 to 1, convert to %
        pop = hour_data.get('pop', 0) * 100
        
        # Rain is provided as a dictionary like {'1h': 0.5}
        rain_mm = 0
        if 'rain' in hour_data and isinstance(hour_data['rain'], dict):
            rain_mm = hour_data['rain'].get('1h', 0)
            
        visibility = hour_data.get('visibility')
        
        return {
            'api': 'OpenWeatherMap',
            'timestamp': formatted_time,
            'temperature': hour_data.get('temp'),
            'humidity': hour_data.get('humidity'),
            'rain_mm': rain_mm,
            'rain_probability': pop,
            'cloud_density': hour_data.get('clouds'),
            'wind_speed': hour_data.get('wind_speed'),
            'pressure': hour_data.get('pressure'),
            'visibility': visibility / 1000 if visibility is not None else None,
            'dewpoint': hour_data.get('dew_point'),
            'precipitation_rate': rain_mm,
        }

    def _parse_forecast_response(self, forecast: Dict, formatted_time: str) -> Dict:
        """Parse OpenWeatherMap free forecast response."""
        main = forecast.get('main', {})
        rain = forecast.get('rain', {})
        clouds = forecast.get('clouds', {})
        wind = forecast.get('wind', {})
        rain_mm = rain.get('3h', 0) if isinstance(rain, dict) else 0
        visibility = forecast.get('visibility')

        return {
            'api': 'OpenWeatherMap',
            'timestamp': formatted_time,
            'temperature': main.get('temp'),
            'humidity': main.get('humidity'),
            'rain_mm': rain_mm,
            'rain_probability': forecast.get('pop', 0) * 100,
            'cloud_density': clouds.get('all'),
            'wind_speed': wind.get('speed'),
            'pressure': main.get('pressure'),
            'visibility': visibility / 1000 if visibility is not None else None,
            'dewpoint': None,
            'precipitation_rate': round(rain_mm / 3, 2),
        }

    def _print_request_error(self, label: str, error: requests.exceptions.RequestException):
        """Print request errors with response details when available."""
        print(f"   [ERROR] {label}: {error}")
        if hasattr(error, 'response') and error.response is not None:
            print(f"   [ERROR] Status: {error.response.status_code}")
            print(f"   [ERROR] Response: {error.response.text}")
