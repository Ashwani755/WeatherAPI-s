"""
Weatherbit API Integration
API Doc: https://www.weatherbit.io/api
Free tier: 50 API calls per day available
"""
import requests
from datetime import datetime, timedelta
from typing import Dict, List
from zoneinfo import ZoneInfo
from config.config import DATA_INTERVAL_HOURS, TIMEZONE
from src.time_utils import format_collection_timestamp, is_collection_hour


class WeatherbitAPI:
    """Fetch weather data from Weatherbit"""
    
    BASE_URL = "https://api.weatherbit.io/v2.0/forecast/hourly"
    
    def __init__(self, api_key: str):
        """Initialize with API key"""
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
        Get hourly weather data for today from Weatherbit
        Free tier: 50 calls/day, up to 240 hours forecast
        """
        try:
            params = {
                'lat': lat,
                'lon': lon,
                'key': self.api_key,
                'units': 'M',  # Metric units
            }
            
            response = self.session.get(self.BASE_URL, params=params, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            
            # Parse hourly data for today
            hourly_data = []
            local_tz = ZoneInfo(TIMEZONE)
            target_local_date = datetime.now(local_tz).date()
            
            if 'data' in data:
                forecasts = data['data']
                
                for idx, hour_data in enumerate(forecasts):
                    timestamp_str = hour_data.get('timestamp_local')
                    if not timestamp_str:
                        continue
                    
                    try:
                        timestamp = datetime.fromisoformat(timestamp_str)
                        hour = timestamp.hour
                        
                        # Filter by today's date and hour range
                        if (
                            timestamp.date() == target_local_date
                            and is_collection_hour(hour, start_hour, end_hour, interval_hours)
                        ):
                            formatted_time = format_collection_timestamp(timestamp)
                            parsed = {
                                'api': 'Weatherbit',
                                'timestamp': formatted_time,
                                'temperature': hour_data.get('temp'),
                                'humidity': hour_data.get('rh'),
                                'rain_probability': hour_data.get('pop'),
                                'rain_mm': hour_data.get('precip'),
                                'cloud_density': hour_data.get('clouds'),
                                'wind_speed': hour_data.get('wind_spd'),
                                'pressure': hour_data.get('pres'),
                                'visibility': hour_data.get('vis'),
                                'dewpoint': hour_data.get('dewpt'),
                            }
                            hourly_data.append(parsed)
                    except (ValueError, KeyError):
                        continue
            
            return hourly_data
            
        except requests.exceptions.RequestException as e:
            print(f"   [ERROR] Weatherbit API Error: {e}")
            return []
        except Exception as e:
            print(f"   [ERROR] Weatherbit Unexpected error: {e}")
            return []
