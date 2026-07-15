# GolfSwingFusion

A comprehensive golf swing analysis application that combines IMU sensor data (ICM-20948) with OptiShot 2 launch monitor data for advanced swing analysis and shot dispersion visualization.

## Features

### Data Sources
- **ICM-20948 IMU Sensor**: 3D club path tracking, swing speed, and face orientation
- **OptiShot 2**: Ball flight data, dispersion patterns, and shot analytics
- **Dual Mode**: Use either source independently or combine both for comprehensive analysis

### Visualization
- **3D Club Path**: Real-time 3D visualization of club head movement
- **Shot Dispersion**: Top-down view of shot patterns
- **Speed Analysis**: Club head speed throughout the swing
- **Face Direction**: Club face orientation tracking
- **Comparative Analysis**: Correlate swing mechanics with shot outcomes

### Analysis Features
- Sensor calibration for any mounting angle
- Impact detection and analysis
- Dispersion metrics and consistency scoring
- Session management and historical data
- Export to CSV for further analysis
- Coaching insights based on combined data

## Hardware Requirements

### ICM-20948 Setup
- ESP32 development board
- ICM-20948 9-axis IMU sensor
- USB cable or BLE support
- Sensor mount for club head

### OptiShot 2 Setup
- OptiShot 2 device
- USB connection to PC
- Windows 11 compatible

## Software Requirements

- Python 3.11+
- PyQt6
- matplotlib
- numpy
- hidapi (for OptiShot)
- pyserial (for IMU sensor)
- bleak (for BLE support)

## Installation

```powershell
# Clone the repository
cd c:\Projects\GolfSwingFusion

# Create virtual environment
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# Install dependencies
pip install -r requirements.txt
```

## Usage

### Start the Application

```powershell
# With OptiShot connected
python -m app.main

# Mock mode (no hardware)
python -m app.main --mock

# IMU only mode
python -m app.main --imu-only

# OptiShot only mode  
python -m app.main --optishot-only
```

### Workflow

1. **Connect Devices**: Plug in OptiShot 2 and/or ESP32 IMU sensor
2. **Calibrate IMU**: Run calibration wizard for first-time setup
3. **Start Session**: Begin capturing swings
4. **Analyze**: View 3D swing path and shot dispersion
5. **Review**: Compare metrics and get coaching insights
6. **Export**: Save session data for future reference

## Project Structure

```
app/
  ├── main.py                    # Application entry point
  ├── config.py                  # Configuration settings
  ├── device/                    # Device communication
  │   ├── imu_capture.py        # ICM-20948 data capture
  │   ├── optishot_reader.py    # OptiShot 2 interface
  │   └── device_manager.py     # Multi-device coordination
  ├── domain/                    # Data models
  │   ├── swing_data.py         # Swing data structures
  │   ├── shot_data.py          # Shot data structures
  │   └── session.py            # Session management
  ├── analytics/                 # Analysis engines
  │   ├── swing_analyzer.py     # 3D swing analysis
  │   ├── dispersion_analyzer.py # Shot pattern analysis
  │   └── fusion_analyzer.py    # Combined analysis
  ├── visualization/             # Visualization modules
  │   ├── swing_3d_view.py      # 3D club path
  │   ├── dispersion_view.py    # Shot dispersion plot
  │   └── comparison_view.py    # Side-by-side comparison
  ├── storage/                   # Data persistence
  │   ├── database.py           # SQLite database
  │   └── export.py             # CSV export
  └── ui/                        # User interface
      ├── main_window.py        # Main application window
      ├── calibration_dialog.py # IMU calibration UI
      └── settings_dialog.py    # Application settings

firmware/                        # ESP32 firmware (from GolfSwingAnalyzer)
data/                           # Sample data and sessions
docs/                           # Documentation
tests/                          # Unit tests
```

## Integration Benefits

- **Swing Path + Shot Outcome**: Correlate 3D club movement with actual ball flight
- **Impact Analysis**: Compare sensor-detected impact with OptiShot contact point
- **Validation**: Use OptiShot data to validate IMU calculations
- **Comprehensive Coaching**: Combine mechanics and results for better insights

## License

Combined from GolfSwingAnalyzer and RangeLens projects.
