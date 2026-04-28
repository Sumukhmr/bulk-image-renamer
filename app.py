"""
Bulk Image Renamer
==================

A Flask web application for bulk renaming images with custom names.
Saves renamed files directly to Downloads folder with drag-and-drop
reordering, sorting, and live preview functionality.

Author: CreatorHub Team
Version: 1.0.0
License: MIT

Features:
- Drag & drop image upload
- Drag to reorder images before renaming
- Sort A-Z, Z-A, or reverse order
- Live preview of original vs new names
- Auto-save to ~/Downloads/renamed_images/
- Open folder in system file explorer
- Cross-platform support (Windows, macOS, Linux)

Requirements:
- Python 3.8+
- Flask 3.0+
- See requirements.txt for full dependencies

Usage:
    1. Install dependencies: pip install -r requirements.txt
    2. Run: python app.py
    3. Open: http://localhost:5000
    4. Upload images, enter names, and save!

API Endpoints:
    POST /api/rename       - Rename and save images
    POST /api/open-folder  - Open output folder in explorer
    GET  /api/default-folder - Get default output path
"""

# =============================================================================
# IMPORTS
# =============================================================================

from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
import os
import platform
import subprocess
import re
from datetime import datetime
from pathlib import Path

# =============================================================================
# CONFIGURATION
# =============================================================================

# Application metadata
APP_NAME = "Bulk Image Renamer"
APP_VERSION = "1.0.0"
APP_AUTHOR = "CreatorHub Team"

# Default output folder configuration
# Images will be saved to ~/Downloads/renamed_images/
DEFAULT_OUTPUT_FOLDER = os.path.join(
    os.path.expanduser('~'), 
    'Downloads', 
    'renamed_images'
)

# Maximum file upload size (100MB)
MAX_CONTENT_LENGTH = 100 * 1024 * 1024

# Supported image formats
SUPPORTED_FORMATS = {
    '.jpg', '.jpeg', '.png', '.gif', 
    '.webp', '.bmp', '.tiff', '.svg'
}

# =============================================================================
# FLASK APPLICATION SETUP
# =============================================================================

app = Flask(__name__)
CORS(app)
app.config['MAX_CONTENT_LENGTH'] = MAX_CONTENT_LENGTH

# =============================================================================
# UTILITY FUNCTIONS
# =============================================================================

def get_output_folder():
    """
    Get the output folder path, creating it if necessary.
    
    Returns:
        str: Path to the output folder
    """
    os.makedirs(DEFAULT_OUTPUT_FOLDER, exist_ok=True)
    return DEFAULT_OUTPUT_FOLDER


def sanitize_filename(filename):
    """
    Sanitize a filename by removing or replacing invalid characters.
    
    This ensures the filename is safe for all operating systems.
    
    Args:
        filename (str): The original filename
        
    Returns:
        str: A sanitized filename safe for all filesystems
        
    Examples:
        >>> sanitize_filename("hello world.jpg")
        'hello_world.jpg'
        >>> sanitize_filename("image<>:\"/\\|?*.png")
        'image_________.png'
    """
    # Characters that are invalid in Windows filenames
    invalid_chars = r'[<>:"/\\|?*]'
    
    # Replace invalid characters with underscore
    sanitized = re.sub(invalid_chars, '_', filename)
    
    # Replace multiple underscores with single
    sanitized = re.sub(r'_+', '_', sanitized)
    
    # Remove leading/trailing underscores and spaces
    sanitized = sanitized.strip('_ ')
    
    return sanitized


def validate_image_extension(filename):
    """
    Check if the file has a supported image extension.
    
    Args:
        filename (str): The filename to check
        
    Returns:
        bool: True if extension is supported, False otherwise
    """
    ext = os.path.splitext(filename)[1].lower()
    return ext in SUPPORTED_FORMATS


def get_unique_filepath(folder, filename):
    """
    Generate a unique filepath if file already exists.
    
    Appends a number to the filename if it already exists.
    
    Args:
        folder (str): The folder path
        filename (str): The desired filename
        
    Returns:
        str: A unique filepath that doesn't exist yet
        
    Examples:
        If 'image.jpg' exists, returns path for 'image_1.jpg'
    """
    filepath = os.path.join(folder, filename)
    
    if not os.path.exists(filepath):
        return filepath
    
    # Split name and extension
    name, ext = os.path.splitext(filename)
    counter = 1
    
    # Keep incrementing until we find a unique name
    while os.path.exists(filepath):
        new_filename = f"{name}_{counter}{ext}"
        filepath = os.path.join(folder, new_filename)
        counter += 1
    
    return filepath


def open_folder_in_explorer(folder_path):
    """
    Open a folder in the system's default file explorer.
    
    Works cross-platform:
    - Windows: Uses os.startfile()
    - macOS: Uses 'open' command
    - Linux: Uses 'xdg-open' command
    
    Args:
        folder_path (str): Path to the folder to open
        
    Returns:
        tuple: (success: bool, error_message: str or None)
    """
    # Verify folder exists
    if not os.path.isdir(folder_path):
        return False, f"Folder not found: {folder_path}"
    
    system = platform.system()
    
    try:
        if system == 'Windows':
            # Windows: Use os.startfile
            os.startfile(folder_path)
        elif system == 'Darwin':
            # macOS: Use 'open' command
            subprocess.Popen(['open', folder_path])
        else:
            # Linux and others: Use 'xdg-open'
            subprocess.Popen(['xdg-open', folder_path])
        
        return True, None
        
    except FileNotFoundError as e:
        return False, f"File explorer not found: {str(e)}"
    except PermissionError as e:
        return False, f"Permission denied: {str(e)}"
    except Exception as e:
        return False, f"Unexpected error: {str(e)}"


def parse_names_input(names_raw):
    """
    Parse the raw names input string into a list of clean names.
    
    Handles various input formats:
    - Newline-separated names
    - Empty lines are skipped
    - Whitespace is trimmed
    
    Args:
        names_raw (str): Raw input string with names
        
    Returns:
        list: List of cleaned name strings
    """
    if not names_raw:
        return []
    
    # Split by newline and clean each name
    names = []
    for line in names_raw.split('\n'):
        cleaned = line.strip()
        if cleaned:  # Skip empty lines
            names.append(cleaned)
    
    return names


def log_rename_operation(original_name, new_name, success):
    """
    Log a rename operation for debugging and tracking.
    
    Args:
        original_name (str): Original filename
        new_name (str): New filename
        success (bool): Whether the operation succeeded
    """
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    status = "SUCCESS" if success else "FAILED"
    print(f"[{timestamp}] {status}: {original_name} -> {new_name}")


# =============================================================================
# ROUTE HANDLERS
# =============================================================================

@app.route('/')
def index():
    """
    Render the main application page.
    
    Returns:
        str: Rendered HTML template
    """
    return render_template('index.html')


@app.route('/api/rename', methods=['POST'])
def rename_images():
    """
    Rename and save uploaded images with custom names.
    
    Receives images and names via multipart form data.
    Names should be newline-separated in the 'names' field.
    Images should be in the 'images' field as file uploads.
    
    Request Form Data:
        names (str): Newline-separated list of new names (without extensions)
        images (files): List of image files to rename
    
    Returns:
        JSON response with:
        - success (bool): Whether the operation succeeded
        - count (int): Number of images renamed
        - folder (str): Output folder path
        - files (list): List of new filenames
        
    Error Responses:
        400: Missing images or names
        500: Server error during processing
    """
    try:
        # Parse input
        names_raw = request.form.get('names', '')
        names = parse_names_input(names_raw)
        files = request.files.getlist('images')
        
        # Validate input
        if not files:
            return jsonify({
                'success': False,
                'error': 'No images provided. Please upload at least one image.'
            }), 400
        
        if not names:
            return jsonify({
                'success': False,
                'error': 'No names provided. Please enter at least one name.'
            }), 400
        
        # Determine how many pairs we can process
        pairs = min(len(files), len(names))
        
        if pairs == 0:
            return jsonify({
                'success': False,
                'error': 'No valid image-name pairs to process.'
            }), 400
        
        # Ensure output folder exists
        output_folder = get_output_folder()
        
        # Process each image-name pair
        saved_files = []
        errors = []
        
        for i in range(pairs):
            file = files[i]
            new_name = names[i]
            
            try:
                # Get original extension
                original_ext = os.path.splitext(file.filename)[1].lower()
                
                # Validate extension
                if not validate_image_extension(file.filename):
                    errors.append(f"Unsupported format: {file.filename}")
                    continue
                
                # Sanitize and create new filename
                safe_name = sanitize_filename(new_name)
                new_filename = f"{safe_name}{original_ext}"
                
                # Get unique filepath (avoid overwriting)
                save_path = get_unique_filepath(output_folder, new_filename)
                final_filename = os.path.basename(save_path)
                
                # Save the file
                file.save(save_path)
                saved_files.append(final_filename)
                
                # Log the operation
                log_rename_operation(file.filename, final_filename, True)
                
            except Exception as e:
                error_msg = f"Failed to save {file.filename}: {str(e)}"
                errors.append(error_msg)
                log_rename_operation(file.filename, new_name, False)
        
        # Build response
        response = {
            'success': len(saved_files) > 0,
            'count': len(saved_files),
            'folder': output_folder,
            'files': saved_files
        }
        
        # Include errors if any
        if errors:
            response['errors'] = errors
            response['warning'] = f"{len(errors)} file(s) could not be processed"
        
        return jsonify(response)
        
    except Exception as e:
        print(f"Error in rename_images: {str(e)}")
        return jsonify({
            'success': False,
            'error': f"Server error: {str(e)}"
        }), 500


@app.route('/api/open-folder', methods=['POST'])
def open_folder():
    """
    Open the output folder in the system file explorer.
    
    Request JSON:
        folder (str, optional): Path to folder. Defaults to DEFAULT_OUTPUT_FOLDER.
    
    Returns:
        JSON response with success status
        
    Error Responses:
        404: Folder not found
        500: Failed to open folder
    """
    try:
        # Get folder from request or use default
        data = request.get_json(silent=True) or {}
        folder = data.get('folder', DEFAULT_OUTPUT_FOLDER)
        
        # Validate folder exists
        if not os.path.isdir(folder):
            return jsonify({
                'success': False,
                'error': 'Folder not found'
            }), 404
        
        # Try to open folder
        success, error = open_folder_in_explorer(folder)
        
        if success:
            return jsonify({'success': True})
        else:
            return jsonify({
                'success': False,
                'error': error
            }), 500
            
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/default-folder', methods=['GET'])
def get_default_folder():
    """
    Get the default output folder path.
    
    Returns:
        JSON response with folder path
    """
    return jsonify({
        'folder': DEFAULT_OUTPUT_FOLDER,
        'exists': os.path.isdir(DEFAULT_OUTPUT_FOLDER)
    })


@app.route('/api/health', methods=['GET'])
def health_check():
    """
    Health check endpoint for monitoring.
    
    Returns:
        JSON response with service status
    """
    return jsonify({
        'status': 'healthy',
        'app_name': APP_NAME,
        'version': APP_VERSION,
        'output_folder': DEFAULT_OUTPUT_FOLDER,
        'output_folder_exists': os.path.isdir(DEFAULT_OUTPUT_FOLDER),
        'platform': platform.system()
    })


@app.route('/api/info', methods=['GET'])
def get_info():
    """
    Get application information.
    
    Returns:
        JSON response with app metadata
    """
    return jsonify({
        'name': APP_NAME,
        'version': APP_VERSION,
        'author': APP_AUTHOR,
        'supported_formats': list(SUPPORTED_FORMATS),
        'max_upload_size_mb': MAX_CONTENT_LENGTH / (1024 * 1024)
    })


# =============================================================================
# ERROR HANDLERS
# =============================================================================

@app.errorhandler(413)
def request_entity_too_large(error):
    """
    Handle file too large error.
    
    Returns:
        JSON error response
    """
    max_mb = MAX_CONTENT_LENGTH / (1024 * 1024)
    return jsonify({
        'success': False,
        'error': f'File too large. Maximum size is {max_mb}MB.'
    }), 413


@app.errorhandler(500)
def internal_server_error(error):
    """
    Handle internal server errors.
    
    Returns:
        JSON error response
    """
    return jsonify({
        'success': False,
        'error': 'Internal server error. Please try again.'
    }), 500


# =============================================================================
# MAIN ENTRY POINT
# =============================================================================

if __name__ == '__main__':
    # Print startup banner
    print("\n" + "=" * 60)
    print(f"  {APP_NAME}")
    print(f"  Version {APP_VERSION}")
    print("=" * 60)
    print(f"\n  Output Folder:")
    print(f"    {DEFAULT_OUTPUT_FOLDER}")
    print(f"\n  Supported Formats:")
    print(f"    {', '.join(sorted(SUPPORTED_FORMATS))}")
    print(f"\n  Platform: {platform.system()}")
    print("\n  Open your browser and go to:")
    print("  http://localhost:5000")
    print("\n  Press Ctrl+C to stop the server")
    print("=" * 60 + "\n")
    
    # Ensure output folder exists
    get_output_folder()
    
    # Run the Flask development server
    app.run(debug=True, host='0.0.0.0', port=5000)
