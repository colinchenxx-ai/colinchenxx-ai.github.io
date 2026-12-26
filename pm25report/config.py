"""All tunable settings in one place."""

# --- Data sources (BC Ministry of Environment, unverified real-time data) ---
# Rolling ~30 days of hourly PM2.5 for every station in BC.
PM25_URL = (
    "https://www.env.gov.bc.ca/epd/bcairquality/aqo/csv/"
    "Hourly_Raw_Air_Data/Air_Quality/PM25.csv"
)
# Station metadata (used to pick the Metro Vancouver network).
STATIONS_URL = (
    "https://www.env.gov.bc.ca/epd/bcairquality/aqo/csv/"
    "bc_air_monitoring_stations.csv"
)
REGION_CATEGORY = "METRO VANCOUVER"  # value of CATEGORY in the stations file

# --- Anomaly rules ---
# Ordinary-conditions P95 of |adjacent weekly mean changes| at North Vancouver
# Mahon Park (NAPS 100132), 2020–2023; BC TFEE pairs excluded.
# Rounded to two decimals for operational use. A regional screening pilot,
# not a station-specific calibration for every station or a sensor-fault test.
SEASONAL_CHANGE_THRESHOLDS = {"winter": 2.81, "spring": 2.89, "summer": 3.95, "autumn": 5.71}
THRESHOLD_METHOD = "mahon-park-seasonal-p95-v1"

def threshold_season(month: int) -> str:
    return ("winter", "spring", "summer", "autumn")[(month % 12) // 3]

def change_threshold(month: int) -> float:
    return SEASONAL_CHANGE_THRESHOLDS[threshold_season(month)]


MIN_COMPLETENESS = 0.75      # need >= 75% valid hours in BOTH weeks to judge a station
DAILY_OBJECTIVE = 25.0       # BC 24-hour PM2.5 objective, µg/m³
MIN_HOURS_PER_DAY = 18       # a daily mean needs >= 18 valid hours
MAX_DATA_AGE_HOURS = 48      # fail loudly if the newest data is older than this
VALID_RANGE = (-3.0, 1000.0) # outside this -> discard; small negatives -> 0

# --- Map colour classes (fixed, so weeks are comparable) ---
BINS = [0, 5, 10, 15, 25, 35, 1e9]
BIN_LABELS = ["0–5", "5–10", "10–15", "15–25", "25–35", "> 35"]
BIN_COLORS = ["#1a9850", "#91cf60", "#d9ef8b", "#fee08b", "#fc8d59", "#b2182b"]
