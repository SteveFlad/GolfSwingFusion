"""
GolfSwingFusion - Main Application Entry Point
Combines ICM-20948 IMU sensor data with OptiShot 2 launch monitor data
"""

import argparse
import logging
import sys

from PyQt6.QtWidgets import QApplication

from app.ui.main_window import MainWindow


def parse_args() -> argparse.Namespace:
    """Parse command line arguments."""
    parser = argparse.ArgumentParser(
        description="GolfSwingFusion - Integrated Golf Swing Analysis"
    )
    parser.add_argument(
        "--mock",
        action="store_true",
        help="Run in mock mode (no hardware required)"
    )
    parser.add_argument(
        "--imu-only",
        action="store_true",
        help="Enable only IMU sensor (ICM-20948)"
    )
    parser.add_argument(
        "--optishot-only",
        action="store_true",
        help="Enable only OptiShot 2"
    )
    parser.add_argument(
        "--debug",
        action="store_true",
        help="Enable debug logging"
    )
    return parser.parse_args()


def setup_logging(debug: bool = False) -> None:
    """Configure application logging."""
    level = logging.DEBUG if debug else logging.INFO
    logging.basicConfig(
        level=level,
        format='[%(asctime)s] %(name)s - %(levelname)s: %(message)s',
        datefmt='%H:%M:%S'
    )


def main() -> int:
    """Main application entry point."""
    args = parse_args()
    setup_logging(args.debug)
    
    logger = logging.getLogger(__name__)
    logger.info("Starting GolfSwingFusion...")
    
    # Determine device modes
    if args.imu_only and args.optishot_only:
        logger.error("Cannot specify both --imu-only and --optishot-only")
        return 1
    
    enable_imu = not args.optishot_only
    enable_optishot = not args.imu_only
    
    if args.mock:
        logger.info("Running in MOCK mode (no hardware)")
        enable_imu = True
        enable_optishot = True
    
    # Create and show main window
    app = QApplication(sys.argv)
    app.setApplicationName("GolfSwingFusion")
    app.setOrganizationName("GolfSwingFusion")
    
    window = MainWindow(
        mock_mode=args.mock,
        enable_imu=enable_imu,
        enable_optishot=enable_optishot
    )
    window.show()
    
    logger.info("Application started successfully")
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
