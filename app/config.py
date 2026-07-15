"""
Application Configuration
"""

# Application Info
APP_NAME = "GolfSwingFusion"
APP_VERSION = "1.0.0"

# IMU Sensor Settings (ICM-20948)
IMU_SERIAL_BAUDRATE = 115200
IMU_BLE_SERVICE_UUID = "4fafc201-1fb5-459e-8fcc-c5c9c331914b"
IMU_BLE_CHAR_UUID = "beb5483e-36e1-4688-b7f5-ea07361b26a8"
IMU_DATA_RATE_HZ = 100  # Expected data rate

# OptiShot 2 Settings
OPTISHOT_VENDOR_ID = 0x0547
OPTISHOT_PRODUCT_ID = 0x3294
OPTISHOT_REPORT_SIZE = 60

# Club Settings
CLUB_LENGTH_METERS = 1.168  # Default driver length (46 inches)
CLUB_LENGTH_INCHES = 46.0

# Visualization Settings
DEFAULT_DEADBAND_DEG = 0.10
DEFAULT_SMOOTHING_WINDOW = 5
DEFAULT_NOISE_FLOOR_PERCENTILE = 25
DEFAULT_FILTER_TYPE = 'moving_average'

# Coordinate Systems
COORDINATE_SYSTEMS = ['ground', 'sensor', 'calibrated']
DEFAULT_COORDINATE_SYSTEM = 'ground'

# Database Settings
DATABASE_NAME = "golfswingfusion.db"

# Session Settings
MAX_SESSION_SWINGS = 1000
AUTO_SAVE_INTERVAL_SEC = 60

# Analysis Settings
IMPACT_DETECTION_THRESHOLD = 1000  # deg/s for angular velocity
MIN_SWING_DURATION_MS = 200
MAX_SWING_DURATION_MS = 3000

# Shot Dispersion Settings
DISPERSION_PLOT_RANGE_YARDS = 300
DISPERSION_PLOT_WIDTH_YARDS = 100

# Mock Mode Settings
MOCK_DATA_GENERATION_RATE_HZ = 10
MOCK_SHOT_INTERVAL_SEC = 3.0

# UI Settings
WINDOW_MIN_WIDTH = 1200
WINDOW_MIN_HEIGHT = 800
PLOT_UPDATE_INTERVAL_MS = 50

# Export Settings
EXPORT_CSV_DELIMITER = ","
EXPORT_TIMESTAMP_FORMAT = "%Y-%m-%d %H:%M:%S"

# Calibration Settings
CALIBRATION_POSITIONS = [
    "Address (Club behind ball)",
    "Top of Backswing",
    "Impact Position",
    "Follow Through"
]
CALIBRATION_SAMPLES_PER_POSITION = 50
