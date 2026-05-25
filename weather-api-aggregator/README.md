# Weather API Aggregator

A Python backend system to collect, normalize, and compare weather data from 4 different weather APIs for maximum accuracy and data completeness.

## 🎯 Features

- **Multi-API Data Collection**: Collect data from OpenWeatherMap, AccuWeather, Weather.com, and Tomorrow.io
- **3-Hourly Today Data**: Get weather forecasts for today at 9 AM, 12 PM, 3 PM, 6 PM, and 9 PM
- **Data Normalization**: Standardize data across all APIs with same parameters
- **Missing Data Handling**: Calculate missing parameters using scientific formulas:
  - Humidity from dew point using Magnus formula
  - Rain amount from precipitation rates
  - Rain probability from cloud cover and precipitation
- **API Comparison**: Compare accuracy and consistency across all 4 APIs
- **Ground Truth Validation**: Compare API data with actual measurements
- **Excel Export**: Output all data with statistics to formatted Excel files
- **Accuracy Scoring**: Calculate accuracy percentage for each API vs ground truth

## 📊 Parameters Extracted

1. **Temperature** (°C)
2. **Humidity** (%)
3. **Rain Probability** (%)
4. **Rain Amount** (mm)
5. **Cloud Density** (%)
6. **Wind Speed** (m/s)
7. **Pressure** (hPa)
8. **Visibility** (km)

## 📁 Project Structure

```
weather-api-aggregator/
├── config/
│   ├── config.py              # Configuration and API keys
│   └── .env.example           # Example environment variables
├── src/
│   ├── apis/
│   │   ├── openweathermap_api.py
│   │   ├── accuweather_api.py
│   │   ├── weathercom_api.py
│   │   └── tomorrowio_api.py
│   ├── data_processor.py       # Data normalization and formulas
│   ├── excel_exporter.py       # Excel export functionality
│   └── ground_truth_manager.py # Ground truth data management
├── data/                       # Output directory
├── main.py                     # Main aggregator script
├── examples.py                 # Usage examples
├── requirements.txt            # Python dependencies
└── README.md                   # This file
```

## 🚀 Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure API Keys

Copy `.env.example` to `.env`:
```bash
cp config/.env.example .env
```

Add your API keys to `.env`:
```
OPENWEATHERMAP_API_KEY=your_key_here
ACCUWEATHER_API_KEY=your_key_here
WEATHERCOM_API_KEY=your_key_here
TOMORROWIO_API_KEY=your_key_here
```

### 3. Set Location and Time

Edit `config/config.py`:
```python
LATITUDE = 31.77167  # IIT Mandi, Kamand, Himachal Pradesh
LONGITUDE = 76.98361  # IIT Mandi, Kamand, Himachal Pradesh
LOCATION_NAME = "IIT Mandi, Kamand, Himachal Pradesh"
START_HOUR = 9  # 9 AM
END_HOUR = 21   # 9 PM
DATA_INTERVAL_HOURS = 3  # 3-hourly comparison slots
```

### 4. Run the Pipeline

```bash
python main.py
```

## 📚 API Keys & How to Get Them

### OpenWeatherMap
- Go to https://openweathermap.org/api
- Sign up and get free API key
- Free tier allows 60 calls/minute

### AccuWeather
- Go to https://developer.accuweather.com/
- Sign up for free plan
- More detailed data but limited free calls

### Weather.com / WeatherAPI
- Go to https://www.weatherapi.com/
- Sign up for free tier
- Easier API, good free tier

### Tomorrow.io
- Go to https://www.tomorrow.io/
- Request API access
- Great accuracy, flexible free tier

## 💾 Excel Output

The script generates `weather_comparison.xlsx` with sheets:

1. **Combined Data** - All API data in one sheet
2. **Comparison Stats** - Statistical analysis (avg, min, max, variance)
3. **Individual API Sheets** - Separate sheet for each API
4. **Ground Truth** - Comparison with measured data & accuracy scores

## 🔬 Working with Ground Truth Data

### Add Manual Measurements

```python
aggregator.gt_manager.add_measurement(
    timestamp='2026-05-19 14:00',
    temperature=22.5,
    humidity=65,
    rain_mm=2.5,
    cloud_density=60,
    notes="Measured with weather station"
)
```

### Get All Measurements

```python
ground_truth = aggregator.gt_manager.get_all_measurements()
```

### Create Measurement Template

```python
aggregator.gt_manager.create_measurement_template(9, 21)
```

## 📊 Data Processing & Formulas

### Missing Humidity Calculation
Uses Magnus formula:
```
humidity = 100 * exp(ln((Td/T)^(a*T/(b+T))))
```
Where Td = dew point, T = temperature

### Rain Probability Estimation
```
probability = min(100, precipitation * 20 + cloud_cover * 0.1)
```

### Precipitation Conversion
Different APIs report precipitation differently:
- OpenWeatherMap: mm/hr
- AccuWeather: mm
- Weather.com: mm
- Tomorrow.io: mm/hr

## 🎯 Usage Examples

### Run Full Pipeline
```python
from main import WeatherAggregator
from config.config import LATITUDE, LONGITUDE, START_HOUR, END_HOUR

aggregator = WeatherAggregator(LATITUDE, LONGITUDE, START_HOUR, END_HOUR)
aggregator.run_full_pipeline()
```

### Get Data from Single API
```python
openweather_api = aggregator.apis['OpenWeatherMap']
data = openweather_api.get_today_hourly_data(40.7128, -74.0060)
```

### Compare with Ground Truth
```python
accuracy = aggregator.compare_with_ground_truth()
```

See `examples.py` for more detailed examples.

## 📈 Workflow

1. **Collect** data from all 4 APIs
2. **Normalize** to standard parameter format
3. **Process** missing values using formulas
4. **Compare** across APIs to identify differences
5. **Validate** against ground truth measurements
6. **Export** to Excel with statistics
7. **Analyze** which API is most accurate

## 🛠️ Customization

### Change Parameters to Extract

Edit `config/config.py`:
```python
REQUIRED_PARAMETERS = [
    'temperature',
    'humidity',
    'rain_probability',
    'rain_mm',
    'cloud_density',
    'wind_speed',
    'pressure'
]
```

### Change Time Range

```python
START_HOUR = 9   # 9 AM
END_HOUR = 21    # 9 PM
```

### Change Output Directory

```python
OUTPUT_DIR = 'weather_data'
```

## ⚠️ Notes

- Free API tiers have rate limits
- Some APIs require paid plans for detailed hourly data
- Data availability varies by location
- WeatherAPI.com is used for Weather.com integration (same provider)
- Accuracy depends on API tier and location

## 🔧 Troubleshooting

### APIKey Not Found
- Ensure `.env` file exists with correct keys
- Check API key validity

### No Data Retrieved
- Verify internet connection
- Check API rate limits
- Ensure location coordinates are valid

### Excel Export Error
- Ensure `data/` directory exists
- Check write permissions

## 📝 License

This project is open source.

## 👨‍💻 Author Notes

This system helps you determine which weather API is most accurate for your location by:
1. Getting real-time data from all 4 major providers
2. Normalizing to same format
3. Comparing with actual ground measurements
4. Scoring accuracy percentages

Use this to make informed decisions about which API to use for production systems.
