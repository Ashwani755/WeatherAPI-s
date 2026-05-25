"""
Open-Meteo API Integration
API Doc: https://open-meteo.com/en/docs
100% FREE - No API key needed!
"""
import requests
from datetime import datetime, timedelta
from typing import Dict, List
from zoneinfo import ZoneInfo
from config.config import DATA_INTERVAL_HOURS, TIMEZONE
from src.time_utils import format_collection_timestamp, is_collection_hour


class OpenMeteoAPI:
    """Fetch weather data from Open-Meteo (free API, no key required)"""
    
    BASE_URL = "https://api.open-meteo.com/v1/forecast"
    
    def __init__(self, api_key: str = None):
        """Initialize - API key not needed for Open-Meteo"""
        self.session = requests.Session()
        self.api_key = None  # Not used
    
    def get_today_hourly_data(
        self,
        lat: float,
        lon: float,
        start_hour: int = 9,
        end_hour: int = 21,
        interval_hours: int = DATA_INTERVAL_HOURS,
    ) -> List[Dict]:
        """
        Get hourly weather data for today from Open-Meteo
        Free tier: No limits, 10,000 calls/day
        """
        try:
            params = {
                'latitude': lat,
                'longitude': lon,
                'hourly': 'temperature_2m,relative_humidity_2m,precipitation_probability,precipitation,cloudcover,windspeed_10m,pressure_msl',
                'timezone': TIMEZONE,
                'forecast_days': 2,
            }
            
            response = self.session.get(self.BASE_URL, params=params, timeout=10)
            
            if response.status_code != 200:
                response.raise_for_status()
            
            data = response.json()
            
            # Parse hourly data for today
            hourly_data = []
            if 'hourly' in data:
                hourly_times = data['hourly']['time']
                hourly_temps = data['hourly']['temperature_2m']
                hourly_humidity = data['hourly']['relative_humidity_2m']
                hourly_precip_prob = data['hourly']['precipitation_probability']
                hourly_precip = data['hourly']['precipitation']
                hourly_cloudcover = data['hourly']['cloudcover']
                hourly_windspeed = data['hourly']['windspeed_10m']
                hourly_pressure = data['hourly']['pressure_msl']
                
                local_tz = ZoneInfo(TIMEZONE)
                target_local_date = datetime.now(local_tz).date()
                
                for idx, time_str in enumerate(hourly_times):
                    timestamp = datetime.fromisoformat(time_str)
                    hour = timestamp.hour
                    
                    # Filter by today's date and hour range
                    if (
                        timestamp.date() == target_local_date
                        and is_collection_hour(hour, start_hour, end_hour, interval_hours)
                    ):
                        formatted_time = format_collection_timestamp(timestamp)
                        parsed = {
                            'api': 'Open-Meteo',
                            'timestamp': formatted_time,
                            'temperature': hourly_temps[idx],
                            'humidity': hourly_humidity[idx],
                            'rain_probability': hourly_precip_prob[idx],
                            'rain_mm': hourly_precip[idx],
                            'cloud_density': hourly_cloudcover[idx],
                            'wind_speed': hourly_windspeed[idx],
                            'pressure': hourly_pressure[idx],
                        }
                        hourly_data.append(parsed)
                
            return hourly_data
            
        except requests.exceptions.RequestException as e:
            print(f"   [ERROR] Open-Meteo Request Error: {e}")
            response = getattr(e, 'response', None)
            print(f"   [ERROR] Status: {response.status_code if response is not None else 'N/A'}")
            if response is not None:
                print(f"   [ERROR] Response: {response.text[:500]}")
            return []
        except Exception as e:
            print(f"   [ERROR] Open-Meteo Unexpected error: {e}")
            import traceback
            traceback.print_exc()
            return []
