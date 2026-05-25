"""
WeatherAPI.com API Integration
API Doc: https://www.weatherapi.com/docs/
"""
import requests
from datetime import datetime, timedelta
from typing import Dict, List
from zoneinfo import ZoneInfo
from config.config import DATA_INTERVAL_HOURS, TIMEZONE
from src.time_utils import format_collection_timestamp, is_collection_hour


class WeatherComAPI:
    """Fetch weather data from WeatherAPI.com"""
    
    BASE_URL = "https://api.weatherapi.com/v1/forecast.json"
    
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
        Get hourly weather data for today
        Using WeatherAPI.com as alternative (easier API)
        """
        try:
            params = {
                'key': self.api_key,
                'q': f"{lat},{lon}",
                'days': 2,
                'aqi': 'yes',
                'alerts': 'no'
            }
            
            response = self.session.get(self.BASE_URL, params=params, timeout=10)
            
            response.raise_for_status()
            
            data = response.json()
            
            # Parse hourly data for today (day 0, index 0 in forecast)
            hourly_data = []
            local_tz = ZoneInfo(TIMEZONE)
            target_local_date = datetime.now(local_tz).date()
            
            if 'forecast' in data and len(data['forecast']['forecastday']) > 0:
                today_data = data['forecast']['forecastday'][0]
                
                for hour_data in today_data.get('hour', []):
                    # Filter by hour. The time from WeatherAPI is already local to the location.
                    hour_time = datetime.strptime(hour_data['time'], '%Y-%m-%d %H:%M')
                    hour = hour_time.hour
                    
                    if (
                        hour_time.date() == target_local_date
                        and is_collection_hour(hour, start_hour, end_hour, interval_hours)
                    ):
                        formatted_time = format_collection_timestamp(hour_time)
                        parsed = self._parse_hourly_response(hour_data, formatted_time)
                        if parsed:
                            hourly_data.append(parsed)
            else:
                print(f"   [ERROR] Could not find today's forecast data")
            
            return hourly_data
            
        except requests.exceptions.RequestException as e:
            print(f"   [ERROR] WeatherAPI.com Request Error: {e}")
            response = getattr(e, 'response', None)
            print(f"   [ERROR] Status: {response.status_code if response is not None else 'N/A'}")
            if response is not None:
                print(f"   [ERROR] Response: {response.text[:500]}")
            return []
        except Exception as e:
            print(f"   [ERROR] WeatherAPI.com Unexpected error: {e}")
            import traceback
            traceback.print_exc()
            return []
    
    def _parse_hourly_response(self, hour_data: Dict, formatted_time: str) -> Dict:
        """Parse WeatherAPI.com hourly response"""
        return {
            'api': 'WeatherAPI.com',
            'timestamp': formatted_time,
            'temperature': hour_data.get('temp_c'),
            'humidity': hour_data.get('humidity'),
            'rain_mm': hour_data.get('precip_mm', 0),
            'rain_probability': hour_data.get('chance_of_rain', 0),
            'cloud_density': hour_data.get('cloud'),
            'wind_speed': hour_data.get('wind_kph'),
            'pressure': hour_data.get('pressure_mb'),
            'visibility': hour_data.get('vis_km'),
            'dewpoint': hour_data.get('dewpoint_c'),
            'precipitation_rate': hour_data.get('precip_mm', 0),
        }
