# pdf-merger

A simple desktop app to combine several PDF files into one, with a
graphical interface (Tkinter).

## How it works

1. Add one or more PDFs from any folder on your computer.
2. Reorder them by dragging with the mouse (a blue line shows where they
   will land when you drop them).
3. Click **Merge PDFs** and choose where to save the result.

No intermediate folders: PDFs come in from wherever they are and the
result goes straight to wherever you choose.

## Requirements

- Python 3.9 or higher (with Tkinter included, standard on Windows).
- Dependencies:

```bash
pip install -r requirements.txt
```

## Usage

```bash
python unir-pdf.py
```

On Windows you can also run `unir_pdfs.bat`, which launches the app
without showing the console window.

## Icon

`generar_icono.py` generates `icono.ico` (using Pillow). You only need to
run it if you want to regenerate the icon:

```bash
python generar_icono.py
```

## Project structure

```
unir-pdf.py        Main application (GUI)
unir_pdfs.bat      Windows launcher without a console window
generar_icono.py   Script to generate the icon
icono.ico          Application icon
requirements.txt   Python dependencies
```
