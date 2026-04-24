# ✏️ Bulk Image Renamer

A Flask web application for bulk renaming images with custom names. Features a beautiful dark-themed UI with drag-and-drop support.

![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)
![Flask](https://img.shields.io/badge/Flask-3.0-green.svg)
![License](https://img.shields.io/badge/License-MIT-yellow.svg)

## ✨ Features

- **Bulk Rename**: Rename multiple images at once
- **Drag & Drop**: Easy drag and drop interface
- **Drag to Reorder**: Reorder images by dragging
- **Sort Options**: Sort alphabetically (A-Z, Z-A) or reverse order
- **Live Preview**: See old and new names side by side
- **Auto Extension**: File extensions are preserved automatically
- **Direct Save**: Saves directly to Downloads folder
- **Open Folder**: Quick access to saved files

## 🚀 Quick Start

### 1. Clone the repository

```bash
git clone https://github.com/yourusername/bulk-image-renamer.git
cd image-renamer
```

### 2. Create virtual environment

```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Run the application

```bash
python app.py
```

Open your browser and go to: **http://localhost:5000**

## 📝 Usage

1. **Upload Images**: Drag & drop images or click to browse
2. **Reorder** (optional): Drag images to reorder, or use sort buttons
3. **Enter Names**: Type one name per line in the text area
4. **Preview**: Check the preview table
5. **Save**: Click "Save to Downloads"
6. **Access**: Click "Open Folder" to view saved files

## 🗂️ Project Structure

```
image-renamer/
├── app.py              # Flask backend
├── templates/
│   └── index.html      # Frontend UI (dark theme)
├── static/             # Static files
├── requirements.txt    # Python dependencies
├── .gitignore          # Git ignore rules
└── README.md           # This file
```

## 📁 Output Location

Renamed images are saved to:
```
~/Downloads/renamed_images/
```

## 🎨 UI Features

- **Dark Theme**: Easy on the eyes
- **Responsive**: Works on desktop and mobile
- **Toast Notifications**: Feedback for actions
- **Progress Indicators**: Visual feedback during operations

## 💡 Example

**Input Images:**
- IMG_001.jpg
- IMG_002.jpg
- IMG_003.jpg

**Names (one per line):**
```
apple_fruit
banana_fruit
cherry_fruit
```

**Output:**
- apple_fruit.jpg
- banana_fruit.jpg
- cherry_fruit.jpg

## 📄 License

This project is licensed under the MIT License.

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.
