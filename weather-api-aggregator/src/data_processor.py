"""
Data processing and normalization module
Handles missing parameters and standardizes data from all APIs
"""
import math
from datetime import datetime
from typing import Dict, List, Optional


class DataProcessor:
    """Process and normalize weather data from different APIs"""
    
    @staticmethod
    def calculate_humidity_from_dewpoint(temp: float, dewpoint: float) -> float:
        """
        Calculate humidity using Magnus formula if not directly available
        temp: temperature in Celsius
        dewpoint: dew point in Celsius
        """
        if temp is None or dewpoint is None:
            return None
        
        def magnus(t):
            return (17.27 * t) / (237.7 + t)
        
        humidity = 100 * (math.exp(magnus(dewpoint) - magnus(temp)))
        return round(min(100, max(0, humidity)), 2)
    
    @staticmethod
    def calculate_rain_from_precipitation(precip_rate: float, duration_hours: float = 1) -> float:
        """
        Calculate rain in mm from precipitation rate
        precip_rate: precipitation rate (various units from different APIs)
        duration_hours: hour duration (default 1 for hourly)
        """
        if not precip_rate:
            return 0
        return round(precip_rate * duration_hours, 2)
    
    @staticmethod
    def estimate_rain_probability(cloud_cover: float, precipitation: float) -> float:
        """
        Estimate rain probability from cloud cover and precipitation
        cloud_cover: percentage (0-100)
        precipitation: amount in mm
        """
        if precipitation and precipitation > 0:
            return min(100, round(precipitation * 20 + (cloud_cover * 0.1), 2))
        elif cloud_cover is not None:
            return min(100, round(cloud_cover * 0.7, 2))
        return 0
    
    @staticmethod
    def normalize_to_percentage(value: float, min_val: float = 0, max_val: float = 100) -> float:
        """Normalize any value to 0-100 percentage"""
        if value is None:
            return None
        normalized = ((value - min_val) / (max_val - min_val)) * 100
        return round(min(100, max(0, normalized)), 2)
    
    @staticmethod
    def fill_missing_parameters(data: Dict, api_name: str) -> Dict:
        """
        Fill missing parameters using formulas and calculations
        """
        standardized = {
            'api': api_name,
            'timestamp': data.get('timestamp'),
            'humidity': data.get('humidity'),
            'rain_probability': data.get('rain_probability'),
            'rain_mm': data.get('rain_mm'),
            'cloud_density': data.get('cloud_density'),
        }
        
        # Fill humidity if missing
        if standardized['humidity'] is None and 'dewpoint' in data and 'temperature' in data:
            standardized['humidity'] = DataProcessor.calculate_humidity_from_dewpoint(
                data['temperature'],
                data['dewpoint']
            )
        
        # Fill rain_mm if missing
        if standardized['rain_mm'] is None and 'precipitation_rate' in data:
            standardized['rain_mm'] = DataProcessor.calculate_rain_from_precipitation(
                data['precipitation_rate']
            )
        
        # Fill rain_probability if missing
        if standardized['rain_probability'] is None:
            standardized['rain_probability'] = DataProcessor.estimate_rain_probability(
                standardized['cloud_density'] or 0,
                standardized['rain_mm'] or 0
            )
        
        return standardized
    
    @staticmethod
    def validate_data(data: Dict) -> bool:
        """Validate that data has minimum required parameters"""
        required = ['timestamp', 'cloud_density']
        return all(data.get(param) is not None for param in required)


class DataComparator:
    """Compare data with ground truth measurements"""
    
    @staticmethod
    def calculate_accuracy_vs_ground_truth(api_data: Dict, ground_truth: Dict, parameter: str) -> float:
        """
        Calculate accuracy of API data compared to ground truth
        Returns percentage accuracy (0-100)
        """
        api_value = api_data.get(parameter)
        ground_value = ground_truth.get(parameter)
        
        if api_value is None or ground_value is None:
            return None
        
        # Calculate difference
        if parameter in ['rain_mm']:
            difference = abs(api_value - ground_value)
            # Normalize to 0-100 accuracy scale
            accuracy = max(0, 100 - (difference * 10))
        else:
            # For percentages (humidity, cloud_density, rain_probability)
            difference = abs(api_value - ground_value)
            accuracy = 100 - difference
        
        return round(accuracy, 2)
