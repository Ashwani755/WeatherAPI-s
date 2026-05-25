"""
Quick Setup and Getting Started Guide
"""

# ============================================================================
# STEP 1: INSTALL DEPENDENCIES
# ============================================================================
# Run in terminal:
# pip install -r requirements.txt


# ============================================================================
# STEP 2: GET API KEYS (REQUIRED)
# ============================================================================

"""
OPENWEATHERMAP:
1. Go to: https://openweathermap.org/api
2. Sign up (free account)
3. Dashboard → API Keys → Copy your API key
4. Free tier: 60 calls/minute, 1000 calls/day
5. Get: One Call 3.0 API

ACCUWEATHER:
1. Go to: https://developer.accuweather.com/
2. Sign up (free tier available)
3. Dashboard → My Apps
4. Create application
5. Free tier: 50 calls/day
6. Requires location key lookup first

WEATHER.COM (Using WeatherAPI instead - easier):
1. Go to: https://www.weatherapi.com/
2. Sign up (free tier)
3. Dashboard → API Key
4. Copy your key
5. Free tier: 1000 calls/day

TOMORROW.IO:
1. Go to: https://www.tomorrow.io/
2. Sign up (free tier)
3. Dashboard → API Keys
4. Create key
5. Free tier: sufficient for testing
"""


# ============================================================================
# STEP 3: CREATE .env FILE
# ============================================================================

# Copy this to .env file in project root:
"""
OPENWEATHERMAP_API_KEY=your_key_here
ACCUWEATHER_API_KEY=your_key_here
WEATHERCOM_API_KEY=your_key_here
TOMORROWIO_API_KEY=your_key_here
LATITUDE=31.77167
LONGITUDE=76.98361
LOCATION_NAME="IIT Mandi, Kamand, Himachal Pradesh"
"""


# ============================================================================
# STEP 4: RUN YOUR FIRST COLLECTION
# ============================================================================

"""
Python code:
"""

from main import WeatherAggregator
from config.config import LATITUDE, LONGITUDE, START_HOUR, END_HOUR

# Create aggregator instance
aggregator = WeatherAggregator(
    lat=LATITUDE,
    lon=LONGITUDE,
    start_hour=START_HOUR,
    end_hour=END_HOUR
)

# Run complete pipeline:
# - Collects from all 4 APIs
# - Processes and normalizes data
# - Compares across APIs
# - Exports to Excel
aggregator.run_full_pipeline()

# Output files will be in: data/ folder
# Main file: data/weather_comparison.xlsx


# ============================================================================
# STEP 5: ADD GROUND TRUTH MEASUREMENTS (OPTIONAL)
# ============================================================================

"""
To validate API accuracy, add your own measurements:
"""

# Add one measurement
aggregator.gt_manager.add_measurement(
    timestamp='2026-05-19 14:00',
    temperature=22.5,      # Your measured temperature in °C
    humidity=65,           # Your measured humidity in %
    rain_mm=2.5,          # Your measured rain in mm
    cloud_density=60,     # Your cloud cover estimate %
    notes="Measured with weather station"
)

# Add multiple measurements
measurements = [
    {
        'timestamp': '2026-05-19 09:00',
        'temperature': 18.5,
        'humidity': 72,
        'rain_mm': 0,
        'cloud_density': 40,
        'notes': 'Morning'
    },
    {
        'timestamp': '2026-05-19 12:00',
        'temperature': 22.5,
        'humidity': 65,
        'rain_mm': 2.5,
        'cloud_density': 60,
        'notes': 'Noon - after rain'
    },
    {
        'timestamp': '2026-05-19 21:00',
        'temperature': 19.0,
        'humidity': 70,
        'rain_mm': 1.0,
        'cloud_density': 55,
        'notes': 'Night'
    },
]

for m in measurements:
    aggregator.gt_manager.add_measurement(**m)

# Now run pipeline - it will include accuracy scores
aggregator.run_full_pipeline()


# ============================================================================
# STEP 6: ANALYZE RESULTS
# ============================================================================

"""
Excel file (weather_comparison.xlsx) will have sheets:

1. Combined Data:
   - All data from 4 APIs in one place
   - Easy to visually compare values
   - Shows which APIs have missing data

2. Comparison Stats:
   - Average, Min, Max for each metric at each time
   - Variance (how different APIs are)
   - Low variance = APIs agree more

3. Individual API Sheets:
   - Separate sheet for each API
   - All their data points
   - Shows gaps and completeness

4. Ground Truth:
   - Your measurements vs API predictions
   - Accuracy scores for each API
   - Shows which API matches reality best

5. Summary Report (text file):
   - Data collection statistics
   - Parameter availability per API
   - Overall statistics
"""


# ============================================================================
# STEP 7: INTERPRET THE RESULTS
# ============================================================================

"""
ACCURACY SCORE INTERPRETATION:
- 100% = Perfect match with ground truth
- 85-99% = Very good, usable for most applications
- 70-84% = Good, acceptable with known biases
- 50-69% = Fair, useful for general info only
- <50% = Poor accuracy, not recommended

VARIANCE INTERPRETATION:
- Low variance (0-5) = All APIs agree
- Medium variance (5-15) = APIs differ somewhat
- High variance (>15) = APIs significantly disagree

CHOOSING AN API:
- Best accuracy vs ground truth = Most reliable
- Lowest variance = Most consistent
- Full parameters available = Least processing needed
- Consider cost vs benefits for production use
"""


# ============================================================================
# COMMON TASKS
# ============================================================================

"""
1. Collect data only (no comparison):
   aggregator.collect_data_from_all_apis()
   print(aggregator.collected_data)

2. Process/normalize data:
   aggregator.normalize_and_process_data()
   print(aggregator.normalized_data)

3. Compare only APIs (no ground truth):
   comparison = aggregator.compare_api_data()

4. Add ground truth data:
   aggregator.gt_manager.add_measurement(...)

5. Get ground truth data:
   gt = aggregator.gt_manager.get_all_measurements()

6. Export to Excel:
   aggregator.export_to_excel(comparison, accuracy)

7. Generate summary:
   aggregator.generate_summary()

8. Get single API data:
   owm = aggregator.apis['OpenWeatherMap']
   data = owm.get_today_hourly_data(31.77167, 76.98361)
"""


# ============================================================================
# TROUBLESHOOTING
# ============================================================================

"""
PROBLEM: "APIKey not found"
SOLUTION: 
- Make sure .env file exists with your keys
- Run: ls .env (Linux/Mac) or dir .env (Windows)
- Verify API keys are correct in .env

PROBLEM: "Connection timeout"
SOLUTION:
- Check internet connection
- Verify API endpoint URLs
- Check API rate limits (may be exceeded)

PROBLEM: "No data retrieved"
SOLUTION:
- Check API keys are valid
- Verify location coordinates
- Check API service status
- Try one API at a time

PROBLEM: "Excel file error"
SOLUTION:
- Ensure data/ directory exists
- Check write permissions
- Close Excel if file is already open
- Check disk space

PROBLEM: "Missing parameters"
SOLUTION:
- Not all APIs provide all data
- System will calculate from available data
- Check data availability percentages
- Some APIs need paid plans for full data
"""


# ============================================================================
# NEXT STEPS
# ============================================================================

"""
After running initial collection:

1. Review Excel output
2. Add ground truth measurements
3. Identify which API is most accurate for your location
4. Consider cost vs benefit of each API
5. Choose API(s) for production use
6. Monitor accuracy over time (seasonal changes)
7. Build your weather application using best API(s)
"""


if __name__ == "__main__":
    print("See this file for step-by-step instructions!")
    print("Run: python main.py")
