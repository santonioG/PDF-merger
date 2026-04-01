from PyPDF2 import PdfMerger
import os
import shutil

carpeta_entrada = "entrada"
carpeta_salida = "salida"
carpeta_procesados = "procesados"

os.makedirs(carpeta_entrada, exist_ok=True)
os.makedirs(carpeta_salida, exist_ok=True)
os.makedirs(carpeta_procesados, exist_ok=True)

archivos = sorted(os.listdir(carpeta_entrada))

# 🔢 PASO 1: Renombrar
contador = 1
archivos_renombrados = []

for archivo in archivos:
    if archivo.endswith(".pdf") and not archivo[:2].isdigit():
        ruta_actual = os.path.join(carpeta_entrada, archivo)

        nuevo_nombre = f"{contador:02d}-{archivo}"
        nueva_ruta = os.path.join(carpeta_entrada, nuevo_nombre)

        os.rename(ruta_actual, nueva_ruta)

        print(f"Renombrado: {archivo} → {nuevo_nombre}")

        archivos_renombrados.append(nuevo_nombre)
        contador += 1

# volver a leer archivos ya renombrados
archivos = sorted(os.listdir(carpeta_entrada))

# 🔗 PASO 2: Unir PDFs
merger = PdfMerger()
pdfs_encontrados = []

for archivo in archivos:
    if archivo.endswith(".pdf"):
        ruta = os.path.join(carpeta_entrada, archivo)
        merger.append(ruta)
        pdfs_encontrados.append(archivo)

if pdfs_encontrados:
    nombre = input("📝 Nombre del archivo final (sin .pdf): ").strip()

    if not nombre:
        nombre = "resultado"

    nombre = nombre.replace(" ", "_")
    ruta_salida = os.path.join(carpeta_salida, f"{nombre}.pdf")

    # evitar sobrescribir
    while os.path.exists(ruta_salida):
        print("⚠️ Ya existe ese nombre")
        nombre = input("📝 Escribe otro nombre: ").strip().replace(" ", "_")
        ruta_salida = os.path.join(carpeta_salida, f"{nombre}.pdf")

    merger.write(ruta_salida)
    merger.close()

    # 📦 PASO 3: mover archivos
    for archivo in pdfs_encontrados:
        origen = os.path.join(carpeta_entrada, archivo)
        destino = os.path.join(carpeta_procesados, archivo)
        shutil.move(origen, destino)

    print("✅ PDF unido creado en /salida/")
    print("📦 Archivos movidos a /procesados/")

else:
    print("⚠️ No hay PDFs en /entrada/")