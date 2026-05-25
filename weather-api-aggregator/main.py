"""
Main script to orchestrate weather data collection from multiple APIs
"""
import sys
import os
from datetime import datetime
from zoneinfo import ZoneInfo

import traceback

# Add src to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from config.config import (
    ACCUWEATHER_API_KEY, WEATHERCOM_API_KEY, TOMORROWIO_API_KEY, 
    WEATHERBIT_API_KEY, OPENWEATHERMAP_API_KEY,
    LATITUDE, LONGITUDE, START_HOUR, END_HOUR, DATA_INTERVAL_HOURS,
    TIMEZONE, OUTPUT_DIR
)
from src.apis.accuweather_api import AccuWeatherAPI
from src.apis.weathercom_api import WeatherComAPI
from src.apis.tomorrowio_api import TomorrowIOAPI
from src.apis.open_meteo_api import OpenMeteoAPI
from src.apis.weatherbit_api import WeatherbitAPI
from src.apis.openweathermap_api import OpenWeatherMapAPI
from src.data_processor import DataProcessor, DataComparator
from src.excel_exporter import ExcelExporter
from src.ground_truth_manager import GroundTruthManager


class WeatherAggregator:
    """Main aggregator for collecting and comparing weather data"""
    
    def __init__(
        self,
        lat: float,
        lon: float,
        start_hour: int = 9,
        end_hour: int = 21,
        interval_hours: int = 3,
    ):
        self.lat = lat
        self.lon = lon
        self.start_hour = start_hour
        self.end_hour = end_hour
        self.interval_hours = interval_hours
        self.local_tz = ZoneInfo(TIMEZONE)
        self.collection_date = datetime.now(self.local_tz).date()
        
        # Initialize APIs
        self.apis = {
            'OpenWeatherMap': OpenWeatherMapAPI(OPENWEATHERMAP_API_KEY),
            'AccuWeather': AccuWeatherAPI(ACCUWEATHER_API_KEY),
            'WeatherAPI.com': WeatherComAPI(WEATHERCOM_API_KEY),
            'Tomorrow.io': TomorrowIOAPI(TOMORROWIO_API_KEY),
            'Open-Meteo': OpenMeteoAPI(),
            'Weatherbit': WeatherbitAPI(WEATHERBIT_API_KEY),
        }
        
        self.data_processor = DataProcessor()
        self.comparator = DataComparator()
        self.exporter = ExcelExporter(OUTPUT_DIR)
        self.gt_manager = GroundTruthManager(OUTPUT_DIR)
        
        self.collected_data = {}
        self.normalized_data = {}
    
    def collect_data_from_all_apis(self):
        """Collect today's weather data from all APIs."""
        print("\n" + "="*60)
        print("COLLECTING WEATHER DATA FROM ALL APIS")
        print("="*60)
        print(
            f"[WINDOW] {self.collection_date} "
            f"{self.start_hour:02d}:00 to {self.end_hour:02d}:00 "
            f"every {self.interval_hours} hours ({TIMEZONE})"
        )
        now = datetime.now(self.local_tz)
        if now.hour > self.start_hour:
            print(
                "[WARN] Some forecast APIs may not return earlier slots "
                f"because the current time is {now.strftime('%H:%M')}."
            )
            print(
                f"[WARN] For full {self.start_hour:02d}:00-{self.end_hour:02d}:00 "
                f"forecast data, run this script at or before {self.start_hour:02d}:00."
            )
        
        for api_name, api in self.apis.items():
            print(f"\n[API] Fetching data from {api_name}...")
            try:
                data = api.get_today_hourly_data(
                    self.lat,
                    self.lon,
                    self.start_hour,
                    self.end_hour,
                    self.interval_hours,
                )
                self.collected_data[api_name] = data
                print(f"[OK] Retrieved {len(data)} data points")
            except Exception as e:
                print(f"[FAIL] Error: {e}")
                self.collected_data[api_name] = []
    
    def normalize_and_process_data(self):
        """Normalize data from all APIs and fill missing parameters"""
        print("\n" + "="*60)
        print("NORMALIZING AND PROCESSING DATA")
        print("="*60)
        
        for api_name, data_list in self.collected_data.items():
            print(f"\n[PROCESS] Processing {api_name}...")
            normalized = []
            
            for item in data_list:
                # Fill missing parameters using formulas
                processed_item = self.data_processor.fill_missing_parameters(item, api_name)
                
                # Validate data
                if self.data_processor.validate_data(processed_item):
                    normalized.append(processed_item)
            
            self.normalized_data[api_name] = normalized
            print(f"[OK] Processed {len(normalized)} valid data points")
            
            # Show data availability
            if normalized:
                self._show_data_availability(api_name, normalized)
    
    def _show_data_availability(self, api_name: str, data: list):
        """Show percentage of available parameters"""
        if not data:
            return
        
        params_count = {
            'humidity': 0,
            'rain_probability': 0,
            'rain_mm': 0,
            'cloud_density': 0,
        }
        
        for item in data:
            for param in params_count:
                if item.get(param) is not None:
                    params_count[param] += 1
        
        print(f"[PARAMS] Parameter Availability:")
        for param, count in params_count.items():
            availability = (count / len(data)) * 100
            print(f"  - {param}: {availability:.1f}%")
    
    def compare_with_ground_truth(self, ground_truth_data: dict = None):
        """Compare API data with ground truth measurements"""
        print("\n" + "="*60)
        print("COMPARING WITH GROUND TRUTH")
        print("="*60)
        
        if not ground_truth_data:
            ground_truth_data = self.gt_manager.get_all_measurements()
        
        if not ground_truth_data:
            print("\n[WARN] No ground truth data available. Add measurements first.")
            print("   Example: aggregator.gt_manager.add_measurement(...)")
            return {}
        
        accuracy_scores = {}
        
        for timestamp, gt_values in ground_truth_data.items():
            accuracy_scores[timestamp] = {}
            
            for api_name, api_data in self.normalized_data.items():
                # Find data point closest to timestamp
                api_point = self._find_data_point_by_timestamp(api_data, timestamp)
                
                if not api_point:
                    continue
                
                # Calculate accuracy for each parameter
                param_scores = {}
                for param in ['humidity', 'rain_mm', 'cloud_density']:
                    score = self.comparator.calculate_accuracy_vs_ground_truth(
                        api_point, gt_values, param
                    )
                    if score is not None:
                        param_scores[param] = score
                
                # Calculate overall accuracy
                if param_scores:
                    overall_accuracy = sum(param_scores.values()) / len(param_scores)
                    accuracy_scores[timestamp][api_name] = {
                        'overall': round(overall_accuracy, 2),
                        'details': param_scores
                    }
                    
                    print(f"\n{api_name} @ {timestamp}:")
                    print(f"  Overall Accuracy: {overall_accuracy:.2f}%")
                    for param, score in param_scores.items():
                        print(f"  - {param}: {score:.2f}%")
        
        return accuracy_scores
    
    def _find_data_point_by_timestamp(self, data: list, timestamp: str) -> dict:
        """Find data point matching timestamp"""
        for item in data:
            if item.get('timestamp') == timestamp:
                return item
        return None
    
    def export_to_excel(self, accuracy_scores: dict = None, ground_truth: dict = None):
        """Export all data to Excel"""
        print("\n" + "="*60)
        print("EXPORTING TO EXCEL")
        print("="*60)
        
        if not ground_truth:
            ground_truth = self.gt_manager.get_all_measurements()
        
        self.exporter.export_all_data(
            self.normalized_data,
            ground_truth,
            accuracy_scores
        )
    
    def generate_summary(self):
        """Generate summary report"""
        report = self.exporter.create_summary_report(self.normalized_data)
        print("\n" + report)
    
    def run_full_pipeline(self):
        """Run complete data collection and analysis pipeline"""
        print("\n" + "--- WEATHER API AGGREGATOR - FULL PIPELINE ---" + "\n")
        print(
            f"[AUTO] Running for today's date: {self.collection_date} "
            f"({self.start_hour:02d}:00-{self.end_hour:02d}:00, "
            f"every {self.interval_hours} hours, {TIMEZONE})"
        )
        
        # 1. Collect data
        self.collect_data_from_all_apis()
        
        # 2. Normalize data
        self.normalize_and_process_data()
        
        # 3. Compare with ground truth (if available)
        accuracy_scores = self.compare_with_ground_truth()
        
        # 4. Export to Excel
        self.export_to_excel(accuracy_scores)
        
        # 5. Generate summary
        self.generate_summary()
        
        print("\n" + "="*60)
        print("[SUCCESS] PIPELINE COMPLETE")
        print("="*60)
        print(f"\n[OUT] Output directory: {os.path.abspath(OUTPUT_DIR)}")


def main():
    """Main entry point"""
    try:
        # Initialize aggregator
        aggregator = WeatherAggregator(
            LATITUDE, 
            LONGITUDE,
            START_HOUR,
            END_HOUR,
            DATA_INTERVAL_HOURS
        )
        
        # Run the full pipeline
        aggregator.run_full_pipeline()
        
        # Example: Add ground truth measurement (uncomment to test)
        # aggregator.gt_manager.add_measurement(
        #     '2026-05-19 14:00',
        #     humidity=65,
        #     rain_mm=2.5,
        #     cloud_density=60,
        #     notes="Measured with personal weather station"
        # )
        
        return aggregator
    
    except Exception as e:
        print(f"\n[FATAL ERROR] An unhandled exception occurred: {e}")
        traceback.print_exc()
        return None


if __name__ == "__main__":
    aggregator = main()
