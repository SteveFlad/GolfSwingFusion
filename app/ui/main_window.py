"""
Main Application Window
"""

import logging
from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QPushButton, 
    QLabel, QTabWidget, QTextEdit, QTableWidget, QTableWidgetItem,
    QMessageBox, QStatusBar, QGroupBox, QComboBox
)
from PyQt6.QtCore import QTimer, Qt
from PyQt6.QtGui import QAction

from app.config import APP_NAME, APP_VERSION
from app.device.device_manager import DeviceManager
from app.domain.session import SessionData
from app.domain.swing_data import SwingData
from app.domain.shot_data import ShotData


class MainWindow(QMainWindow):
    """Main application window for GolfSwingFusion."""
    
    def __init__(self, mock_mode: bool = False, enable_imu: bool = True, 
                 enable_optishot: bool = True):
        """
        Initialize main window.
        
        Args:
            mock_mode: Run in mock mode (no hardware)
            enable_imu: Enable IMU sensor
            enable_optishot: Enable OptiShot device
        """
        super().__init__()
        self.logger = logging.getLogger(__name__)
        
        self.mock_mode = mock_mode
        self.enable_imu = enable_imu
        self.enable_optishot = enable_optishot
        
        # Initialize components
        self.device_manager = DeviceManager(mock_mode, enable_imu, enable_optishot)
        self.current_session: SessionData = SessionData()
        
        # Setup UI
        self.setWindowTitle(f"{APP_NAME} {APP_VERSION}")
        self.resize(1200, 800)
        self._setup_ui()
        self._setup_menu()
        self._setup_status_bar()
        
        # Connect device signals
        self._connect_signals()
        
        # Initialize devices
        self._initialize_devices()
        
        # Setup timers for mock mode
        if mock_mode:
            self._setup_mock_timers()
    
    def _setup_ui(self) -> None:
        """Setup user interface."""
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        layout = QVBoxLayout(central_widget)
        
        # Top control bar
        control_bar = self._create_control_bar()
        layout.addWidget(control_bar)
        
        # Device status area
        status_area = self._create_status_area()
        layout.addWidget(status_area)
        
        # Main tabbed content area
        self.tab_widget = QTabWidget()
        
        # Session tab
        self.session_tab = self._create_session_tab()
        self.tab_widget.addTab(self.session_tab, "Session")
        
        # Swings tab
        self.swings_tab = self._create_swings_tab()
        self.tab_widget.addTab(self.swings_tab, "Swings (IMU)")
        
        # Shots tab
        self.shots_tab = self._create_shots_tab()
        self.tab_widget.addTab(self.shots_tab, "Shots (OptiShot)")
        
        # Visualization tab
        self.viz_tab = self._create_visualization_tab()
        self.tab_widget.addTab(self.viz_tab, "Visualization")
        
        # Analysis tab
        self.analysis_tab = self._create_analysis_tab()
        self.tab_widget.addTab(self.analysis_tab, "Analysis")
        
        layout.addWidget(self.tab_widget)
    
    def _create_control_bar(self) -> QWidget:
        """Create control button bar."""
        widget = QWidget()
        layout = QHBoxLayout(widget)
        
        # Session controls
        self.start_session_btn = QPushButton("Start Session")
        self.start_session_btn.clicked.connect(self._start_session)
        layout.addWidget(self.start_session_btn)
        
        self.end_session_btn = QPushButton("End Session")
        self.end_session_btn.clicked.connect(self._end_session)
        self.end_session_btn.setEnabled(False)
        layout.addWidget(self.end_session_btn)
        
        layout.addSpacing(20)
        
        # Capture controls
        self.capture_swing_btn = QPushButton("Capture Swing (IMU)")
        self.capture_swing_btn.clicked.connect(self._capture_swing)
        self.capture_swing_btn.setEnabled(False)
        layout.addWidget(self.capture_swing_btn)
        
        # Mock mode test buttons
        if self.mock_mode:
            self.mock_swing_btn = QPushButton("Generate Mock Swing")
            self.mock_swing_btn.clicked.connect(self._generate_mock_swing)
            layout.addWidget(self.mock_swing_btn)
            
            self.mock_shot_btn = QPushButton("Generate Mock Shot")
            self.mock_shot_btn.clicked.connect(self._generate_mock_shot)
            layout.addWidget(self.mock_shot_btn)
        
        layout.addStretch()
        
        return widget
    
    def _create_status_area(self) -> QWidget:
        """Create device status display area."""
        group = QGroupBox("Device Status")
        layout = QHBoxLayout(group)
        
        # IMU status
        self.imu_status_label = QLabel("●")
        self.imu_status_label.setStyleSheet("font-size: 20px; color: gray;")
        layout.addWidget(self.imu_status_label)
        layout.addWidget(QLabel("IMU Sensor"))
        
        layout.addSpacing(20)
        
        # OptiShot status
        self.optishot_status_label = QLabel("●")
        self.optishot_status_label.setStyleSheet("font-size: 20px; color: gray;")
        layout.addWidget(self.optishot_status_label)
        layout.addWidget(QLabel("OptiShot 2"))
        
        layout.addSpacing(20)
        
        # Mode indicator
        mode_text = "MOCK MODE" if self.mock_mode else "DEVICE MODE"
        self.mode_label = QLabel(mode_text)
        self.mode_label.setStyleSheet("font-weight: bold;")
        layout.addWidget(self.mode_label)
        
        layout.addStretch()
        
        return group
    
    def _create_session_tab(self) -> QWidget:
        """Create session information tab."""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        
        # Session info
        info_layout = QHBoxLayout()
        info_layout.addWidget(QLabel("Session:"))
        self.session_name_label = QLabel("No active session")
        info_layout.addWidget(self.session_name_label)
        info_layout.addStretch()
        layout.addLayout(info_layout)
        
        # Statistics
        stats_group = QGroupBox("Session Statistics")
        stats_layout = QVBoxLayout(stats_group)
        
        self.session_stats_text = QTextEdit()
        self.session_stats_text.setReadOnly(True)
        self.session_stats_text.setMaximumHeight(200)
        stats_layout.addWidget(self.session_stats_text)
        
        layout.addWidget(stats_group)
        
        # Notes
        notes_group = QGroupBox("Session Notes")
        notes_layout = QVBoxLayout(notes_group)
        
        self.session_notes_text = QTextEdit()
        self.session_notes_text.setPlaceholderText("Enter session notes here...")
        notes_layout.addWidget(self.session_notes_text)
        
        layout.addWidget(notes_group)
        
        return widget
    
    def _create_swings_tab(self) -> QWidget:
        """Create swings list tab (IMU data)."""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        
        self.swings_table = QTableWidget()
        self.swings_table.setColumnCount(6)
        self.swings_table.setHorizontalHeaderLabels([
            "ID", "Time", "Samples", "Duration (ms)", "Max Speed (mph)", "Status"
        ])
        layout.addWidget(self.swings_table)
        
        return widget
    
    def _create_shots_tab(self) -> QWidget:
        """Create shots list tab (OptiShot data)."""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        
        self.shots_table = QTableWidget()
        self.shots_table.setColumnCount(7)
        self.shots_table.setHorizontalHeaderLabels([
            "ID", "Time", "Ball Speed", "Club Speed", "Face Angle", "Path", "Carry"
        ])
        layout.addWidget(self.shots_table)
        
        return widget
    
    def _create_visualization_tab(self) -> QWidget:
        """Create visualization tab."""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        
        info_label = QLabel("3D visualization and dispersion plots will appear here.")
        info_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(info_label)
        
        # TODO: Add matplotlib canvas for 3D swing path and dispersion plot
        
        return widget
    
    def _create_analysis_tab(self) -> QWidget:
        """Create analysis tab."""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        
        self.analysis_text = QTextEdit()
        self.analysis_text.setReadOnly(True)
        self.analysis_text.setPlaceholderText("Analysis results will appear here...")
        layout.addWidget(self.analysis_text)
        
        return widget
    
    def _setup_menu(self) -> None:
        """Setup menu bar."""
        menubar = self.menuBar()
        
        # File menu
        file_menu = menubar.addMenu("&File")
        
        new_session_action = QAction("&New Session", self)
        new_session_action.triggered.connect(self._start_session)
        file_menu.addAction(new_session_action)
        
        file_menu.addSeparator()
        
        exit_action = QAction("E&xit", self)
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)
        
        # Device menu
        device_menu = menubar.addMenu("&Device")
        
        reconnect_action = QAction("&Reconnect Devices", self)
        reconnect_action.triggered.connect(self._initialize_devices)
        device_menu.addAction(reconnect_action)
        
        # Help menu
        help_menu = menubar.addMenu("&Help")
        
        about_action = QAction("&About", self)
        about_action.triggered.connect(self._show_about)
        help_menu.addAction(about_action)
    
    def _setup_status_bar(self) -> None:
        """Setup status bar."""
        self.statusBar().showMessage("Ready")
    
    def _connect_signals(self) -> None:
        """Connect device manager signals."""
        self.device_manager.swing_captured.connect(self._on_swing_captured)
        self.device_manager.shot_captured.connect(self._on_shot_captured)
        self.device_manager.imu_connected.connect(self._on_imu_connected)
        self.device_manager.optishot_connected.connect(self._on_optishot_connected)
        self.device_manager.error_occurred.connect(self._on_device_error)
    
    def _initialize_devices(self) -> None:
        """Initialize all devices."""
        self.statusBar().showMessage("Initializing devices...")
        
        success = self.device_manager.initialize()
        
        if success:
            self.statusBar().showMessage("Devices initialized", 3000)
        else:
            self.statusBar().showMessage("No devices connected", 3000)
            if not self.mock_mode:
                QMessageBox.warning(
                    self,
                    "Device Connection",
                    "No devices found. Check connections or use --mock mode."
                )
    
    def _setup_mock_timers(self) -> None:
        """Setup timers for mock data generation."""
        # Auto-generate mock data periodically in mock mode
        self.mock_timer = QTimer()
        self.mock_timer.timeout.connect(self._auto_generate_mock_data)
        self.mock_timer.start(5000)  # Every 5 seconds
    
    def _auto_generate_mock_data(self) -> None:
        """Auto-generate mock data (when session is active)."""
        if self.current_session.is_active:
            import random
            if random.random() < 0.5:
                self._generate_mock_swing()
            else:
                self._generate_mock_shot()
    
    def _start_session(self) -> None:
        """Start a new practice session."""
        self.current_session = SessionData()
        self.session_name_label.setText(self.current_session.session_name)
        
        self.start_session_btn.setEnabled(False)
        self.end_session_btn.setEnabled(True)
        self.capture_swing_btn.setEnabled(True)
        
        self.statusBar().showMessage("Session started", 3000)
        self.logger.info(f"Started session: {self.current_session.session_name}")
    
    def _end_session(self) -> None:
        """End the current session."""
        self.current_session.end_session()
        
        self.start_session_btn.setEnabled(True)
        self.end_session_btn.setEnabled(False)
        self.capture_swing_btn.setEnabled(False)
        
        self._update_session_stats()
        
        self.statusBar().showMessage("Session ended", 3000)
        self.logger.info(f"Ended session: {self.current_session.session_name}")
    
    def _capture_swing(self) -> None:
        """Trigger IMU swing capture."""
        if self.device_manager.is_imu_connected:
            # Trigger 3-second capture
            if self.device_manager.imu_capture:
                self.device_manager.imu_capture.trigger_swing_capture(3.0)
                self.statusBar().showMessage("Capturing swing...", 3000)
        else:
            QMessageBox.warning(self, "IMU Not Connected", "IMU sensor is not connected.")
    
    def _generate_mock_swing(self) -> None:
        """Generate mock swing data."""
        swing = self.device_manager.generate_mock_swing()
        self._on_swing_captured(swing)
    
    def _generate_mock_shot(self) -> None:
        """Generate mock shot data."""
        shot = self.device_manager.generate_mock_shot()
        self._on_shot_captured(shot)
    
    def _on_swing_captured(self, swing: SwingData) -> None:
        """Handle captured swing data."""
        self.current_session.add_swing(swing)
        self._add_swing_to_table(swing)
        self._update_session_stats()
        
        self.statusBar().showMessage(
            f"Swing captured: {swing.sample_count} samples", 3000
        )
        self.logger.info(f"Swing added to session: {swing.sample_count} samples")
    
    def _on_shot_captured(self, shot: ShotData) -> None:
        """Handle captured shot data."""
        self.current_session.add_shot(shot)
        self._add_shot_to_table(shot)
        self._update_session_stats()
        
        self.statusBar().showMessage(
            f"Shot captured: {shot.ball_speed_mph:.1f} mph", 3000
        )
        self.logger.info(f"Shot added to session: {shot.ball_speed_mph:.1f} mph")
    
    def _on_imu_connected(self, connected: bool) -> None:
        """Handle IMU connection status change."""
        color = "green" if connected else "gray"
        self.imu_status_label.setStyleSheet(f"font-size: 20px; color: {color};")
    
    def _on_optishot_connected(self, connected: bool) -> None:
        """Handle OptiShot connection status change."""
        color = "green" if connected else "gray"
        self.optishot_status_label.setStyleSheet(f"font-size: 20px; color: {color};")
    
    def _on_device_error(self, error_msg: str) -> None:
        """Handle device error."""
        self.statusBar().showMessage(f"Error: {error_msg}", 5000)
        self.logger.error(f"Device error: {error_msg}")
    
    def _add_swing_to_table(self, swing: SwingData) -> None:
        """Add swing to the swings table."""
        row = self.swings_table.rowCount()
        self.swings_table.insertRow(row)
        
        self.swings_table.setItem(row, 0, QTableWidgetItem(str(row + 1)))
        self.swings_table.setItem(row, 1, QTableWidgetItem(
            swing.captured_at.strftime("%H:%M:%S")
        ))
        self.swings_table.setItem(row, 2, QTableWidgetItem(str(swing.sample_count)))
        self.swings_table.setItem(row, 3, QTableWidgetItem(f"{swing.duration_ms:.0f}"))
        self.swings_table.setItem(row, 4, QTableWidgetItem("N/A"))  # Need analysis
        self.swings_table.setItem(row, 5, QTableWidgetItem("Captured"))
    
    def _add_shot_to_table(self, shot: ShotData) -> None:
        """Add shot to the shots table."""
        row = self.shots_table.rowCount()
        self.shots_table.insertRow(row)
        
        self.shots_table.setItem(row, 0, QTableWidgetItem(str(row + 1)))
        self.shots_table.setItem(row, 1, QTableWidgetItem(
            shot.captured_at.strftime("%H:%M:%S")
        ))
        self.shots_table.setItem(row, 2, QTableWidgetItem(f"{shot.ball_speed_mph:.1f}"))
        self.shots_table.setItem(row, 3, QTableWidgetItem(f"{shot.club_speed_mph:.1f}"))
        self.shots_table.setItem(row, 4, QTableWidgetItem(f"{shot.face_angle_deg:.1f}"))
        self.shots_table.setItem(row, 5, QTableWidgetItem(f"{shot.club_path_deg:.1f}"))
        self.shots_table.setItem(row, 6, QTableWidgetItem(f"{shot.estimated_carry_yards:.0f}"))
    
    def _update_session_stats(self) -> None:
        """Update session statistics display."""
        stats = []
        stats.append(f"Session: {self.current_session.session_name}")
        stats.append(f"Duration: {self.current_session.duration_minutes:.1f} minutes")
        stats.append(f"Swings (IMU): {self.current_session.swing_count}")
        stats.append(f"Shots (OptiShot): {self.current_session.shot_count}")
        stats.append("")
        
        # Swing stats
        swing_summary = self.current_session.get_swing_metrics_summary()
        if swing_summary:
            stats.append("IMU Swing Metrics:")
            stats.append(f"  Average Speed: {swing_summary.get('avg_speed_mph', 0):.1f} mph")
            stats.append(f"  Max Speed: {swing_summary.get('max_speed_mph', 0):.1f} mph")
            stats.append("")
        
        # Shot stats
        shot_summary = self.current_session.get_shot_metrics_summary()
        if shot_summary:
            stats.append("OptiShot Shot Metrics:")
            stats.append(f"  Avg Ball Speed: {shot_summary.get('avg_ball_speed_mph', 0):.1f} mph")
            stats.append(f"  Avg Club Speed: {shot_summary.get('avg_club_speed_mph', 0):.1f} mph")
            stats.append(f"  Avg Carry: {shot_summary.get('avg_carry_yards', 0):.0f} yards")
        
        self.session_stats_text.setText("\n".join(stats))
    
    def _show_about(self) -> None:
        """Show about dialog."""
        QMessageBox.about(
            self,
            f"About {APP_NAME}",
            f"{APP_NAME} {APP_VERSION}\n\n"
            "Combines ICM-20948 IMU sensor data with OptiShot 2 launch monitor "
            "data for comprehensive golf swing analysis.\n\n"
            "Features:\n"
            "• 3D club path visualization\n"
            "• Shot dispersion analysis\n"
            "• Swing metrics and coaching insights\n"
            "• Session management and data export"
        )
    
    def closeEvent(self, event) -> None:
        """Handle window close event."""
        # Disconnect devices
        self.device_manager.disconnect_all()
        
        # End active session
        if self.current_session.is_active:
            self.current_session.end_session()
        
        event.accept()
