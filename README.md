# Unir PDF

Aplicación de escritorio para combinar varios archivos PDF en uno solo,
con una interfaz gráfica simple (Tkinter).

## Funcionamiento

1. Añade uno o varios PDFs desde cualquier carpeta de tu equipo.
2. Reordénalos arrastrándolos con el ratón (una línea azul indica dónde
   quedarán al soltar).
3. Pulsa **Unir PDFs** y elige dónde guardar el resultado.

No usa carpetas intermedias: los PDFs entran desde donde estén y el
resultado sale directamente donde tú elijas.

## Requisitos

- Python 3.9 o superior (con Tkinter incluido, estándar en Windows).
- Dependencias:

```bash
pip install -r requirements.txt
```

## Uso

```bash
python unir-pdf.py
```

En Windows también puedes ejecutar `unir_pdfs.bat`, que lanza la
aplicación sin mostrar la ventana de consola.

## Icono

`generar_icono.py` genera `icono.ico` (usa Pillow). Solo es necesario
ejecutarlo si quieres regenerar el icono:

```bash
python generar_icono.py
```

## Estructura

```
unir-pdf.py        Aplicación principal (GUI)
unir_pdfs.bat      Lanzador para Windows sin consola
generar_icono.py   Script para generar el icono
icono.ico          Icono de la aplicación
requirements.txt   Dependencias de Python
```
