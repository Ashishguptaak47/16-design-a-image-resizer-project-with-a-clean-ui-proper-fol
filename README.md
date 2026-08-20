# Modern Image Resizer

A clean, lightweight Python desktop application for single and batch image resizing with format conversion and aspect ratio preservation.

## Features

- 🖼️ **Single & Batch Processing**: Resize individual images or entire batches simultaneously.
- 📐 **Smart Resizing**: Resize by custom dimensions (Width/Height), aspect ratio preservation, or percentage scaling.
- ⚙️ **Presets**: Quick resize presets for common standard resolutions (1080p FHD, 720p HD, 4K UHD, Social Media, etc.).
- 🔄 **Format Conversion**: Convert images to JPEG, PNG, WEBP, or BMP format on output.
- 🎚️ **Quality Control**: Adjust JPEG/WEBP compression quality slider.
- 📊 **Progress Log**: Real-time batch processing status and progress bar UI.

## Project Structure

```text
.
├── app/
│   ├── __init__.py
│   ├── resizer.py    # Processing logic with Pillow
│   ├── ui.py         # Tkinter modern interface
│   └── utils.py      # Dimension calculation & file utilities
├── tests/
│   └── test_main.py  # Automated unit tests
├── main.py           # Application entry point
├── requirements.txt  # Dependencies
└── README.md
```

## Installation & Setup

1. Ensure Python 3.8+ is installed.
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Usage

Launch the GUI application:
```bash
python main.py
```

## Running Tests

Run the test suite using pytest:
```bash
pytest
```
