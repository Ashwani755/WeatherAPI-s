"""
Tomorrow.io API Integration
API Doc: https://docs.tomorrow.io/
"""
import requests
from datetime import datetime, timedelta
from typing import Dict, List
from zoneinfo import ZoneInfo
from config.config import DATA_INTERVAL_HOURS, TIMEZONE
from src.time_utils import format_collection_timestamp, is_collection_hour


class TomorrowIOAPI:
    """Fetch weather data from Tomorrow.io"""
    
    BASE_URL = "https://api.tomorrow.io/v4/weather/forecast"
    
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
        Get hourly weather data for today from Tomorrow.io
        """
        try:
            params = {
                'location': f"{lat},{lon}",
                'timesteps': 'hourly',
                'units': 'metric',
                'fields': [
                    'temperature',
                    'humidity',
                    'precipitationProbability',
                    'precipitationIntensity',
                    'cloudCover',
                    'windSpeed',
                    'pressureSurfaceLevel',
                    'dewPoint',
                    'visibility'
                ],
                'apikey': self.api_key
            }
            
            response = self.session.get(self.BASE_URL, params=params, timeout=10)
            
            response.raise_for_status()
            
            data = response.json()
            
            # Parse hourly data
            hourly_data = []
            if 'timelines' in data and 'hourly' in data['timelines']:
                hourly_intervals = data['timelines']['hourly']

                # Get today's date in the local timezone to filter correctly
                local_tz = ZoneInfo(TIMEZONE)
                target_local_date = datetime.now(local_tz).date()

                for timestep in hourly_intervals:
                    time_str = timestep.get('time')
                    # The timestamp from Tomorrow.io is in UTC (indicated by 'Z')
                    utc_time = datetime.fromisoformat(time_str.replace('Z', '+00:00'))
                    local_time = utc_time.astimezone(local_tz)
                    
                    # Filter by today's date and the desired hour range in the local timezone
                    if (
                        local_time.date() == target_local_date
                        and is_collection_hour(local_time.hour, start_hour, end_hour, interval_hours)
                    ):
                        formatted_time = format_collection_timestamp(local_time)
                        parsed = self._parse_hourly_response(timestep, formatted_time)
                        if parsed:
                            hourly_data.append(parsed)
            else:
                print(f"   [ERROR] No 'timelines' in response")
            
            return hourly_data
            
        except requests.exceptions.RequestException as e:
            print(f"   [ERROR] Tomorrow.io Request Error: {e}")
            response = getattr(e, 'response', None)
            print(f"   [ERROR] Status: {response.status_code if response is not None else 'N/A'}")
            if response is not None:
                print(f"   [ERROR] Response: {response.text}")
            return []
        except Exception as e:
            print(f"   [ERROR] Tomorrow.io Unexpected error: {e}")
            import traceback
            traceback.print_exc()
            return []
    
    def _parse_hourly_response(self, timestep: Dict, formatted_time: str) -> Dict:
        """Parse Tomorrow.io hourly response"""
        values = timestep.get('values', {})
        
        return {
            'api': 'Tomorrow.io',
            'timestamp': formatted_time,
            'temperature': values.get('temperature'),
            'humidity': values.get('humidity'),
            'rain_mm': self._convert_precipitation(values.get('precipitationIntensity', 0)),
            'rain_probability': values.get('precipitationProbability'),
            'cloud_density': values.get('cloudCover'),
            'wind_speed': values.get('windSpeed'),
            'pressure': values.get('pressureSurfaceLevel'),
            'visibility': values.get('visibility'),
            'dewpoint': values.get('dewPoint'),
            'precipitation_rate': values.get('precipitationIntensity', 0),
        }
    
    def _convert_precipitation(self, intensity: float) -> float:
        """Convert precipitation intensity to mm"""
        # Tomorrow.io uses mm/hr, so for hourly it's already in mm
        return intensity if intensity else 0
