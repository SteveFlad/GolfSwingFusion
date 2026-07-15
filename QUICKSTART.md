# GolfSwingFusion - Quick Start Guide

## Installation

1. **Create and activate virtual environment:**
```powershell
cd c:\Projects\GolfSwingFusion
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

2. **Install dependencies:**
```powershell
pip install -r requirements.txt
```

## Running the Application

### Mock Mode (No Hardware Required)
Perfect for testing the UI and data flow without physical devices:

```powershell
python -m app.main --mock
```

### With Actual Hardware

**OptiShot 2 Only:**
```powershell
python -m app.main --optishot-only
```

**IMU Sensor Only:**
```powershell
python -m app.main --imu-only
```

**Both Devices:**
```powershell
python -m app.main
```

### Debug Mode
Enable detailed logging:

```powershell
python -m app.main --mock --debug
```

## Hardware Setup

### ICM-20948 IMU Sensor (ESP32)

1. **Flash ESP32 Firmware:**
   - The firmware from GolfSwingAnalyzer project should be flashed to your ESP32
   - Located in the cloned `GolfSwingAnalyzer/` directory
   - Uses PlatformIO to build and upload

2. **Connect:**
   - USB cable from ESP32 to PC
   - Or configure BLE (Bluetooth Low Energy) connection
   - The application will auto-detect the COM port

3. **Mount Sensor:**
   - Attach IMU sensor to club head
   - Run calibration wizard on first use

### OptiShot 2 Launch Monitor

1. **Connect via USB:**
   - Plug OptiShot 2 into PC USB port
   - Windows should recognize as HID device (VID: 0547, PID: 3294)

2. **Driver Installation:**
   - Usually no special drivers needed on Windows 11
   - The app uses hidapi to communicate directly

## Using the Application

### 1. Start a Session
- Click "Start Session" to begin a new practice session
- Give it a name or use the default timestamp-based name

### 2. Capture Data

**IMU Swing Capture:**
- Click "Capture Swing (IMU)" button
- Take your swing within 3 seconds
- Data is automatically saved to the session

**OptiShot Shot Capture:**
- OptiShot continuously monitors for shots
- Just hit the ball - it auto-detects and records
- No button press needed

**Mock Mode:**
- Use "Generate Mock Swing" and "Generate Mock Shot" buttons
- Or wait for auto-generation every 5 seconds

### 3. View Data

**Session Tab:**
- Overall session statistics
- Combined metrics from both data sources
- Add notes about your practice

**Swings (IMU) Tab:**
- List of all captured swings
- Sample counts and durations
- Select a swing to visualize

**Shots (OptiShot) Tab:**
- List of all captured shots
- Ball speed, club speed, face angle, path
- Estimated carry distances

**Visualization Tab:**
- 3D club path from IMU data
- Shot dispersion plot from OptiShot
- (Coming soon: Combined overlays)

**Analysis Tab:**
- Correlation between swing mechanics and shot outcomes
- Coaching insights
- Consistency metrics

### 4. End Session
- Click "End Session" when done
- Data is preserved (database implementation coming)
- Export to CSV option (coming soon)

## Project Integration

This project combines:

### From GolfSwingAnalyzer:
- ICM-20948 sensor communication
- Quaternion data processing
- 3D swing path visualization
- Sensor calibration algorithms
- Speed and face direction tracking

### From RangeLens:
- OptiShot 2 HID communication
- Shot data parsing and validation
- Dispersion analytics
- Session management
- PyQt6 UI framework

### New Integration Features:
- Unified data model for swings and shots
- Synchronized capture from both sources
- Correlation analysis between IMU and OptiShot
- Combined visualizations
- Comprehensive coaching insights

## Troubleshooting

### IMU Sensor Not Detected
- Check USB cable connection
- Verify ESP32 is powered and firmware is flashed
- Try different USB port
- Check Windows Device Manager for COM port
- See `GolfSwingAnalyzer/TROUBLESHOOTING_SERIAL.md` for more help

### OptiShot Not Detected
- Ensure OptiShot is powered on (LED lights visible)
- Check USB connection
- Verify no other OptiShot software is running
- Install hidapi: `pip install hidapi`
- Check Device Manager for HID-compliant device

### Application Won't Start
- Verify Python 3.11+ is installed: `python --version`
- Activate virtual environment
- Reinstall dependencies: `pip install -r requirements.txt`
- Run with --debug flag to see detailed errors

### Mock Mode Issues
- Mock mode should always work (no hardware needed)
- If errors persist, check Python installation
- Verify all dependencies installed correctly

## Next Steps

The basic framework is in place. Here are the next features to implement:

1. **Visualization Enhancement:**
   - Integrate matplotlib 3D plots from GolfSwingAnalyzer
   - Add dispersion plots from RangeLens
   - Create combined overlay views

2. **Analysis Engine:**
   - Implement swing analyzer from quaternion data
   - Calculate club head speed, face angles
   - Correlate IMU metrics with OptiShot outcomes

3. **Data Persistence:**
   - SQLite database for sessions
   - CSV export functionality
   - Load previous sessions

4. **Calibration UI:**
   - Port calibration wizard from GolfSwingAnalyzer
   - Interactive calibration dialog

5. **Advanced Features:**
   - Video synchronization
   - Coaching insights engine
   - Progress tracking over time
   - Cloud backup

## Development

To continue development:

1. Review the cloned source projects:
   - `GolfSwingAnalyzer/` - IMU processing and visualization
   - `rangelens/` - OptiShot interface and analytics

2. Port additional functionality as needed

3. Test with both hardware and mock mode

4. Extend the analysis capabilities

## License

Combined from:
- GolfSwingAnalyzer (https://github.com/SteveFlad/GolfSwingAnalyzer)
- RangeLens (https://github.com/SteveFlad/rangelens)
