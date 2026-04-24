"""
Image Renamer - Bulk Image Renaming Tool
=========================================
A Flask web application for bulk renaming images with custom names.
Saves renamed files directly to Downloads folder.
"""

from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
import os
import platform
import subprocess

app = Flask(__name__)
CORS(app)
app.config['MAX_CONTENT_LENGTH'] = 100 * 1024 * 1024  # 100MB max

# Default output folder (Downloads/renamed_images)
DEFAULT_OUTPUT = os.path.join(os.path.expanduser('~'), 'Downloads', 'renamed_images')


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/api/rename', methods=['POST'])
def rename_images():
    """
    Receives images + names via multipart form data.
    Saves renamed images as individual files to the output folder.
    """
    names_raw = request.form.get('names', '')
    names = [n.strip() for n in names_raw.split('\n') if n.strip()]
    files = request.files.getlist('images')

    if not files or not names:
        return jsonify({'error': 'Please provide both images and names.'}), 400

    pairs = min(len(files), len(names))

    # Always save to Downloads/renamed_images
    output_folder = DEFAULT_OUTPUT
    os.makedirs(output_folder, exist_ok=True)

    saved_files = []
    for i in range(pairs):
        file = files[i]
        original_ext = os.path.splitext(file.filename)[1]  # .png, .jpg etc.
        new_name = names[i] + original_ext
        save_path = os.path.join(output_folder, new_name)
        file.save(save_path)
        saved_files.append(new_name)

    return jsonify({
        'success': True,
        'count': len(saved_files),
        'folder': output_folder,
        'files': saved_files
    })


@app.route('/api/open-folder', methods=['POST'])
def open_folder():
    """Opens the output folder in the system file explorer."""
    folder = request.json.get('folder', DEFAULT_OUTPUT)
    if not os.path.isdir(folder):
        return jsonify({'error': 'Folder not found'}), 404

    system = platform.system()
    try:
        if system == 'Windows':
            os.startfile(folder)
        elif system == 'Darwin':  # macOS
            subprocess.Popen(['open', folder])
        else:  # Linux
            subprocess.Popen(['xdg-open', folder])
        return jsonify({'success': True})
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/default-folder')
def get_default_folder():
    return jsonify({'folder': DEFAULT_OUTPUT})


if __name__ == '__main__':
    print("\n" + "=" * 50)
    print("  Bulk Image Renamer")
    print("=" * 50)
    print("\n  Open your browser and go to:")
    print("  http://localhost:5000")
    print(f"\n  Files will be saved to:")
    print(f"  {DEFAULT_OUTPUT}")
    print("\n  Press Ctrl+C to stop the server")
    print("=" * 50 + "\n")
    
    app.run(debug=True, host='0.0.0.0', port=5000)
