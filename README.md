# ZenGen

ZenGen is an open-source, minimalist writing app for people who want to write without distractions.

![ZenGen screenshot](docs/screenshot.png)

## Features

- Minimal GTK4 text editor
- Open `.txt` and `.md` files
- Save and Save As (`.txt`, `.md`)
- Keyboard shortcuts: `Ctrl+O` (Open), `Ctrl+S` (Save), `Ctrl+Shift+S` (Save As)
- Shows the current file name in the window title

## Requirements

- Python 3
- GTK 4
- PyGObject (`gi`)

On Linux, install GTK4 and PyGObject using your distribution packages.

## Run

From the project root:

```bash
python3 src/zengen/main.py
```

## Project Structure

```text
.
├── README.md
├── src/
│   └── zengen/
│       ├── main.py         # App entry point
│       ├── window.py       # Main window and UI actions
│       └── file_service.py # File load/save helpers
└── docs/
    └── screenshot.png      # App screenshot (add yours here)
```

## Project Status

ZenGen currently implements the first MVP: a simple plain-text editor with open/save support for `.txt` and `.md` files.
