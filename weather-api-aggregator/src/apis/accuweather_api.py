"""
AccuWeather API Integration
API Doc: https://developer.accuweather.com/apis
"""
import requests
from datetime import datetime, timedelta
from typing import Dict, List
from zoneinfo import ZoneInfo

from config.config import DATA_INTERVAL_HOURS, TIMEZONE
from src.time_utils import format_collection_timestamp, is_collection_hour


class AccuWeatherAPI:
    """Fetch weather data from AccuWeather"""
    
    BASE_URL = "https://dataservice.accuweather.com/forecasts/v1/hourly/12hour"
    
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.session = requests.Session()
    
    def get_location_key(self, lat: float, lon: float) -> str:
        """Get AccuWeather location key from coordinates"""
        try:
            url = "https://dataservice.accuweather.com/locations/v1/cities/geoposition/search"
            params = {
                'apikey': self.api_key,
                'q': f"{lat},{lon}",
                'details': True
            }
            
            response = self.session.get(url, params=params, timeout=10)
            
            response.raise_for_status()
            data = response.json()
            
            return data.get('Key')
        except requests.exceptions.RequestException as e:
            print(f"   [ERROR] AccuWeather Location Error: {e}")
            response = getattr(e, 'response', None)
            print(f"   [ERROR] Status: {response.status_code if response is not None else 'N/A'}")
            if response is not None:
                print(f"   [ERROR] Response: {e.response.text}")
            return None
        except Exception as e:
            print(f"   [ERROR] Unexpected error: {e}")
            import traceback
            traceback.print_exc()
            return None
    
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
        Note: AccuWeather free tier has limitations. May need paid plan for detailed data
        """
        try:
            location_key = self.get_location_key(lat, lon)
            if not location_key:
                print(f"   [ERROR] Could not get location key")
                return []
            
            params = {
                'apikey': self.api_key,
                'details': True,
                'metric': True  # Get data in metric units
            }
            
            url = f"{self.BASE_URL}/{location_key}"
            response = self.session.get(url, params=params, timeout=10)
            
            response.raise_for_status()
            
            data = response.json()

            # Get target date in the local timezone to filter correctly
            local_tz = ZoneInfo(TIMEZONE)
            target_local_date = datetime.now(local_tz).date()
            
            # Parse response - AccuWeather returns up to 12 hours
            hourly_data = []
            for item in data:
                # The DateTime string from AccuWeather includes timezone offset
                time_str = item.get('DateTime')
                if not time_str:
                    continue
                
                local_time = datetime.fromisoformat(time_str)

                # Check if the data point is for today in the local timezone
                # and if the hour is within the desired range
                if (
                    local_time.date() == target_local_date
                    and is_collection_hour(local_time.hour, start_hour, end_hour, interval_hours)
                ):
                    formatted_time = format_collection_timestamp(local_time)
                    parsed = self._parse_hourly_response(item, formatted_time)
                    if parsed:
                        hourly_data.append(parsed)
            
            return hourly_data
            
        except requests.exceptions.RequestException as e:
            print(f"   [ERROR] AccuWeather API Error: {e}")
            if hasattr(e, 'response') and e.response is not None:
                print(f"   [ERROR] Status: {e.response.status_code}")
                print(f"   [ERROR] Response: {e.response.text}")
            return []
        except Exception as e:
            print(f"   [ERROR] Unexpected error: {e}")
            import traceback
            traceback.print_exc()
            return []
    
    def _parse_hourly_response(self, item: Dict, formatted_time: str) -> Dict:
        """Parse AccuWeather hourly response"""
        rain = item.get('Rain')
        total_liquid = item.get('TotalLiquid')
        if isinstance(rain, dict):
            rain_mm = rain.get('Value', 0)
        elif isinstance(total_liquid, dict):
            rain_mm = total_liquid.get('Value', 0)
        else:
            rain_mm = 0

        return {
            'api': 'AccuWeather',
            'timestamp': formatted_time,
            'temperature': item.get('Temperature', {}).get('Value'),
            'humidity': item.get('RelativeHumidity'),
            'rain_mm': rain_mm,
            'rain_probability': item.get('RainProbability', item.get('PrecipitationProbability')),
            'cloud_density': item.get('CloudCover'),
            'wind_speed': item.get('Wind', {}).get('Speed', {}).get('Value'),
            'pressure': item.get('Pressure', {}).get('Value'),
            'visibility': item.get('Visibility', {}).get('Value'),
            'dewpoint': item.get('DewPoint', {}).get('Value'),
        }
