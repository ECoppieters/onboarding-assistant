"""
Configuration settings for the screen recording system
"""

import os
from typing import Dict, Any, List

class RecordingConfig:
    """Configuration class for screen recording system"""
    
    def __init__(self):
        self.config = self._load_default_config()
        self._load_from_environment()
    
    def _load_default_config(self) -> Dict[str, Any]:
        """Load default configuration"""
        return {
            'recording': {
                'capture_interval': 0.5,  # seconds between captures
                'max_recording_duration': 3600,  # 1 hour max
                'output_directory': 'recordings',
                'default_filename': 'recording',
                'auto_save': False,
                'compress_output': True
            },
            'accessibility': {
                'mac_api_enabled': True,
                'windows_api_enabled': True,
                'linux_api_enabled': True,
                'ocr_enabled': False,
                'permission_check_interval': 30  # seconds
            },
            'ui_elements': {
                'capture_hierarchy': True,
                'max_hierarchy_depth': 10,
                'include_invisible_elements': False,
                'include_position_data': True,
                'include_size_data': True,
                'include_attribute_data': True,
                'filter_duplicates': True
            },
            'export': {
                'format': 'json',
                'include_metadata': True,
                'include_timestamps': True,
                'pretty_print': True,
                'encoding': 'utf-8'
            },
            'extensions': {
                'auto_detect_available': True,
                'load_custom_extensions': True,
                'extension_directory': 'src/extensions',
                'enable_extension_logging': True
            }
        }
    
    def _load_from_environment(self):
        """Load configuration from environment variables"""
        # Recording settings
        if os.getenv('RECORDING_CAPTURE_INTERVAL'):
            self.config['recording']['capture_interval'] = float(os.getenv('RECORDING_CAPTURE_INTERVAL'))
        
        if os.getenv('RECORDING_MAX_DURATION'):
            self.config['recording']['max_recording_duration'] = int(os.getenv('RECORDING_MAX_DURATION'))
        
        if os.getenv('RECORDING_OUTPUT_DIR'):
            self.config['recording']['output_directory'] = os.getenv('RECORDING_OUTPUT_DIR')
        
        # Accessibility settings
        if os.getenv('MAC_API_ENABLED'):
            self.config['accessibility']['mac_api_enabled'] = os.getenv('MAC_API_ENABLED').lower() == 'true'
        
        if os.getenv('WINDOWS_API_ENABLED'):
            self.config['accessibility']['windows_api_enabled'] = os.getenv('WINDOWS_API_ENABLED').lower() == 'true'
        
        if os.getenv('LINUX_API_ENABLED'):
            self.config['accessibility']['linux_api_enabled'] = os.getenv('LINUX_API_ENABLED').lower() == 'true'
        
        if os.getenv('OCR_ENABLED'):
            self.config['accessibility']['ocr_enabled'] = os.getenv('OCR_ENABLED').lower() == 'true'
    
    def get(self, key: str, default: Any = None) -> Any:
        """Get configuration value by key (supports dot notation)"""
        keys = key.split('.')
        value = self.config
        
        try:
            for k in keys:
                value = value[k]
            return value
        except (KeyError, TypeError):
            return default
    
    def set(self, key: str, value: Any):
        """Set configuration value by key (supports dot notation)"""
        keys = key.split('.')
        config = self.config
        
        for k in keys[:-1]:
            if k not in config:
                config[k] = {}
            config = config[k]
        
        config[keys[-1]] = value
    
    def get_recording_config(self) -> Dict[str, Any]:
        """Get recording-specific configuration"""
        return self.config['recording']
    
    def get_accessibility_config(self) -> Dict[str, Any]:
        """Get accessibility-specific configuration"""
        return self.config['accessibility']
    
    def get_ui_elements_config(self) -> Dict[str, Any]:
        """Get UI elements-specific configuration"""
        return self.config['ui_elements']
    
    def get_export_config(self) -> Dict[str, Any]:
        """Get export-specific configuration"""
        return self.config['export']
    
    def get_extensions_config(self) -> Dict[str, Any]:
        """Get extensions-specific configuration"""
        return self.config['extensions']
    
    def is_feature_enabled(self, feature: str) -> bool:
        """Check if a feature is enabled"""
        feature_map = {
            'mac_api': self.config['accessibility']['mac_api_enabled'],
            'windows_api': self.config['accessibility']['windows_api_enabled'],
            'linux_api': self.config['accessibility']['linux_api_enabled'],
            'ocr': self.config['accessibility']['ocr_enabled'],
            'auto_save': self.config['recording']['auto_save'],
            'compress_output': self.config['recording']['compress_output'],
            'capture_hierarchy': self.config['ui_elements']['capture_hierarchy'],
            'include_invisible': self.config['ui_elements']['include_invisible_elements'],
            'filter_duplicates': self.config['ui_elements']['filter_duplicates']
        }
        
        return feature_map.get(feature, False)
    
    def get_supported_formats(self) -> List[str]:
        """Get list of supported export formats"""
        return ['json', 'xml', 'csv']  # Can be extended
    
    def validate_config(self) -> List[str]:
        """Validate configuration and return list of issues"""
        issues = []
        
        # Validate recording settings
        if self.config['recording']['capture_interval'] <= 0:
            issues.append("Capture interval must be greater than 0")
        
        if self.config['recording']['max_recording_duration'] <= 0:
            issues.append("Max recording duration must be greater than 0")
        
        # Validate UI elements settings
        if self.config['ui_elements']['max_hierarchy_depth'] <= 0:
            issues.append("Max hierarchy depth must be greater than 0")
        
        # Validate output directory
        output_dir = self.config['recording']['output_directory']
        if not os.path.exists(output_dir):
            try:
                os.makedirs(output_dir)
            except Exception as e:
                issues.append(f"Cannot create output directory: {e}")
        
        return issues
    
    def save_to_file(self, filepath: str):
        """Save configuration to file"""
        import json
        
        with open(filepath, 'w') as f:
            json.dump(self.config, f, indent=2)
    
    def load_from_file(self, filepath: str):
        """Load configuration from file"""
        import json
        
        if os.path.exists(filepath):
            with open(filepath, 'r') as f:
                file_config = json.load(f)
                self.config.update(file_config)

# Global configuration instance
recording_config = RecordingConfig()
