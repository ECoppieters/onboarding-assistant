#!/usr/bin/env python3
"""
Demo script for the screen recording system
This script demonstrates the basic functionality of the recording system
"""

import sys
import os
import time
import json
from datetime import datetime

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from services.recording_service import RecordingService

def print_banner():
    """Print demo banner"""
    print("=" * 60)
    print("🎥 Screen Recording System Demo")
    print("=" * 60)
    print()

def print_status(status):
    """Print formatted status"""
    print(f"📊 Status: {status}")
    print()

def demo_basic_functionality():
    """Demonstrate basic recording functionality"""
    print_banner()
    
    try:
        # Initialize recording service
        print("🔧 Initializing recording service...")
        service = RecordingService()
        print("✅ Recording service initialized successfully!")
        print()
        
        # Check service status
        print("📋 Checking service status...")
        status_result = service.get_status()
        if status_result['success']:
            status = status_result['status']
            print(f"   - Recording: {'Active' if status['is_recording'] else 'Inactive'}")
            print(f"   - Elements captured: {status['elements_captured']}")
            print(f"   - Duration: {status['recording_duration'] or 'N/A'} seconds")
        else:
            print(f"❌ Error getting status: {status_result['message']}")
        print()
        
        # Demonstrate recording workflow
        print("🎬 Starting recording demo...")
        print("   (This will record for 5 seconds)")
        print()
        
        # Start recording
        print("▶️  Starting recording...")
        start_result = service.start_recording()
        if start_result['success']:
            print(f"✅ {start_result['message']}")
            
            # Record for 5 seconds
            print("⏱️  Recording for 5 seconds...")
            time.sleep(5)
            
            # Stop recording
            print("⏹️  Stopping recording...")
            stop_result = service.stop_recording()
            if stop_result['success']:
                print(f"✅ {stop_result['message']}")
                
                # Export recording
                print("💾 Exporting recording...")
                filename = f"demo_recording_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
                export_result = service.export_recording(filename)
                if export_result['success']:
                    print(f"✅ {export_result['message']}")
                    print(f"📁 File saved to: {export_result['filepath']}")
                    
                    # Show file info
                    if os.path.exists(export_result['filepath']):
                        file_size = os.path.getsize(export_result['filepath'])
                        print(f"📊 File size: {file_size} bytes")
                        
                        # Show sample data
                        try:
                            with open(export_result['filepath'], 'r') as f:
                                data = json.load(f)
                            
                            print(f"📈 Total elements captured: {data['metadata']['total_elements']}")
                            print(f"⏱️  Recording duration: {data['metadata']['duration_seconds']:.2f} seconds")
                            
                            if data['ui_elements']:
                                sample_element = data['ui_elements'][0]
                                print(f"🎯 Sample element: {sample_element.get('type', 'unknown')} - {sample_element.get('title', 'untitled')}")
                            
                        except Exception as e:
                            print(f"⚠️  Could not read exported file: {e}")
                else:
                    print(f"❌ Export failed: {export_result['message']}")
            else:
                print(f"❌ Stop recording failed: {stop_result['message']}")
        else:
            print(f"❌ Start recording failed: {start_result['message']}")
            print("💡 Make sure accessibility permissions are granted!")
        
    except Exception as e:
        print(f"❌ Demo failed with error: {e}")
        print("💡 This might be due to missing dependencies or permissions")
        return False
    
    return True

def demo_extension_system():
    """Demonstrate the extension system"""
    print("\n" + "=" * 60)
    print("🔌 Extension System Demo")
    print("=" * 60)
    print()
    
    try:
        from services.extension_manager import extension_manager, extension_registry
        
        # Show available extensions
        print("📋 Available extensions:")
        extensions = extension_manager.get_available_extensions()
        for ext in extensions:
            status = "✅ Available" if ext['available'] else "❌ Not available"
            print(f"   - {ext['name']} v{ext['version']} - {status}")
            print(f"     Capabilities: {', '.join(ext['capabilities'])}")
        print()
        
        # Show registered extensions
        print("📝 Registered extensions:")
        registered = extension_registry.list_extensions()
        for ext in registered:
            print(f"   - {ext['name']} v{ext['version']}")
            print(f"     Description: {ext['description']}")
            print(f"     Dependencies: {', '.join(ext['dependencies'])}")
        print()
        
    except Exception as e:
        print(f"❌ Extension demo failed: {e}")

def demo_configuration():
    """Demonstrate configuration system"""
    print("\n" + "=" * 60)
    print("⚙️  Configuration System Demo")
    print("=" * 60)
    print()
    
    try:
        from config.recording_config import recording_config
        
        # Show current configuration
        print("📋 Current configuration:")
        print(f"   - Capture interval: {recording_config.get('recording.capture_interval')} seconds")
        print(f"   - Max duration: {recording_config.get('recording.max_recording_duration')} seconds")
        print(f"   - Output directory: {recording_config.get('recording.output_directory')}")
        print(f"   - Mac API enabled: {recording_config.is_feature_enabled('mac_api')}")
        print(f"   - Hierarchy capture: {recording_config.is_feature_enabled('capture_hierarchy')}")
        print()
        
        # Show supported formats
        formats = recording_config.get_supported_formats()
        print(f"📄 Supported export formats: {', '.join(formats)}")
        print()
        
        # Validate configuration
        issues = recording_config.validate_config()
        if issues:
            print("⚠️  Configuration issues:")
            for issue in issues:
                print(f"   - {issue}")
        else:
            print("✅ Configuration is valid!")
        print()
        
    except Exception as e:
        print(f"❌ Configuration demo failed: {e}")

def main():
    """Main demo function"""
    print("🚀 Starting Screen Recording System Demo")
    print("This demo will show the basic functionality of the recording system.")
    print("Make sure you have granted accessibility permissions!")
    print()
    
    input("Press Enter to continue...")
    print()
    
    # Run demos
    success = demo_basic_functionality()
    demo_extension_system()
    demo_configuration()
    
    print("\n" + "=" * 60)
    if success:
        print("🎉 Demo completed successfully!")
        print("💡 You can now use the web interface at http://localhost:5000/recording")
    else:
        print("❌ Demo encountered issues")
        print("💡 Check the troubleshooting section in SCREEN_RECORDING_README.md")
    print("=" * 60)

if __name__ == "__main__":
    main()
