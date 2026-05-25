"""
Configuration file for Weather API credentials and settings
"""
import os
from dotenv import load_dotenv

CONFIG_DIR = os.path.dirname(os.path.abspath(__file__))
load_dotenv(os.path.join(CONFIG_DIR, '.env'))


def _get_float_env(name: str, default: float) -> float:
    value = os.getenv(name)
    if value is None:
        return default
    try:
        return float(value)
    except ValueError:
        return default

# API Keys
ACCUWEATHER_API_KEY = os.getenv('ACCUWEATHER_API_KEY', 'your_accuweather_key_here')
WEATHERCOM_API_KEY = os.getenv('WEATHERCOM_API_KEY', 'your_weathercom_key_here')
TOMORROWIO_API_KEY = os.getenv('TOMORROWIO_API_KEY', 'your_tomorrowio_key_here')
WEATHERBIT_API_KEY = os.getenv('WEATHERBIT_API_KEY', 'your_weatherbit_key_here')
OPENWEATHERMAP_API_KEY = os.getenv('OPENWEATHERMAP_API_KEY', 'your_openweathermap_key_here')

# Location settings
LATITUDE = _get_float_env('LATITUDE', 31.77167)  # Default: IIT Mandi, Kamand, Himachal Pradesh
LONGITUDE = _get_float_env('LONGITUDE', 76.98361)
LOCATION_NAME = os.getenv('LOCATION_NAME', "IIT Mandi, Kamand, Himachal Pradesh")

# Time settings
TIMEZONE = 'Asia/Kolkata'  # Set to Indian Standard Time
START_HOUR = 9  # 9 AM
END_HOUR = 21   # 9 PM
DATA_INTERVAL_HOURS = 3  # Collect 3-hourly data: 09:00, 12:00, 15:00, 18:00, 21:00

# Output settings
OUTPUT_DIR = 'data'
EXCEL_FILENAME = 'weather_comparison.xlsx'

# Parameters to extract and compare
REQUIRED_PARAMETERS = [
    'humidity',
    'rain_probability',
    'rain_mm',
    'cloud_density'
]
