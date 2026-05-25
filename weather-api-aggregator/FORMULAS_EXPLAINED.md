# 🧮 Mathematical Formulas & Algorithms

This document provides a detailed explanation of the mathematical formulas and algorithmic estimations used in the **Weather API Aggregator** project to ensure complete datasets. 

Since the core goal of this project is to extract data and ensure all parameters are filled for **manual comparison**, these calculations act as a crucial "fallback mechanism." They mathematically reconstruct missing parameters so that you are guaranteed a perfect, 1:1 completed dataset across all weather services when you review the exported Excel files.

---

## 1. The Magnus Formula (Calculating Humidity)

**What it calculates:** Relative Humidity (%)
**When it is used:** If an API provides the `Temperature` and `Dew Point`, but fails to provide the Relative Humidity.
+
### How it works:
The Magnus-Tetens formula is a widely accepted scientific approximation used in meteorology to relate temperature, dew point, and humidity.

1. First, we calculate the saturation vapor pressure curve for both the Dew Point (`Td`) and the Temperature (`T`) using the constants `a = 17.27` and `b = 237.7`.
2. **Curve calculation:** `f(x) = (17.27 * x) / (237.7 + x)`
3. We find the difference between the curve at the Dew Point and the curve at the actual Temperature.
4. Finally, we apply the exponential function to this difference and multiply by 100.

### The Math:
```text
Humidity = 100 * e^( f(DewPoint) - f(Temperature) )
```
*Note: The script automatically caps the output between 0% and 100% to prevent edge-case mathematical anomalies.*

---

## 2. Rain Amount Conversion

**What it calculates:** Total Accumulated Rain (mm)
**When it is used:** If an API provides a "Precipitation Rate" (e.g., mm per hour) rather than the actual volume of rain accumulated.

### How it works:
This is a straightforward volumetric conversion. Since the aggregator normalizes data into 1-hour hourly blocks, it multiplies the given rate by the time duration.

### The Math:
```text
Rain Amount (mm) = Precipitation Rate * Duration (Hours)
```

---

## 3. Rain Probability Estimation

**What it calculates:** Chance of Rain (0-100%)
**When it is used:** If an API provides metrics like `Cloud Density` and `Rain Amount`, but does not provide an explicit Probability of Precipitation (PoP).

### How it works:
The script uses a weighted estimation logic based on existing meteorological indicators:

*   **Scenario A (Active Rain):** If the data indicates precipitation is greater than 0, the base probability is highly likely. The script multiplies the rain amount by 20 and adds a slight modifier based on cloud cover.
    *   *Math:* `Probability = (Precipitation * 20) + (Cloud Cover * 0.1)`
*   **Scenario B (No Rain, but Cloudy):** If it is not raining, but clouds are present, the script assumes the probability of rain is 70% of the total cloud cover. (e.g., 100% cloud cover = 70% chance of rain).
    *   *Math:* `Probability = Cloud Cover * 0.7`
*   **Scenario C (Clear):** Defaults to 0%.