# MiniMirror

A cross-platform screen mirroring tool that allows you to select any area of your screen and continuously mirror it in a resizable window.

## Features

- **Area Selection**: Click and drag to select any rectangular area of your screen
- **Real-time Mirroring**: 30 FPS continuous mirroring of the selected area
- **Resizable Output**: Dynamic resizing from 100px to 800px width
- **Multi-monitor Support**: Works across multiple monitors
- **Cross-platform**: Runs on macOS and Windows

## Installation

### Prerequisites
- Python 3.7 or higher
- pip package manager

### Quick Setup
1. Clone or download this project
2. Run the setup script:
   ```bash
   python3 setup.py
   ```

### Manual Installation
1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
2. Run the application:
   ```bash
   python3 minimirror.py
   ```

## Usage

1. **Launch the application**
2. **Select Monitor** (optional): Choose "All Monitors" or a specific monitor
3. **Click "Select Area"**: The screen will darken with a crosshair cursor
4. **Click and drag** to select the area you want to mirror
5. **Press ESC** to cancel selection or **release mouse** to confirm
6. **Adjust size** using the slider to resize the mirrored window
7. **Click "Stop"** to stop mirroring

## System Requirements

- **macOS**: 10.12 or later
- **Windows**: Windows 7 or later
- **RAM**: 100MB minimum
- **CPU**: Any modern processor

## Keyboard Shortcuts

- **ESC**: Cancel area selection
- **Window Close**: Stop mirroring and exit application

## Technical Details

- Built with Python and Tkinter for the GUI
- Uses `mss` library for fast screen capture
- PIL/Pillow for image processing
- Multi-threaded for smooth performance

## Troubleshooting

### Permission Issues (macOS)
If you get screen recording permission errors:
1. Go to System Preferences > Security & Privacy > Privacy
2. Select "Screen Recording" from the left panel
3. Add Terminal or your Python executable to the allowed apps

### Performance Issues
- Lower the mirror size for better performance
- Close other resource-intensive applications
- Ensure adequate RAM is available

## License

This project is open source. Feel free to modify and distribute.