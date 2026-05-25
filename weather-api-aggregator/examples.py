"""
Usage examples and quick start guide
"""

# Example 1: Basic usage - Run complete pipeline
# =============================================
from main import WeatherAggregator
from config.config import LATITUDE, LONGITUDE, START_HOUR, END_HOUR

# Initialize aggregator
aggregator = WeatherAggregator(LATITUDE, LONGITUDE, START_HOUR, END_HOUR)

# Run complete pipeline
aggregator.run_full_pipeline()


# Example 2: Collect data only
# =============================
# aggregator = WeatherAggregator(LATITUDE, LONGITUDE)
# aggregator.collect_data_from_all_apis()
# print(aggregator.collected_data)


# Example 3: Add and compare ground truth measurements
# ======================================================
# # Add manual ground truth measurements
# aggregator.gt_manager.add_measurement(
#     timestamp='2024-05-15 09:00',
#     temperature=18.5,
#     humidity=72,
#     rain_mm=0,
#     cloud_density=40,
#     notes="Measured at weather station"
# )
#
# aggregator.gt_manager.add_measurement(
#     timestamp='2024-05-15 12:00',
#     temperature=22.5,
#     humidity=65,
#     rain_mm=2.5,
#     cloud_density=60,
#     notes="After rain shower"
# )
#
# # Run comparison
# accuracy = aggregator.compare_with_ground_truth()
# aggregator.export_to_excel(aggregator.compare_api_data(), accuracy)


# Example 4: Access individual API data
# =====================================
# openweather_api = aggregator.apis['OpenWeatherMap']
# tomorrow_data = openweather_api.get_tomorrow_hourly_data(40.7128, -74.0060)
# print(tomorrow_data)


# Example 5: Create ground truth template
# ========================================
# template_file = aggregator.gt_manager.create_measurement_template(9, 21)
# print(f"Template created at: {template_file}")


# Example 6: Get and display comparison statistics
# =================================================
# comparison = aggregator.compare_api_data()
# 
# for timestamp, metrics in comparison.items():
#     print(f"\n{timestamp}:")
#     print(f"  Temperature: avg={metrics['temperature']['avg']}°C, "
#           f"range={metrics['temperature']['min']}-{metrics['temperature']['max']}")
#     print(f"  Humidity: avg={metrics['humidity']['avg']}%, "
#           f"range={metrics['humidity']['min']}-{metrics['humidity']['max']}")
