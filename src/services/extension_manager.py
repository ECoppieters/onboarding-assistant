"""
Extension Manager for Screen Recording System
Provides extension points for future API integrations and custom functionality
"""

from abc import ABC, abstractmethod
from typing import Dict, List, Any, Optional, Type
import importlib
import os
import json
from datetime import datetime

class RecordingExtension(ABC):
    """Abstract base class for recording extensions"""
    
    @abstractmethod
    def get_name(self) -> str:
        """Get the name of the extension"""
        pass
    
    @abstractmethod
    def get_version(self) -> str:
        """Get the version of the extension"""
        pass
    
    @abstractmethod
    def is_available(self) -> bool:
        """Check if the extension is available on the current system"""
        pass
    
    @abstractmethod
    def initialize(self) -> bool:
        """Initialize the extension"""
        pass
    
    @abstractmethod
    def capture_ui_elements(self) -> List[Dict[str, Any]]:
        """Capture UI elements using this extension's method"""
        pass
    
    @abstractmethod
    def get_capabilities(self) -> List[str]:
        """Get list of capabilities this extension provides"""
        pass

class WindowsAccessibilityAPI(RecordingExtension):
    """Windows Accessibility API extension (placeholder for future implementation)"""
    
    def get_name(self) -> str:
        return "Windows Accessibility API"
    
    def get_version(self) -> str:
        return "1.0.0"
    
    def is_available(self) -> bool:
        # Check if running on Windows
        import platform
        return platform.system() == "Windows"
    
    def initialize(self) -> bool:
        # Placeholder for Windows-specific initialization
        return True
    
    def capture_ui_elements(self) -> List[Dict[str, Any]]:
        # Placeholder for Windows UI element capture
        return []
    
    def get_capabilities(self) -> List[str]:
        return ["ui_element_capture", "window_detection", "control_identification"]

class LinuxAccessibilityAPI(RecordingExtension):
    """Linux Accessibility API extension (placeholder for future implementation)"""
    
    def get_name(self) -> str:
        return "Linux Accessibility API"
    
    def get_version(self) -> str:
        return "1.0.0"
    
    def is_available(self) -> bool:
        # Check if running on Linux
        import platform
        return platform.system() == "Linux"
    
    def initialize(self) -> bool:
        # Placeholder for Linux-specific initialization
        return True
    
    def capture_ui_elements(self) -> List[Dict[str, Any]]:
        # Placeholder for Linux UI element capture
        return []
    
    def get_capabilities(self) -> List[str]:
        return ["ui_element_capture", "gtk_detection", "qt_detection"]

class OCRBasedCapture(RecordingExtension):
    """OCR-based UI element capture extension (placeholder for future implementation)"""
    
    def get_name(self) -> str:
        return "OCR-Based Capture"
    
    def get_version(self) -> str:
        return "1.0.0"
    
    def is_available(self) -> bool:
        # Check if OCR libraries are available
        try:
            import cv2
            import pytesseract
            return True
        except ImportError:
            return False
    
    def initialize(self) -> bool:
        # Placeholder for OCR initialization
        return True
    
    def capture_ui_elements(self) -> List[Dict[str, Any]]:
        # Placeholder for OCR-based capture
        return []
    
    def get_capabilities(self) -> List[str]:
        return ["text_recognition", "image_analysis", "layout_detection"]

class ExtensionManager:
    """Manages recording extensions and provides a unified interface"""
    
    def __init__(self):
        self.extensions: Dict[str, RecordingExtension] = {}
        self.active_extension: Optional[RecordingExtension] = None
        self.extension_config = {}
        self._load_builtin_extensions()
        self._load_custom_extensions()
    
    def _load_builtin_extensions(self):
        """Load built-in extensions"""
        builtin_extensions = [
            WindowsAccessibilityAPI(),
            LinuxAccessibilityAPI(),
            OCRBasedCapture()
        ]
        
        for extension in builtin_extensions:
            if extension.is_available():
                self.extensions[extension.get_name()] = extension
    
    def _load_custom_extensions(self):
        """Load custom extensions from the extensions directory"""
        extensions_dir = "src/extensions"
        if not os.path.exists(extensions_dir):
            return
        
        for filename in os.listdir(extensions_dir):
            if filename.endswith('.py') and not filename.startswith('__'):
                try:
                    module_name = f"src.extensions.{filename[:-3]}"
                    module = importlib.import_module(module_name)
                    
                    # Look for classes that inherit from RecordingExtension
                    for attr_name in dir(module):
                        attr = getattr(module, attr_name)
                        if (isinstance(attr, type) and 
                            issubclass(attr, RecordingExtension) and 
                            attr != RecordingExtension):
                            
                            extension_instance = attr()
                            if extension_instance.is_available():
                                self.extensions[extension_instance.get_name()] = extension_instance
                                
                except Exception as e:
                    print(f"Error loading extension {filename}: {e}")
    
    def get_available_extensions(self) -> List[Dict[str, Any]]:
        """Get list of available extensions"""
        return [
            {
                'name': ext.get_name(),
                'version': ext.get_version(),
                'capabilities': ext.get_capabilities(),
                'available': ext.is_available()
            }
            for ext in self.extensions.values()
        ]
    
    def set_active_extension(self, extension_name: str) -> bool:
        """Set the active extension"""
        if extension_name not in self.extensions:
            return False
        
        extension = self.extensions[extension_name]
        if not extension.is_available():
            return False
        
        if extension.initialize():
            self.active_extension = extension
            return True
        
        return False
    
    def get_active_extension(self) -> Optional[RecordingExtension]:
        """Get the currently active extension"""
        return self.active_extension
    
    def capture_ui_elements(self) -> List[Dict[str, Any]]:
        """Capture UI elements using the active extension"""
        if not self.active_extension:
            return []
        
        try:
            return self.active_extension.capture_ui_elements()
        except Exception as e:
            print(f"Error capturing UI elements: {e}")
            return []
    
    def get_extension_config(self, extension_name: str) -> Dict[str, Any]:
        """Get configuration for a specific extension"""
        return self.extension_config.get(extension_name, {})
    
    def set_extension_config(self, extension_name: str, config: Dict[str, Any]):
        """Set configuration for a specific extension"""
        self.extension_config[extension_name] = config
    
    def export_extension_data(self, extension_name: str, data: List[Dict[str, Any]], 
                            filename: str, output_dir: str = "recordings") -> str:
        """Export data from a specific extension"""
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)
        
        # Prepare export data
        export_data = {
            'metadata': {
                'extension_name': extension_name,
                'extension_version': self.extensions[extension_name].get_version(),
                'export_timestamp': datetime.now().isoformat(),
                'total_elements': len(data)
            },
            'ui_elements': data
        }
        
        # Ensure filename has .json extension
        if not filename.endswith('.json'):
            filename += '.json'
        
        filepath = os.path.join(output_dir, filename)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(export_data, f, indent=2, ensure_ascii=False)
        
        return filepath

class ExtensionRegistry:
    """Registry for managing extension metadata and dependencies"""
    
    def __init__(self):
        self.registry: Dict[str, Dict[str, Any]] = {}
    
    def register_extension(self, name: str, version: str, dependencies: List[str] = None, 
                         capabilities: List[str] = None, description: str = ""):
        """Register an extension in the registry"""
        self.registry[name] = {
            'version': version,
            'dependencies': dependencies or [],
            'capabilities': capabilities or [],
            'description': description,
            'registered_at': datetime.now().isoformat()
        }
    
    def get_extension_info(self, name: str) -> Optional[Dict[str, Any]]:
        """Get information about a registered extension"""
        return self.registry.get(name)
    
    def list_extensions(self) -> List[Dict[str, Any]]:
        """List all registered extensions"""
        return [
            {'name': name, **info}
            for name, info in self.registry.items()
        ]
    
    def check_dependencies(self, extension_name: str) -> Dict[str, bool]:
        """Check if all dependencies for an extension are available"""
        if extension_name not in self.registry:
            return {}
        
        dependencies = self.registry[extension_name].get('dependencies', [])
        results = {}
        
        for dep in dependencies:
            try:
                importlib.import_module(dep)
                results[dep] = True
            except ImportError:
                results[dep] = False
        
        return results

# Global extension manager instance
extension_manager = ExtensionManager()
extension_registry = ExtensionRegistry()

# Register built-in extensions
extension_registry.register_extension(
    "Windows Accessibility API",
    "1.0.0",
    dependencies=["pywin32"],
    capabilities=["ui_element_capture", "window_detection", "control_identification"],
    description="Windows-specific accessibility API for UI element capture"
)

extension_registry.register_extension(
    "Linux Accessibility API",
    "1.0.0",
    dependencies=["pyatspi"],
    capabilities=["ui_element_capture", "gtk_detection", "qt_detection"],
    description="Linux-specific accessibility API for UI element capture"
)

extension_registry.register_extension(
    "OCR-Based Capture",
    "1.0.0",
    dependencies=["opencv-python", "pytesseract"],
    capabilities=["text_recognition", "image_analysis", "layout_detection"],
    description="OCR-based UI element capture using computer vision"
)
