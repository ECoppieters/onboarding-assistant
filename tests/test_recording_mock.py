#!/usr/bin/env python3
"""
Mock tests for the screen recording system
These tests work without requiring Mac-specific dependencies
"""

import unittest
import os
import json
import tempfile
import shutil
from unittest.mock import Mock, patch, MagicMock
from datetime import datetime

# Add src to path
import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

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
        # Import here to avoid issues with missing dependencies
        from services.recording_service import UIElement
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

class TestScreenRecorderMock(unittest.TestCase):
    """Test ScreenRecorder with mocked API"""
    
    def setUp(self):
        self.mock_api = Mock()
        self.mock_api.is_available.return_value = True
        self.mock_api.get_ui_elements.return_value = []
        
        # Import here to avoid issues with missing dependencies
        from services.recording_service import ScreenRecorder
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
            from services.recording_service import UIElement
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

class TestExtensionManager(unittest.TestCase):
    """Test ExtensionManager class"""
    
    def setUp(self):
        from services.extension_manager import ExtensionManager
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
    
    def test_capture_ui_elements_no_active_extension(self):
        """Test capturing UI elements with no active extension"""
        elements = self.manager.capture_ui_elements()
        self.assertEqual(elements, [])

class TestExtensionRegistry(unittest.TestCase):
    """Test ExtensionRegistry class"""
    
    def setUp(self):
        from services.extension_manager import ExtensionRegistry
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
        from config.recording_config import RecordingConfig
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

class TestFlaskIntegration(unittest.TestCase):
    """Test Flask application integration"""
    
    def setUp(self):
        # Set up test environment
        os.environ['FLASK_ENV'] = 'testing'
        os.environ['SECRET_KEY'] = 'test-secret-key'
        
        # Import Flask app
        import sys
        sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
        from app import app
        self.app = app
        self.app.config['TESTING'] = True
        self.app.config['SERVER_NAME'] = 'localhost'
        self.app.config['APPLICATION_ROOT'] = '/'
        self.app.config['PREFERRED_URL_SCHEME'] = 'http'
        self.client = self.app.test_client()
    
    def test_app_initialization(self):
        """Test that the Flask app initializes correctly"""
        self.assertIsNotNone(self.app)
        self.assertTrue(self.app.config['TESTING'])
    
    def test_recording_blueprint_registration(self):
        """Test that recording blueprint is registered"""
        # Check if recording blueprint is registered
        blueprint_names = [bp.name for bp in self.app.blueprints.values()]
        self.assertIn('recording', blueprint_names)
    
    def test_recording_routes_exist(self):
        """Test that recording routes exist"""
        with self.app.app_context():
            from flask import url_for
            # These should not raise exceptions
            try:
                url_for('recording.index')
                url_for('recording.start_recording')
                url_for('recording.stop_recording')
                url_for('recording.get_status')
                url_for('recording.export_recording')
                url_for('recording.list_recordings')
            except Exception as e:
                self.fail(f"Recording routes not properly registered: {e}")

class TestIntegrationMock(unittest.TestCase):
    """Integration tests with mocked dependencies"""
    
    def setUp(self):
        self.temp_dir = tempfile.mkdtemp()
        self.original_cwd = os.getcwd()
        os.chdir(self.temp_dir)
    
    def tearDown(self):
        os.chdir(self.original_cwd)
        shutil.rmtree(self.temp_dir)
    
    @patch('services.recording_service.MacAccessibilityAPI')
    def test_complete_recording_workflow(self, mock_api_class):
        """Test complete recording workflow with mocked API"""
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
        
        # Import and create service
        from services.recording_service import ScreenRecorder
        recorder = ScreenRecorder(mock_api)
        
        # Start recording
        result = recorder.start_recording()
        self.assertTrue(result)
        
        # Stop recording
        result = recorder.stop_recording()
        self.assertTrue(result)
        
        # Export recording
        filepath = recorder.export_to_json('test_recording')
        self.assertTrue(os.path.exists(filepath))
        self.assertTrue(filepath.endswith('.json'))
        
        # Verify exported file
        with open(filepath, 'r') as f:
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
        TestScreenRecorderMock,
        TestExtensionManager,
        TestExtensionRegistry,
        TestRecordingConfig,
        TestFlaskIntegration,
        TestIntegrationMock
    ]
    
    for test_class in test_classes:
        tests = unittest.TestLoader().loadTestsFromTestCase(test_class)
        test_suite.addTests(tests)
    
    # Run tests
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(test_suite)
    
    # Exit with appropriate code
    exit(0 if result.wasSuccessful() else 1)
