"""Genera 'icono.ico': logo PDF (fondo rojo, letras blancas) con una
cadena grande en diagonal (esquina inferior izquierda -> superior derecha)."""

from PIL import Image, ImageDraw, ImageFont, ImageFilter

S = 1024
img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
d = ImageDraw.Draw(img)


def font(size):
    for name in ("segoeuib.ttf", "arialbd.ttf", "arial.ttf"):
        try:
            return ImageFont.truetype(name, size)
        except Exception:
            continue
    return ImageFont.load_default()


# ----------------------------------------------------------- badge PDF rojo
m = int(S * 0.08)
d.rounded_rectangle([m, m, S - m, S - m], radius=int(S * 0.14),
                    fill=(211, 47, 47, 255))
# borde rojo más oscuro para dar profundidad
d.rounded_rectangle([m, m, S - m, S - m], radius=int(S * 0.14),
                    outline=(150, 28, 28, 255), width=int(S * 0.012))

f = font(int(S * 0.30))
txt = "PDF"
tb = d.textbbox((0, 0), txt, font=f)
tw, th = tb[2] - tb[0], tb[3] - tb[1]
d.text(((S - tw) / 2 - tb[0], (S - th) / 2 - tb[1]),
       txt, font=f, fill=(255, 255, 255, 255))


# ---------------------------------------------------------------- cadena
PLATA_BORDE = (60, 66, 74, 255)     # contorno oscuro
PLATA = (208, 214, 222, 255)        # cuerpo metálico claro
BRILLO = (245, 248, 252, 235)       # reflejo


def eslabon(capa, cx, cy, largo, ancho, pared, ang):
    """Eslabón (anillo ovalado alargado) girado 'ang' grados."""
    pad = pared * 3
    bw, bh = largo * 2 + pad * 2, ancho * 2 + pad * 2
    ring = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
    rd = ImageDraw.Draw(ring)
    box = [pad, pad, pad + largo * 2, pad + ancho * 2]
    rd.rounded_rectangle(box, radius=ancho, outline=PLATA_BORDE,
                         width=pared + 12)
    rd.rounded_rectangle(box, radius=ancho, outline=PLATA, width=pared)
    rd.arc([box[0] + pared, box[1] + pared, box[2] - pared, box[3] - pared],
           185, 320, fill=BRILLO, width=max(3, pared // 4))
    ring = ring.rotate(ang, resample=Image.BICUBIC, expand=True)
    capa.alpha_composite(ring, (cx - ring.width // 2, cy - ring.height // 2))


# Eje de la cadena: de la esquina inferior izquierda a la superior derecha.
x_ini, y_ini = int(S * 0.16), int(S * 0.84)
x_fin, y_fin = int(S * 0.84), int(S * 0.16)

N = 5                       # nº de eslabones
largo = int(S * 0.135)      # semieje largo
ancho = int(S * 0.072)      # semieje corto
pared = int(S * 0.024)      # grosor del metal
ang_cadena = 45             # dirección general de la cadena

centros = []
for i in range(N):
    t = i / (N - 1)
    cx = int(x_ini + (x_fin - x_ini) * t)
    cy = int(y_ini + (y_fin - y_ini) * t)
    # alternar la orientación para el efecto entrelazado clásico
    ang = ang_cadena if i % 2 == 0 else ang_cadena + 90
    centros.append((cx, cy, ang))

# Sombra de la cadena
sc = Image.new("RGBA", (S, S), (0, 0, 0, 0))
for cx, cy, ang in centros:
    eslabon(sc, cx + 10, cy + 12, largo, ancho, pared, ang)
sombra = Image.composite(Image.new("RGBA", (S, S), (0, 0, 0, 120)),
                         Image.new("RGBA", (S, S), (0, 0, 0, 0)),
                         sc.getchannel("A").filter(ImageFilter.GaussianBlur(9)))
img.alpha_composite(sombra)

# Eslabones
for cx, cy, ang in centros:
    eslabon(img, cx, cy, largo, ancho, pared, ang)


# ----------------------------------------------------------------- guardar
sizes = [(256, 256), (128, 128), (64, 64), (48, 48), (32, 32), (16, 16)]
img.save("icono.ico", format="ICO", sizes=sizes)
img.resize((256, 256), Image.LANCZOS).save("icono_preview.png")
print("icono.ico generado")
