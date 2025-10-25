"""
Flask routes for screen recording functionality
"""

from flask import Blueprint, request, jsonify, render_template, flash, redirect, url_for
from flask_login import login_required, current_user
import os
from src.services.recording_service import RecordingService

# Create blueprint for recording routes
recording_bp = Blueprint('recording', __name__, url_prefix='/recording')

# Initialize recording service lazily
recording_service = None

def get_recording_service():
    """Get or create recording service instance"""
    global recording_service
    if recording_service is None:
        try:
            recording_service = RecordingService()
        except Exception as e:
            # Return a mock service for testing
            from unittest.mock import Mock
            recording_service = Mock()
            recording_service.start_recording.return_value = {
                'success': False,
                'message': f'Recording service not available: {str(e)}'
            }
            recording_service.stop_recording.return_value = {
                'success': False,
                'message': f'Recording service not available: {str(e)}'
            }
            recording_service.export_recording.return_value = {
                'success': False,
                'message': f'Recording service not available: {str(e)}'
            }
            recording_service.get_status.return_value = {
                'success': False,
                'message': f'Recording service not available: {str(e)}'
            }
    return recording_service

@recording_bp.route('/')
@login_required
def index():
    """Main recording interface"""
    return render_template('recording.html')

@recording_bp.route('/start', methods=['POST'])
@login_required
def start_recording():
    """Start screen recording"""
    try:
        service = get_recording_service()
        result = service.start_recording()
        return jsonify(result)
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Error starting recording: {str(e)}'
        }), 500

@recording_bp.route('/stop', methods=['POST'])
@login_required
def stop_recording():
    """Stop screen recording"""
    try:
        service = get_recording_service()
        result = service.stop_recording()
        return jsonify(result)
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Error stopping recording: {str(e)}'
        }), 500

@recording_bp.route('/status', methods=['GET'])
@login_required
def get_status():
    """Get current recording status"""
    try:
        service = get_recording_service()
        result = service.get_status()
        return jsonify(result)
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Error getting status: {str(e)}'
        }), 500

@recording_bp.route('/export', methods=['POST'])
@login_required
def export_recording():
    """Export recording to JSON file"""
    try:
        data = request.get_json()
        filename = data.get('filename', 'recording')
        output_dir = data.get('output_dir', 'recordings')
        
        # Validate filename
        if not filename or not filename.strip():
            return jsonify({
                'success': False,
                'message': 'Filename is required'
            }), 400
        
        # Sanitize filename
        filename = filename.strip()
        if not filename.replace('.json', '').replace('_', '').replace('-', '').isalnum():
            return jsonify({
                'success': False,
                'message': 'Filename contains invalid characters'
            }), 400
        
        service = get_recording_service()
        result = service.export_recording(filename, output_dir)
        return jsonify(result)
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Error exporting recording: {str(e)}'
        }), 500

@recording_bp.route('/files', methods=['GET'])
@login_required
def list_recordings():
    """List all recording files"""
    try:
        recordings_dir = 'recordings'
        if not os.path.exists(recordings_dir):
            return jsonify({
                'success': True,
                'files': []
            })
        
        files = []
        for filename in os.listdir(recordings_dir):
            if filename.endswith('.json'):
                filepath = os.path.join(recordings_dir, filename)
                stat = os.stat(filepath)
                files.append({
                    'filename': filename,
                    'size': stat.st_size,
                    'created': stat.st_ctime,
                    'modified': stat.st_mtime
                })
        
        # Sort by modification time (newest first)
        files.sort(key=lambda x: x['modified'], reverse=True)
        
        return jsonify({
            'success': True,
            'files': files
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Error listing recordings: {str(e)}'
        }), 500

@recording_bp.route('/download/<filename>')
@login_required
def download_recording(filename):
    """Download a recording file"""
    try:
        from flask import send_file
        import os
        
        # Security check - ensure filename is safe
        if not filename.endswith('.json') or '..' in filename or '/' in filename:
            flash('Invalid filename')
            return redirect(url_for('recording.index'))
        
        filepath = os.path.join('recordings', filename)
        if not os.path.exists(filepath):
            flash('File not found')
            return redirect(url_for('recording.index'))
        
        return send_file(filepath, as_attachment=True)
    except Exception as e:
        flash(f'Error downloading file: {str(e)}')
        return redirect(url_for('recording.index'))
