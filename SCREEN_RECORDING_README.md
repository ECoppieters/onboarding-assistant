# Screen Recording System with UI Element Capture

A modular screen recording system that captures UI elements using Mac's Accessibility API and exports them as structured JSON data.

## 🚀 Features

- **Screen Recording**: Start and stop screen recording with simple button controls
- **UI Element Capture**: Automatically captures all UI elements during recording
- **Mac Accessibility API**: Uses native Mac accessibility APIs for accurate element detection
- **JSON Export**: Exports captured data as structured JSON with metadata
- **Modular Architecture**: Extensible design for future API integrations
- **Web Interface**: User-friendly web interface integrated with Flask application
- **File Management**: Download and manage recording files
- **Real-time Status**: Live recording status and element count

## 🏗️ Architecture

The system is built with a modular architecture that allows for easy extension:

```
src/
├── services/
│   ├── recording_service.py      # Core recording functionality
│   └── extension_manager.py      # Extension system for future APIs
├── routes/
│   └── recording_routes.py       # Flask routes for web interface
├── config/
│   └── recording_config.py       # Configuration management
└── extensions/                   # Custom extensions (future)
```

### Core Components

1. **UIElement**: Represents captured UI elements with metadata
2. **AccessibilityAPI**: Abstract base class for accessibility APIs
3. **MacAccessibilityAPI**: Mac-specific implementation
4. **ScreenRecorder**: Main recording controller
5. **RecordingService**: Service layer for Flask integration
6. **ExtensionManager**: Manages extensions and provides unified interface

## 🛠️ Installation

### Prerequisites

- macOS (for Mac Accessibility API)
- Python 3.8+
- Flask application (already set up)

### Dependencies

The system requires additional dependencies for Mac Accessibility API:

```bash
pip install pyobjc-framework-Quartz
pip install pyobjc-framework-ApplicationServices
pip install pyobjc-framework-Cocoa
pip install pyobjc-framework-CoreFoundation
pip install pyobjc-framework-CoreGraphics
pip install pyobjc-framework-HIServices
```

Or install all at once:

```bash
pip install -r requirements.txt
```

### Permissions

**Important**: The application requires accessibility permissions on macOS:

1. Go to **System Preferences** > **Security & Privacy** > **Privacy**
2. Select **Accessibility** from the left sidebar
3. Click the lock icon and enter your password
4. Add your terminal application (Terminal.app) or Python interpreter
5. Restart the application

## 🎯 Usage

### Web Interface

1. **Start the Flask application**:
   ```bash
   python app.py
   ```

2. **Navigate to Screen Recording**:
   - Login to the application
   - Click "Screen Recording" in the navigation menu

3. **Start Recording**:
   - Click "Start Recording" button
   - The system will begin capturing UI elements
   - Recording status will show duration and element count

4. **Stop Recording**:
   - Click "Stop Recording" button
   - Recording will stop and data will be prepared for export

5. **Export Recording**:
   - Enter a filename (without .json extension)
   - Click "Export to JSON"
   - File will be saved in the `recordings/` directory

6. **Download Files**:
   - View all recording files in the interface
   - Click "Download" to download JSON files

### Programmatic Usage

```python
from src.services.recording_service import RecordingService

# Initialize service
service = RecordingService()

# Start recording
result = service.start_recording()
print(result['message'])

# Stop recording
result = service.stop_recording()
print(result['message'])

# Export to JSON
result = service.export_recording('my_recording')
print(f"Exported to: {result['filepath']}")
```

## 📁 Output Format

The system exports JSON files with the following structure:

```json
{
  "metadata": {
    "recording_start": "2024-01-15T10:30:00.000Z",
    "recording_end": "2024-01-15T10:35:00.000Z",
    "duration_seconds": 300.0,
    "total_elements": 150,
    "export_timestamp": "2024-01-15T10:35:30.000Z"
  },
  "ui_elements": [
    {
      "element_id": "element_12345",
      "type": "button",
      "title": "Submit",
      "role": "button",
      "position": {"x": 100, "y": 200},
      "size": {"width": 80, "height": 30},
      "attributes": {
        "enabled": true,
        "focused": false,
        "value": "Submit"
      },
      "timestamp": "2024-01-15T10:30:15.000Z",
      "hierarchy_level": 2,
      "parent_id": "parent_element_123"
    }
  ]
}
```

### UI Element Properties

- **element_id**: Unique identifier for the element
- **type**: Element type (button, text, window, etc.)
- **title**: Element title or text content
- **role**: Accessibility role
- **position**: X,Y coordinates
- **size**: Width and height
- **attributes**: Additional properties (enabled, focused, value, etc.)
- **timestamp**: When the element was captured
- **hierarchy_level**: Depth in the UI hierarchy
- **parent_id**: ID of parent element

## 🔧 Configuration

The system can be configured through environment variables or the configuration file:

### Environment Variables

```bash
# Recording settings
export RECORDING_CAPTURE_INTERVAL=0.5
export RECORDING_MAX_DURATION=3600
export RECORDING_OUTPUT_DIR=recordings

# API settings
export MAC_API_ENABLED=true
export WINDOWS_API_ENABLED=false
export LINUX_API_ENABLED=false
export OCR_ENABLED=false
```

### Configuration File

Create `src/config/recording_config.py` to customize settings:

```python
from src.config.recording_config import recording_config

# Set capture interval
recording_config.set('recording.capture_interval', 1.0)

# Enable/disable features
recording_config.set('accessibility.mac_api_enabled', True)
recording_config.set('ui_elements.capture_hierarchy', True)
```

## 🧪 Testing

Run the comprehensive test suite:

```bash
# Run all tests
python tests/test_recording_system.py

# Run specific test class
python -m unittest tests.test_recording_system.TestScreenRecorder

# Run with verbose output
python -m unittest tests.test_recording_system -v
```

### Test Coverage

The test suite covers:
- UIElement creation and serialization
- Mac Accessibility API integration
- Screen recording functionality
- JSON export and import
- Extension system
- Configuration management
- Integration workflows

## 🔌 Extensions

The system supports extensions for future API integrations:

### Creating Custom Extensions

1. **Create extension file** in `src/extensions/`:

```python
from src.services.extension_manager import RecordingExtension

class CustomAPI(RecordingExtension):
    def get_name(self):
        return "Custom API"
    
    def get_version(self):
        return "1.0.0"
    
    def is_available(self):
        # Check if your API is available
        return True
    
    def initialize(self):
        # Initialize your API
        return True
    
    def capture_ui_elements(self):
        # Capture UI elements using your API
        return []
    
    def get_capabilities(self):
        return ["ui_element_capture", "custom_feature"]
```

2. **Register the extension**:

```python
from src.services.extension_manager import extension_registry

extension_registry.register_extension(
    "Custom API",
    "1.0.0",
    dependencies=["custom_library"],
    capabilities=["ui_element_capture"],
    description="Custom API for UI element capture"
)
```

### Built-in Extensions

The system includes placeholders for:
- **Windows Accessibility API**: For Windows systems
- **Linux Accessibility API**: For Linux systems  
- **OCR-Based Capture**: For computer vision-based capture

## 🚀 Future Enhancements

### Planned Features

1. **Multi-Platform Support**:
   - Windows Accessibility API integration
   - Linux AT-SPI support
   - Cross-platform compatibility

2. **Advanced Capture**:
   - OCR-based text recognition
   - Image analysis and layout detection
   - Machine learning for element classification

3. **Export Formats**:
   - XML export
   - CSV export
   - Custom format plugins

4. **Real-time Features**:
   - Live element highlighting
   - Real-time element tracking
   - Interactive element selection

5. **Analytics**:
   - Usage statistics
   - Performance metrics
   - Element interaction analysis

### Extension Points

The modular architecture provides extension points for:
- **Accessibility APIs**: Add support for new platforms
- **Capture Methods**: Implement alternative capture techniques
- **Export Formats**: Add new output formats
- **Analysis Tools**: Add element analysis capabilities
- **Integration**: Connect with external tools and services

## 🐛 Troubleshooting

### Common Issues

1. **Permission Denied**:
   - Ensure accessibility permissions are granted
   - Restart the application after granting permissions

2. **Import Errors**:
   - Install required dependencies: `pip install -r requirements.txt`
   - Check Python version compatibility

3. **Recording Not Starting**:
   - Verify accessibility permissions
   - Check system requirements
   - Review error logs

4. **Empty JSON Export**:
   - Ensure recording was active for sufficient time
   - Check if UI elements were actually captured
   - Verify accessibility API is working

### Debug Mode

Enable debug logging:

```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

### Error Handling

The system includes comprehensive error handling:
- Graceful degradation when APIs are unavailable
- Detailed error messages for troubleshooting
- Automatic fallback mechanisms
- User-friendly error reporting

## 📄 License

This screen recording system is part of the Onboarding Assistant project and follows the same MIT License.

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Implement your changes
4. Add tests for new functionality
5. Submit a pull request

## 📞 Support

For issues and questions:
1. Check the troubleshooting section
2. Review the test suite for examples
3. Create an issue with detailed information
4. Include system information and error logs

---

**Happy Recording! 🎥**
