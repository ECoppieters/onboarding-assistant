"""
Test suite for the screen recording system
"""

import unittest
import os
import json
import tempfile
import shutil
from unittest.mock import Mock, patch, MagicMock
from datetime import datetime

# Add the src directory to the path
import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from services.recording_service import (
    UIElement, MacAccessibilityAPI, ScreenRecorder, RecordingService
)
from services.extension_manager import (
    ExtensionManager, ExtensionRegistry, RecordingExtension
)
from config.recording_config import RecordingConfig

class TestUIElement(unittest.TestCase):
    """Test UIElement class"""
    
    def setUp(self):
        self.element_data = {
            'element_id': 'test_element',
            'type': 'button',
            'title': 'Test Button',
            'role': 'button',
            'position': {'x': 100, 'y': 200},
            'size': {'width': 80, 'height': 30},
            'attributes': {'enabled': True, 'focused': False},
            'timestamp': datetime.now().isoformat(),
            'hierarchy_level': 1,
            'parent_id': 'parent_element'
        }
        self.ui_element = UIElement(self.element_data)
    
    def test_ui_element_creation(self):
        """Test UI element creation"""
        self.assertEqual(self.ui_element.element_type, 'button')
        self.assertEqual(self.ui_element.title, 'Test Button')
        self.assertEqual(self.ui_element.role, 'button')
        self.assertEqual(self.ui_element.position, {'x': 100, 'y': 200})
        self.assertEqual(self.ui_element.size, {'width': 80, 'height': 30})
        self.assertEqual(self.ui_element.attributes, {'enabled': True, 'focused': False})
        self.assertEqual(self.ui_element.hierarchy_level, 1)
        self.assertEqual(self.ui_element.parent_id, 'parent_element')
    
    def test_to_dict(self):
        """Test conversion to dictionary"""
        element_dict = self.ui_element.to_dict()
        self.assertIsInstance(element_dict, dict)
        self.assertEqual(element_dict['element_id'], 'test_element')
        self.assertEqual(element_dict['type'], 'button')
        self.assertEqual(element_dict['title'], 'Test Button')
        self.assertIn('timestamp', element_dict)

class TestMacAccessibilityAPI(unittest.TestCase):
    """Test Mac Accessibility API"""
    
    def setUp(self):
        self.api = MacAccessibilityAPI()
    
    @patch('services.recording_service.Quartz')
    def test_is_available_success(self, mock_quartz):
        """Test successful availability check"""
        mock_quartz.AXUIElementCreateSystemWide.return_value = Mock()
        self.assertTrue(self.api.is_available())
    
    @patch('services.recording_service.Quartz')
    def test_is_available_failure(self, mock_quartz):
        """Test failed availability check"""
        mock_quartz.AXUIElementCreateSystemWide.return_value = None
        self.assertFalse(self.api.is_available())
    
    def test_is_available_import_error(self):
        """Test availability check with import error"""
        with patch.dict('sys.modules', {'Quartz': None}):
            api = MacAccessibilityAPI()
            self.assertFalse(api.is_available())

class TestScreenRecorder(unittest.TestCase):
    """Test ScreenRecorder class"""
    
    def setUp(self):
        self.mock_api = Mock()
        self.mock_api.is_available.return_value = True
        self.mock_api.get_ui_elements.return_value = []
        self.recorder = ScreenRecorder(self.mock_api)
    
    def test_initialization(self):
        """Test recorder initialization"""
        self.assertFalse(self.recorder.is_recording)
        self.assertEqual(len(self.recorder.captured_elements), 0)
        self.assertIsNone(self.recorder.recording_start_time)
        self.assertIsNone(self.recorder.recording_end_time)
    
    def test_start_recording_success(self):
        """Test successful recording start"""
        result = self.recorder.start_recording()
        self.assertTrue(result)
        self.assertTrue(self.recorder.is_recording)
        self.assertIsNotNone(self.recorder.recording_start_time)
    
    def test_start_recording_already_recording(self):
        """Test starting recording when already recording"""
        self.recorder.start_recording()
        result = self.recorder.start_recording()
        self.assertFalse(result)
    
    def test_start_recording_api_unavailable(self):
        """Test starting recording when API is unavailable"""
        self.mock_api.is_available.return_value = False
        with self.assertRaises(RuntimeError):
            self.recorder.start_recording()
    
    def test_stop_recording_success(self):
        """Test successful recording stop"""
        self.recorder.start_recording()
        result = self.recorder.stop_recording()
        self.assertTrue(result)
        self.assertFalse(self.recorder.is_recording)
        self.assertIsNotNone(self.recorder.recording_end_time)
    
    def test_stop_recording_not_recording(self):
        """Test stopping recording when not recording"""
        result = self.recorder.stop_recording()
        self.assertFalse(result)
    
    def test_get_recording_duration(self):
        """Test getting recording duration"""
        self.recorder.start_recording()
        # Simulate some time passing
        import time
        time.sleep(0.1)
        duration = self.recorder.get_recording_duration()
        self.assertIsNotNone(duration)
        self.assertGreater(duration, 0)
    
    def test_export_to_json(self):
        """Test exporting to JSON"""
        # Create temporary directory
        with tempfile.TemporaryDirectory() as temp_dir:
            # Add some test elements
            element_data = {
                'element_id': 'test_element',
                'type': 'button',
                'title': 'Test Button',
                'role': 'button',
                'position': {'x': 100, 'y': 200},
                'size': {'width': 80, 'height': 30},
                'attributes': {'enabled': True},
                'timestamp': datetime.now().isoformat(),
                'hierarchy_level': 0,
                'parent_id': None
            }
            self.recorder.captured_elements = [UIElement(element_data)]
            self.recorder.recording_start_time = datetime.now()
            self.recorder.recording_end_time = datetime.now()
            
            filepath = self.recorder.export_to_json('test_recording', temp_dir)
            
            self.assertTrue(os.path.exists(filepath))
            self.assertTrue(filepath.endswith('.json'))
            
            # Verify JSON content
            with open(filepath, 'r') as f:
                data = json.load(f)
            
            self.assertIn('metadata', data)
            self.assertIn('ui_elements', data)
            self.assertEqual(len(data['ui_elements']), 1)
            self.assertEqual(data['ui_elements'][0]['type'], 'button')
    
    def test_get_recording_status(self):
        """Test getting recording status"""
        status = self.recorder.get_recording_status()
        self.assertIsInstance(status, dict)
        self.assertIn('is_recording', status)
        self.assertIn('elements_captured', status)
        self.assertIn('recording_duration', status)

class TestRecordingService(unittest.TestCase):
    """Test RecordingService class"""
    
    def setUp(self):
        self.service = RecordingService()
    
    @patch('services.recording_service.MacAccessibilityAPI')
    def test_initialization_success(self, mock_api_class):
        """Test successful service initialization"""
        mock_api = Mock()
        mock_api.is_available.return_value = True
        mock_api_class.return_value = mock_api
        
        service = RecordingService()
        self.assertIsNotNone(service.recorder)
    
    @patch('services.recording_service.MacAccessibilityAPI')
    def test_initialization_failure(self, mock_api_class):
        """Test failed service initialization"""
        mock_api = Mock()
        mock_api.is_available.return_value = False
        mock_api_class.return_value = mock_api
        
        with self.assertRaises(RuntimeError):
            RecordingService()
    
    def test_start_recording(self):
        """Test starting recording through service"""
        with patch.object(self.service.recorder, 'start_recording', return_value=True):
            result = self.service.start_recording()
            self.assertTrue(result['success'])
            self.assertIn('Recording started successfully', result['message'])
    
    def test_stop_recording(self):
        """Test stopping recording through service"""
        with patch.object(self.service.recorder, 'stop_recording', return_value=True):
            result = self.service.stop_recording()
            self.assertTrue(result['success'])
            self.assertIn('Recording stopped successfully', result['message'])
    
    def test_export_recording(self):
        """Test exporting recording through service"""
        with patch.object(self.service.recorder, 'export_to_json', return_value='/path/to/file.json'):
            result = self.service.export_recording('test_file')
            self.assertTrue(result['success'])
            self.assertIn('Recording exported to', result['message'])
            self.assertEqual(result['filepath'], '/path/to/file.json')
    
    def test_get_status(self):
        """Test getting status through service"""
        mock_status = {
            'is_recording': False,
            'elements_captured': 0,
            'recording_duration': None
        }
        with patch.object(self.service.recorder, 'get_recording_status', return_value=mock_status):
            result = self.service.get_status()
            self.assertTrue(result['success'])
            self.assertEqual(result['status'], mock_status)

class TestExtensionManager(unittest.TestCase):
    """Test ExtensionManager class"""
    
    def setUp(self):
        self.manager = ExtensionManager()
    
    def test_initialization(self):
        """Test extension manager initialization"""
        self.assertIsInstance(self.manager.extensions, dict)
        self.assertIsNone(self.manager.active_extension)
    
    def test_get_available_extensions(self):
        """Test getting available extensions"""
        extensions = self.manager.get_available_extensions()
        self.assertIsInstance(extensions, list)
        
        for ext in extensions:
            self.assertIn('name', ext)
            self.assertIn('version', ext)
            self.assertIn('capabilities', ext)
            self.assertIn('available', ext)
    
    def test_set_active_extension(self):
        """Test setting active extension"""
        # This will depend on what extensions are available
        extensions = self.manager.get_available_extensions()
        if extensions:
            extension_name = extensions[0]['name']
            result = self.manager.set_active_extension(extension_name)
            # Result depends on whether the extension can be initialized
            self.assertIsInstance(result, bool)
    
    def test_capture_ui_elements_no_active_extension(self):
        """Test capturing UI elements with no active extension"""
        elements = self.manager.capture_ui_elements()
        self.assertEqual(elements, [])

class TestExtensionRegistry(unittest.TestCase):
    """Test ExtensionRegistry class"""
    
    def setUp(self):
        self.registry = ExtensionRegistry()
    
    def test_register_extension(self):
        """Test registering an extension"""
        self.registry.register_extension(
            'Test Extension',
            '1.0.0',
            dependencies=['test_dep'],
            capabilities=['test_capability'],
            description='Test extension'
        )
        
        info = self.registry.get_extension_info('Test Extension')
        self.assertIsNotNone(info)
        self.assertEqual(info['version'], '1.0.0')
        self.assertEqual(info['dependencies'], ['test_dep'])
        self.assertEqual(info['capabilities'], ['test_capability'])
        self.assertEqual(info['description'], 'Test extension')
    
    def test_list_extensions(self):
        """Test listing extensions"""
        self.registry.register_extension('Test Extension', '1.0.0')
        extensions = self.registry.list_extensions()
        
        self.assertEqual(len(extensions), 1)
        self.assertEqual(extensions[0]['name'], 'Test Extension')
    
    def test_check_dependencies(self):
        """Test checking dependencies"""
        self.registry.register_extension(
            'Test Extension',
            '1.0.0',
            dependencies=['os', 'json']  # These should be available
        )
        
        results = self.registry.check_dependencies('Test Extension')
        self.assertIn('os', results)
        self.assertIn('json', results)
        self.assertTrue(results['os'])
        self.assertTrue(results['json'])

class TestRecordingConfig(unittest.TestCase):
    """Test RecordingConfig class"""
    
    def setUp(self):
        self.config = RecordingConfig()
    
    def test_initialization(self):
        """Test configuration initialization"""
        self.assertIsInstance(self.config.config, dict)
        self.assertIn('recording', self.config.config)
        self.assertIn('accessibility', self.config.config)
        self.assertIn('ui_elements', self.config.config)
        self.assertIn('export', self.config.config)
        self.assertIn('extensions', self.config.config)
    
    def test_get_config_value(self):
        """Test getting configuration values"""
        value = self.config.get('recording.capture_interval')
        self.assertEqual(value, 0.5)
        
        # Test with default value
        value = self.config.get('nonexistent.key', 'default')
        self.assertEqual(value, 'default')
    
    def test_set_config_value(self):
        """Test setting configuration values"""
        self.config.set('recording.capture_interval', 1.0)
        value = self.config.get('recording.capture_interval')
        self.assertEqual(value, 1.0)
    
    def test_get_specific_configs(self):
        """Test getting specific configuration sections"""
        recording_config = self.config.get_recording_config()
        self.assertIsInstance(recording_config, dict)
        self.assertIn('capture_interval', recording_config)
        
        accessibility_config = self.config.get_accessibility_config()
        self.assertIsInstance(accessibility_config, dict)
        self.assertIn('mac_api_enabled', accessibility_config)
    
    def test_is_feature_enabled(self):
        """Test checking if features are enabled"""
        # Test with default values
        self.assertTrue(self.config.is_feature_enabled('mac_api'))
        self.assertFalse(self.config.is_feature_enabled('nonexistent_feature'))
    
    def test_get_supported_formats(self):
        """Test getting supported formats"""
        formats = self.config.get_supported_formats()
        self.assertIsInstance(formats, list)
        self.assertIn('json', formats)
    
    def test_validate_config(self):
        """Test configuration validation"""
        issues = self.config.validate_config()
        self.assertIsInstance(issues, list)
        # Should not have any issues with default config
        self.assertEqual(len(issues), 0)

class TestIntegration(unittest.TestCase):
    """Integration tests for the complete system"""
    
    def setUp(self):
        self.temp_dir = tempfile.mkdtemp()
        self.original_cwd = os.getcwd()
        os.chdir(self.temp_dir)
    
    def tearDown(self):
        os.chdir(self.original_cwd)
        shutil.rmtree(self.temp_dir)
    
    @patch('services.recording_service.MacAccessibilityAPI')
    def test_complete_recording_workflow(self, mock_api_class):
        """Test complete recording workflow"""
        # Mock the API
        mock_api = Mock()
        mock_api.is_available.return_value = True
        mock_api.get_ui_elements.return_value = [
            {
                'element_id': 'test_element',
                'type': 'button',
                'title': 'Test Button',
                'role': 'button',
                'position': {'x': 100, 'y': 200},
                'size': {'width': 80, 'height': 30},
                'attributes': {'enabled': True},
                'timestamp': datetime.now().isoformat(),
                'hierarchy_level': 0,
                'parent_id': None
            }
        ]
        mock_api_class.return_value = mock_api
        
        # Create service
        service = RecordingService()
        
        # Start recording
        result = service.start_recording()
        self.assertTrue(result['success'])
        
        # Stop recording
        result = service.stop_recording()
        self.assertTrue(result['success'])
        
        # Export recording
        result = service.export_recording('test_recording')
        self.assertTrue(result['success'])
        self.assertTrue(os.path.exists(result['filepath']))
        
        # Verify exported file
        with open(result['filepath'], 'r') as f:
            data = json.load(f)
        
        self.assertIn('metadata', data)
        self.assertIn('ui_elements', data)
        self.assertGreater(len(data['ui_elements']), 0)

if __name__ == '__main__':
    # Create test suite
    test_suite = unittest.TestSuite()
    
    # Add test classes
    test_classes = [
        TestUIElement,
        TestMacAccessibilityAPI,
        TestScreenRecorder,
        TestRecordingService,
        TestExtensionManager,
        TestExtensionRegistry,
        TestRecordingConfig,
        TestIntegration
    ]
    
    for test_class in test_classes:
        tests = unittest.TestLoader().loadTestsFromTestCase(test_class)
        test_suite.addTests(tests)
    
    # Run tests
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(test_suite)
    
    # Exit with appropriate code
    exit(0 if result.wasSuccessful() else 1)
