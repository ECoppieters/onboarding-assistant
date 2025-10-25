"""
Screen Recording Service
Handles screen recording with UI element capture using Mac Accessibility API
"""

import json
import os
import time
import threading
from datetime import datetime
from typing import Dict, List, Optional, Any
from abc import ABC, abstractmethod

class UIElement:
    """Represents a UI element captured from the screen"""
    
    def __init__(self, element_data: Dict[str, Any]):
        self.element_type = element_data.get('type', 'unknown')
        self.title = element_data.get('title', '')
        self.role = element_data.get('role', '')
        self.position = element_data.get('position', {})
        self.size = element_data.get('size', {})
        self.attributes = element_data.get('attributes', {})
        self.timestamp = element_data.get('timestamp', datetime.now().isoformat())
        self.hierarchy_level = element_data.get('hierarchy_level', 0)
        self.parent_id = element_data.get('parent_id')
        self.element_id = element_data.get('element_id', '')
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert UI element to dictionary"""
        return {
            'element_id': self.element_id,
            'type': self.element_type,
            'title': self.title,
            'role': self.role,
            'position': self.position,
            'size': self.size,
            'attributes': self.attributes,
            'timestamp': self.timestamp,
            'hierarchy_level': self.hierarchy_level,
            'parent_id': self.parent_id
        }

class AccessibilityAPI(ABC):
    """Abstract base class for accessibility APIs"""
    
    @abstractmethod
    def get_ui_elements(self) -> List[Dict[str, Any]]:
        """Get all UI elements from the current screen"""
        pass
    
    @abstractmethod
    def is_available(self) -> bool:
        """Check if the accessibility API is available"""
        pass

class MacAccessibilityAPI(AccessibilityAPI):
    """Mac Accessibility API implementation"""
    
    def __init__(self):
        self._check_permissions()
    
    def _check_permissions(self):
        """Check if accessibility permissions are granted"""
        try:
            import Quartz
            from AppKit import NSWorkspace
            
            # Try to access accessibility elements
            system_wide = Quartz.AXUIElementCreateSystemWide()
            if not system_wide:
                raise PermissionError("Accessibility permissions not granted")
        except ImportError:
            raise ImportError("Quartz framework not available. Install pyobjc-framework-Quartz")
        except Exception as e:
            raise PermissionError(f"Accessibility API not available: {e}")
    
    def is_available(self) -> bool:
        """Check if Mac Accessibility API is available"""
        try:
            self._check_permissions()
            return True
        except (ImportError, PermissionError):
            return False
    
    def get_ui_elements(self) -> List[Dict[str, Any]]:
        """Get all UI elements from the current screen using Mac Accessibility API"""
        try:
            import Quartz
            from AppKit import NSWorkspace
            
            elements = []
            system_wide = Quartz.AXUIElementCreateSystemWide()
            
            # Get all applications
            apps = NSWorkspace.sharedWorkspace().runningApplications()
            
            for app in apps:
                if app.isActive():
                    app_element = Quartz.AXUIElementCreateApplication(app.processIdentifier())
                    elements.extend(self._extract_elements_from_app(app_element, 0))
            
            return elements
            
        except Exception as e:
            print(f"Error getting UI elements: {e}")
            return []
    
    def _extract_elements_from_app(self, app_element, hierarchy_level: int) -> List[Dict[str, Any]]:
        """Recursively extract UI elements from an application"""
        elements = []
        
        try:
            import Quartz
            
            # Get children elements
            children = Quartz.AXUIElementCopyAttributeValue(app_element, Quartz.kAXChildrenAttribute, None)
            
            if children[0]:
                for child in children[0]:
                    element_data = self._get_element_data(child, hierarchy_level)
                    if element_data:
                        elements.append(element_data)
                        # Recursively get children
                        elements.extend(self._extract_elements_from_app(child, hierarchy_level + 1))
            
        except Exception as e:
            print(f"Error extracting elements: {e}")
        
        return elements
    
    def _get_element_data(self, element, hierarchy_level: int) -> Optional[Dict[str, Any]]:
        """Extract data from a UI element"""
        try:
            import Quartz
            
            element_data = {
                'element_id': f"element_{id(element)}",
                'hierarchy_level': hierarchy_level,
                'timestamp': datetime.now().isoformat()
            }
            
            # Get element type/role
            try:
                role = Quartz.AXUIElementCopyAttributeValue(element, Quartz.kAXRoleAttribute, None)
                if role[0]:
                    element_data['role'] = str(role[0])
            except:
                element_data['role'] = 'unknown'
            
            # Get title
            try:
                title = Quartz.AXUIElementCopyAttributeValue(element, Quartz.kAXTitleAttribute, None)
                if title[0]:
                    element_data['title'] = str(title[0])
            except:
                element_data['title'] = ''
            
            # Get position
            try:
                position = Quartz.AXUIElementCopyAttributeValue(element, Quartz.kAXPositionAttribute, None)
                if position[0]:
                    pos = Quartz.AXValueGetValue(position[0], Quartz.kAXValueCGPointType, None)
                    if pos[0]:
                        element_data['position'] = {'x': pos[0].x, 'y': pos[0].y}
            except:
                element_data['position'] = {'x': 0, 'y': 0}
            
            # Get size
            try:
                size = Quartz.AXUIElementCopyAttributeValue(element, Quartz.kAXSizeAttribute, None)
                if size[0]:
                    sz = Quartz.AXValueGetValue(size[0], Quartz.kAXValueCGSizeType, None)
                    if sz[0]:
                        element_data['size'] = {'width': sz[0].width, 'height': sz[0].height}
            except:
                element_data['size'] = {'width': 0, 'height': 0}
            
            # Get additional attributes
            element_data['attributes'] = self._get_element_attributes(element)
            
            return element_data
            
        except Exception as e:
            print(f"Error getting element data: {e}")
            return None
    
    def _get_element_attributes(self, element) -> Dict[str, Any]:
        """Get additional attributes from a UI element"""
        attributes = {}
        
        try:
            import Quartz
            
            # Get enabled state
            try:
                enabled = Quartz.AXUIElementCopyAttributeValue(element, Quartz.kAXEnabledAttribute, None)
                if enabled[0]:
                    attributes['enabled'] = bool(enabled[0])
            except:
                pass
            
            # Get focused state
            try:
                focused = Quartz.AXUIElementCopyAttributeValue(element, Quartz.kAXFocusedAttribute, None)
                if focused[0]:
                    attributes['focused'] = bool(focused[0])
            except:
                pass
            
            # Get value
            try:
                value = Quartz.AXUIElementCopyAttributeValue(element, Quartz.kAXValueAttribute, None)
                if value[0]:
                    attributes['value'] = str(value[0])
            except:
                pass
            
        except Exception as e:
            print(f"Error getting attributes: {e}")
        
        return attributes

class ScreenRecorder:
    """Main screen recording controller"""
    
    def __init__(self, accessibility_api: AccessibilityAPI):
        self.accessibility_api = accessibility_api
        self.is_recording = False
        self.recording_thread = None
        self.captured_elements = []
        self.recording_start_time = None
        self.recording_end_time = None
    
    def start_recording(self) -> bool:
        """Start screen recording"""
        if self.is_recording:
            return False
        
        if not self.accessibility_api.is_available():
            raise RuntimeError("Accessibility API not available")
        
        self.is_recording = True
        self.captured_elements = []
        self.recording_start_time = datetime.now()
        
        # Start recording in a separate thread
        self.recording_thread = threading.Thread(target=self._recording_loop)
        self.recording_thread.daemon = True
        self.recording_thread.start()
        
        return True
    
    def stop_recording(self) -> bool:
        """Stop screen recording"""
        if not self.is_recording:
            return False
        
        self.is_recording = False
        self.recording_end_time = datetime.now()
        
        if self.recording_thread:
            self.recording_thread.join(timeout=5)
        
        return True
    
    def _recording_loop(self):
        """Main recording loop that captures UI elements"""
        while self.is_recording:
            try:
                elements = self.accessibility_api.get_ui_elements()
                for element_data in elements:
                    ui_element = UIElement(element_data)
                    self.captured_elements.append(ui_element)
                
                time.sleep(0.5)  # Capture every 500ms
                
            except Exception as e:
                print(f"Error in recording loop: {e}")
                break
    
    def get_recording_duration(self) -> Optional[float]:
        """Get recording duration in seconds"""
        if not self.recording_start_time:
            return None
        
        end_time = self.recording_end_time or datetime.now()
        duration = (end_time - self.recording_start_time).total_seconds()
        return duration
    
    def export_to_json(self, filename: str, output_dir: str = "recordings") -> str:
        """Export captured UI elements to JSON file"""
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)
        
        # Prepare export data
        export_data = {
            'metadata': {
                'recording_start': self.recording_start_time.isoformat() if self.recording_start_time else None,
                'recording_end': self.recording_end_time.isoformat() if self.recording_end_time else None,
                'duration_seconds': self.get_recording_duration(),
                'total_elements': len(self.captured_elements),
                'export_timestamp': datetime.now().isoformat()
            },
            'ui_elements': [element.to_dict() for element in self.captured_elements]
        }
        
        # Ensure filename has .json extension
        if not filename.endswith('.json'):
            filename += '.json'
        
        filepath = os.path.join(output_dir, filename)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(export_data, f, indent=2, ensure_ascii=False)
        
        return filepath
    
    def get_recording_status(self) -> Dict[str, Any]:
        """Get current recording status"""
        return {
            'is_recording': self.is_recording,
            'elements_captured': len(self.captured_elements),
            'recording_duration': self.get_recording_duration(),
            'start_time': self.recording_start_time.isoformat() if self.recording_start_time else None,
            'end_time': self.recording_end_time.isoformat() if self.recording_end_time else None
        }

class RecordingService:
    """Service layer for screen recording functionality"""
    
    def __init__(self):
        self.recorder = None
        self._initialize_recorder()
    
    def _initialize_recorder(self):
        """Initialize the screen recorder with appropriate API"""
        try:
            api = MacAccessibilityAPI()
            if api.is_available():
                self.recorder = ScreenRecorder(api)
            else:
                raise RuntimeError("Mac Accessibility API not available")
        except Exception as e:
            raise RuntimeError(f"Failed to initialize recorder: {e}")
    
    def start_recording(self) -> Dict[str, Any]:
        """Start screen recording"""
        try:
            success = self.recorder.start_recording()
            return {
                'success': success,
                'message': 'Recording started successfully' if success else 'Recording already in progress'
            }
        except Exception as e:
            return {
                'success': False,
                'message': f'Failed to start recording: {str(e)}'
            }
    
    def stop_recording(self) -> Dict[str, Any]:
        """Stop screen recording"""
        try:
            success = self.recorder.stop_recording()
            return {
                'success': success,
                'message': 'Recording stopped successfully' if success else 'No recording in progress'
            }
        except Exception as e:
            return {
                'success': False,
                'message': f'Failed to stop recording: {str(e)}'
            }
    
    def export_recording(self, filename: str, output_dir: str = "recordings") -> Dict[str, Any]:
        """Export recording to JSON file"""
        try:
            if not self.recorder:
                return {
                    'success': False,
                    'message': 'No recorder available'
                }
            
            filepath = self.recorder.export_to_json(filename, output_dir)
            return {
                'success': True,
                'message': f'Recording exported to {filepath}',
                'filepath': filepath
            }
        except Exception as e:
            return {
                'success': False,
                'message': f'Failed to export recording: {str(e)}'
            }
    
    def get_status(self) -> Dict[str, Any]:
        """Get current recording status"""
        if not self.recorder:
            return {
                'success': False,
                'message': 'No recorder available'
            }
        
        return {
            'success': True,
            'status': self.recorder.get_recording_status()
        }
