# Development Roadmap

## Phase 1: Core Integration (Current)
- [x] Project structure setup
- [x] Domain models (SwingData, ShotData, SessionData)
- [x] Device manager framework
- [x] IMU capture interface
- [x] OptiShot reader interface
- [x] Main window UI with PyQt6
- [x] Mock mode for testing
- [ ] Basic error handling and logging

## Phase 2: Visualization
- [ ] Port 3D swing visualizer from GolfSwingAnalyzer
  - [ ] Integrate matplotlib canvas into PyQt6
  - [ ] Club path 3D plotting
  - [ ] Speed profile graphs
  - [ ] Face direction visualization
- [ ] Port dispersion plot from RangeLens
  - [ ] Top-down view of shot patterns
  - [ ] Scatter plot with statistics
  - [ ] Heat map overlay
- [ ] Combined view
  - [ ] Overlay swing path with shot outcome
  - [ ] Side-by-side comparison
  - [ ] Synchronized playback

## Phase 3: Analysis Engine
- [ ] Swing analysis from quaternion data
  - [ ] Port quaternion math from visualizer.py
  - [ ] Calculate club head speed
  - [ ] Detect impact point
  - [ ] Extract face angles
  - [ ] Compute swing metrics
- [ ] Shot analysis
  - [ ] Dispersion calculation
  - [ ] Consistency metrics
  - [ ] Tendency detection (slice/hook)
- [ ] Correlation analysis
  - [ ] Match swings with shots by timestamp
  - [ ] Compare IMU speed vs OptiShot speed
  - [ ] Relate swing path to ball flight
  - [ ] Validate measurements

## Phase 4: Data Persistence
- [ ] SQLite database implementation
  - [ ] Schema design
  - [ ] Session CRUD operations
  - [ ] Swing/shot storage
  - [ ] Query interface
- [ ] Export functionality
  - [ ] CSV export for swings
  - [ ] CSV export for shots
  - [ ] Combined session report
  - [ ] PDF summary (optional)
- [ ] Load previous sessions
  - [ ] Session browser
  - [ ] Replay and analyze
  - [ ] Compare sessions

## Phase 5: Calibration
- [ ] Port calibration wizard from GolfSwingAnalyzer
  - [ ] Multi-position calibration UI
  - [ ] Calibration data storage
  - [ ] Apply calibration to swing data
  - [ ] Validation checks
- [ ] OptiShot calibration (if needed)
  - [ ] Scaling factor adjustment
  - [ ] Club-specific profiles

## Phase 6: Advanced Features
- [ ] Coaching insights
  - [ ] Rules-based recommendations
  - [ ] Common swing faults detection
  - [ ] Improvement suggestions
- [ ] Progress tracking
  - [ ] Historical trends
  - [ ] Goal setting
  - [ ] Achievement tracking
- [ ] Club library
  - [ ] Multiple club profiles
  - [ ] Club-specific metrics
  - [ ] Bag analysis
- [ ] Practice modes
  - [ ] Target practice
  - [ ] Consistency drills
  - [ ] Distance control

## Phase 7: Polish & Distribution
- [ ] Error handling improvements
- [ ] User preferences/settings
- [ ] Help documentation
- [ ] Keyboard shortcuts
- [ ] Dark mode theme
- [ ] Build installer (PyInstaller)
- [ ] Unit tests
- [ ] Integration tests
- [ ] User guide/tutorial
- [ ] Release v1.0

## Future Ideas
- Video integration (sync video with sensor data)
- Cloud storage and sharing
- Mobile companion app
- Multi-user support
- Tournament mode
- Integration with golf simulators
- Machine learning for swing analysis
- Social features (compare with friends)

## Technical Debt
- Improve error handling in device communication
- Add retry logic for device connections
- Implement proper thread cleanup
- Add configuration file support
- Optimize data processing for real-time display
- Add unit tests for domain models
- Add integration tests for device interfaces
- Document API for extensibility
