"""
Unir PDF - Aplicación de escritorio para combinar archivos PDF.

Funcionamiento:
  1. Añade uno o varios PDFs desde cualquier carpeta de tu equipo.
  2. Reordénalos arrastrándolos con el ratón (una línea azul indica
     dónde quedarán al soltar).
  3. Pulsa "Unir PDFs" y elige dónde guardar el resultado.

No usa carpetas intermedias: los PDFs entran desde donde estén
y el resultado sale directamente donde tú elijas.
"""

import os
import tkinter as tk
from tkinter import filedialog, messagebox

from pypdf import PdfReader, PdfWriter


def activar_nitidez_dpi():
    """Hace la app consciente del DPI en Windows para que no se vea borrosa
    (afecta también a los diálogos del explorador de archivos)."""
    try:
        from ctypes import windll
        try:
            # Per-monitor v2: lo más nítido en pantallas de alta resolución.
            windll.shcore.SetProcessDpiAwareness(2)
        except Exception:
            windll.user32.SetProcessDPIAware()
    except Exception:
        pass  # No es Windows o no se pudo aplicar; seguimos igualmente.


class UnirPDFApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Unir PDF")
        self._aplicar_icono()

        # Escala todo según el DPI real para que se vea nítido y a buen tamaño.
        try:
            ppp = self.root.winfo_fpixels("1i")  # píxeles por pulgada reales
            self.factor = ppp / 96.0
            self.root.tk.call("tk", "scaling", ppp / 72.0)
        except Exception:
            self.factor = 1.0

        self.root.geometry(f"{self._px(640)}x{self._px(560)}")
        self.root.minsize(self._px(520), self._px(460))

        # Rutas completas de los PDFs, en el orden actual de la lista.
        self.rutas = []
        # Estado del arrastre.
        self._arrastrando = None   # índice del elemento agarrado
        self._movido = False       # ¿hubo desplazamiento real?

        self._construir_interfaz()

    def _aplicar_icono(self):
        """Carga 'icono.ico' como icono de la ventana, resolviendo la ruta
        respecto a este archivo para que funcione desde cualquier directorio."""
        ruta_icono = os.path.join(os.path.dirname(os.path.abspath(__file__)), "icono.ico")
        if not os.path.exists(ruta_icono):
            return  # Sin icono no pasa nada: la app sigue funcionando.
        try:
            self.root.iconbitmap(ruta_icono)
        except Exception:
            pass  # En sistemas sin soporte para .ico seguimos sin icono.

    def _px(self, valor):
        """Convierte una medida base (a 96 DPI) en píxeles según la pantalla."""
        return int(valor * self.factor)

    # ------------------------------------------------------------------ UI
    def _construir_interfaz(self):
        # Cabecera
        cabecera = tk.Frame(self.root, bg="#2c3e50")
        cabecera.pack(fill="x")
        tk.Label(
            cabecera,
            text="📄 Unir PDF",
            font=("Segoe UI", 18, "bold"),
            bg="#2c3e50",
            fg="white",
            pady=12,
        ).pack()
        tk.Label(
            cabecera,
            text="Añade tus PDFs y arrástralos para ordenarlos",
            font=("Segoe UI", 9),
            bg="#2c3e50",
            fg="#bdc3c7",
        ).pack(pady=(0, 10))

        # Barra de acciones superior
        barra = tk.Frame(self.root, pady=10)
        barra.pack(fill="x", padx=12)

        tk.Button(
            barra, text="➕ Añadir PDFs", command=self.anadir_pdfs,
            font=("Segoe UI", 10), bg="#27ae60", fg="white",
            activebackground="#1e8449", activeforeground="white",
            relief="flat", padx=12, pady=6, cursor="hand2",
        ).pack(side="left")

        tk.Button(
            barra, text="🗑 Eliminar", command=self.eliminar_seleccionado,
            font=("Segoe UI", 10), bg="#e67e22", fg="white",
            activebackground="#ca6f1e", activeforeground="white",
            relief="flat", padx=12, pady=6, cursor="hand2",
        ).pack(side="left", padx=(8, 0))

        tk.Button(
            barra, text="✖ Vaciar lista", command=self.vaciar_lista,
            font=("Segoe UI", 10), bg="#c0392b", fg="white",
            activebackground="#a93226", activeforeground="white",
            relief="flat", padx=12, pady=6, cursor="hand2",
        ).pack(side="left", padx=(8, 0))

        # Lista de PDFs (con scroll)
        contenedor = tk.Frame(self.root)
        contenedor.pack(fill="both", expand=True, padx=12, pady=(0, 6))

        scrollbar = tk.Scrollbar(contenedor)
        scrollbar.pack(side="right", fill="y")

        self.lista = tk.Listbox(
            contenedor,
            font=("Segoe UI", 10),
            selectmode="single",
            activestyle="none",
            yscrollcommand=scrollbar.set,
            highlightthickness=1,
            highlightbackground="#bdc3c7",
            selectbackground="#3498db",
            selectforeground="white",
        )
        self.lista.pack(side="left", fill="both", expand=True)
        scrollbar.config(command=self.lista.yview)

        # Línea indicadora de posición durante el arrastre (oculta al inicio).
        self.indicador = tk.Frame(self.lista, bg="#2980b9")

        # Arrastrar para reordenar
        self.lista.bind("<Button-1>", self._inicio_arrastre)
        self.lista.bind("<B1-Motion>", self._durante_arrastre)
        self.lista.bind("<ButtonRelease-1>", self._fin_arrastre)

        # Pie: estado + botón unir
        pie = tk.Frame(self.root, pady=10)
        pie.pack(fill="x", padx=12, pady=(0, 12))

        self.estado = tk.Label(
            pie, text="Sin archivos. Pulsa «Añadir PDFs» para empezar.",
            font=("Segoe UI", 9), fg="#7f8c8d", anchor="w",
        )
        self.estado.pack(side="left", fill="x", expand=True)

        tk.Button(
            pie, text="🔗  Unir PDFs", command=self.unir_pdfs,
            font=("Segoe UI", 11, "bold"), bg="#2980b9", fg="white",
            activebackground="#1f618d", activeforeground="white",
            relief="flat", padx=20, pady=8, cursor="hand2",
        ).pack(side="right")

    # -------------------------------------------------------------- acciones
    def anadir_pdfs(self):
        archivos = filedialog.askopenfilenames(
            title="Selecciona uno o varios PDFs",
            filetypes=[("Archivos PDF", "*.pdf")],
        )
        nuevos = 0
        for ruta in archivos:
            if ruta not in self.rutas:
                self.rutas.append(ruta)
                nuevos += 1
        if nuevos:
            self._refrescar_lista()
        self._actualizar_estado()

    def eliminar_seleccionado(self):
        sel = self.lista.curselection()
        if not sel:
            self._actualizar_estado("Selecciona un PDF de la lista para eliminarlo.")
            return
        indice = sel[0]
        del self.rutas[indice]
        self._refrescar_lista()
        if self.rutas:
            nuevo = min(indice, len(self.rutas) - 1)
            self.lista.selection_set(nuevo)
        self._actualizar_estado()

    def vaciar_lista(self):
        if not self.rutas:
            return
        if messagebox.askyesno("Vaciar lista", "¿Quitar todos los PDFs de la lista?"):
            self.rutas.clear()
            self._refrescar_lista()
            self._actualizar_estado()

    def unir_pdfs(self):
        if not self.rutas:
            messagebox.showwarning("Sin archivos", "Añade al menos un PDF antes de unir.")
            return
        if len(self.rutas) == 1:
            if not messagebox.askyesno(
                "Solo un PDF",
                "Solo hay un PDF en la lista. ¿Quieres guardarlo de todos modos?",
            ):
                return

        ruta_salida = filedialog.asksaveasfilename(
            title="Guardar PDF unido como…",
            defaultextension=".pdf",
            filetypes=[("Archivo PDF", "*.pdf")],
            initialfile="resultado.pdf",
        )
        if not ruta_salida:
            return  # cancelado

        writer = PdfWriter()
        fallidos = []
        try:
            for ruta in self.rutas:
                try:
                    reader = PdfReader(ruta)
                    for pagina in reader.pages:
                        writer.add_page(pagina)
                except Exception:
                    fallidos.append(os.path.basename(ruta))

            if len(fallidos) == len(self.rutas):
                messagebox.showerror(
                    "Error",
                    "No se pudo leer ninguno de los PDFs. ¿Están dañados o protegidos?",
                )
                return

            with open(ruta_salida, "wb") as f:
                writer.write(f)
        except Exception as e:
            messagebox.showerror("Error al guardar", f"No se pudo crear el PDF:\n{e}")
            return
        finally:
            writer.close()

        if fallidos:
            messagebox.showwarning(
                "Hecho con avisos",
                "PDF creado, pero se omitieron estos archivos (no se pudieron leer):\n\n"
                + "\n".join(fallidos),
            )
        else:
            messagebox.showinfo(
                "¡Listo!",
                f"PDF unido creado correctamente:\n\n{ruta_salida}",
            )
        self._actualizar_estado(f"Guardado en: {ruta_salida}")

    # ----------------------------------------------------- arrastrar/soltar
    def _inicio_arrastre(self, event):
        self._arrastrando = self.lista.nearest(event.y)
        self._movido = False

    def _durante_arrastre(self, event):
        if self._arrastrando is None:
            return
        self._movido = True
        destino = self._indice_insercion(event.y)
        self._mostrar_indicador(destino)

    def _fin_arrastre(self, event):
        if self._arrastrando is not None and self._movido:
            destino = self._indice_insercion(event.y)
            origen = self._arrastrando
            ruta = self.rutas.pop(origen)
            # Al quitar el origen, los índices posteriores se desplazan.
            if destino > origen:
                destino -= 1
            destino = max(0, min(destino, len(self.rutas)))
            self.rutas.insert(destino, ruta)
            self._refrescar_lista()
            self.lista.selection_clear(0, tk.END)
            self.lista.selection_set(destino)
            self._actualizar_estado()
        self.indicador.place_forget()
        self._arrastrando = None
        self._movido = False

    def _indice_insercion(self, y):
        """Posición (0..n) donde se insertaría el elemento según la altura y."""
        n = self.lista.size()
        if n == 0:
            return 0
        idx = self.lista.nearest(y)
        bbox = self.lista.bbox(idx)
        if bbox is None:
            return idx
        _, by, _, bh = bbox
        # Si el cursor está en la mitad inferior del elemento, va después.
        if y > by + bh / 2:
            return idx + 1
        return idx

    def _mostrar_indicador(self, insert_idx):
        """Dibuja la línea azul justo donde quedará el PDF al soltarlo."""
        n = self.lista.size()
        if n == 0:
            self.indicador.place_forget()
            return
        if insert_idx >= n:
            bbox = self.lista.bbox(n - 1)
            y = (bbox[1] + bbox[3]) if bbox else 0
        else:
            bbox = self.lista.bbox(insert_idx)
            y = bbox[1] if bbox else 0
        grosor = max(2, self._px(3))
        self.indicador.place(x=1, y=y - grosor // 2, relwidth=1.0, height=grosor)
        self.indicador.lift()

    # ------------------------------------------------------------- helpers
    def _refrescar_lista(self):
        seleccion = self.lista.curselection()
        self.lista.delete(0, tk.END)
        for i, ruta in enumerate(self.rutas, start=1):
            self.lista.insert(tk.END, f"  {i:>2}.  {os.path.basename(ruta)}")
        if seleccion:
            idx = min(seleccion[0], len(self.rutas) - 1)
            if idx >= 0:
                self.lista.selection_set(idx)

    def _actualizar_estado(self, mensaje=None):
        if mensaje:
            self.estado.config(text=mensaje)
        elif not self.rutas:
            self.estado.config(text="Sin archivos. Pulsa «Añadir PDFs» para empezar.")
        else:
            n = len(self.rutas)
            self.estado.config(
                text=f"{n} PDF{'s' if n != 1 else ''} en la lista · arrástralos para ordenar"
            )


def main():
    activar_nitidez_dpi()
    root = tk.Tk()
    UnirPDFApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
