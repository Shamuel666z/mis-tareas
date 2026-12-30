# Mis Tareas. Copyright (c) 2026 bod (Shamuel666z). Licencia MIT: conserva este aviso. https://github.com/Shamuel666z/mis-tareas
"""Hace el video del ropero: todas las cosas, una por una, con musiquita. No graba la pantalla: dibuja cada cuadro aparte.
Uso:  python pruebas\\grabar_ropero.py      Necesita Python con Pillow. Deja "Ropero del cuy.mp4" en la carpeta del proyecto."""
import array, math, os, random, subprocess, sys, tempfile, tkinter as tk, wave
from PIL import Image, ImageColor, ImageDraw, ImageFont
sys.dont_write_bytecode = True
RAIZ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, os.path.join(RAIZ, "app"))
import muneco, ropero
from muneco import E

FPS, CADA = 30, 17                 # cuadros por segundo; cuadros que dura cada cosa
AN, AL = 1920, 1080
FONDO, TARJETA, NARANJA, TEXTO, SUAVE = "#18222b", "#23313c", "#ffa552", "#f8f0e0", "#9fb1b8"
letra = lambda n, t: ImageFont.truetype(f"C:/Windows/Fonts/{n}.ttf", t)
GRANDE, MEDIA, CHICA = letra("segoeuib", 64), letra("segoeuib", 34), letra("segoeui", 28)
fotos = {}

def foto(im):
    """PhotoImage a imagen de Pillow, una sola vez."""
    if str(im) not in fotos:
        with tempfile.TemporaryDirectory() as d:
            r = os.path.join(d, "x.png")
            im.write(r, format="png")
            fotos[str(im)] = im, Image.open(r).convert("RGBA").copy()
    return fotos[str(im)][1]

class Camara(muneco.Escena):
    """La misma cocina de la app, pero pinta en una imagen."""
    def after(self, *a): pass
    def delete(self, *a): self.hoja = Image.new("RGBA", (400, 160))
    def itemconfig(self, *a, **k): pass
    def create_image(self, x, y, image, anchor="nw", **k):
        f = foto(image)
        if anchor == "s": x, y = x - f.width // 2, y - f.height
        self.hoja.paste(f, (int(x), int(y)), f)
    def create_rectangle(self, a, b, c, d, fill, **k):
        if c > a and d > b: ImageDraw.Draw(self.hoja).rectangle((a, b, c - 1, d - 1), fill=fill)
    def cuadro(self, puesto, pose="pie", sube=0):
        self.habla, self.pintado = 0, None
        self.dibujar(pose, sube, [])
        return self.hoja.convert("RGB")

v = tk.Tk()
v.withdraw()
e = Camara(v)
e.x = e.meta = 38
e.izq = False
muestras = {k: foto(muneco.muestra(k)) for k in ropero.COSAS}
ZONAS = {"cabeza": (88, 28, 308, 160), "cuerpo": (88, 28, 308, 160), "cara": (88, 28, 308, 160)}
orden = {t: sorted((k for k, c in ropero.COSAS.items() if c[0] == t), key=lambda k: (k not in ropero.NUEVAS, abs(ropero.COSAS[k][2]))) for t, _ in ropero.TIPOS}
PINTAS = [
    ("El hechicero", dict(cabeza="peloblanco", cara="venda", cuerpo="uniforme", mesa="mhechizos", cama="cmaldita", casa="csantuario", piso="avacio", nevera="dedo")),
    ("El entrenador", dict(cabeza="entrenador", cuerpo="chaqueta", mesa="mcentro", cama="cbola", casa="centro", piso="abolas", nevera="raton")),
    ("El minero", dict(cabeza="minero", cuerpo="diamante", mesa="mcubo", cama="ccubo", casa="tierra", piso="apasto", nevera="pico")),
    ("El andino", dict(cabeza="chullo", cuerpo="ponchorojo", cara="bufanda", mesa="mtelar", cama="candina", casa="templo", piso="aandina", nevera="llama")),
    ("El gamer", dict(cabeza="audifonos", cuerpo="neon", cara="pixel", mesa="mgamer", cama="cneon", casa="arcade", piso="aarcade", nevera="consola"))]
total = len(ropero.COSAS)

def pagina(escena, zona, arriba, abajo, tira=(), actual=-1, cuenta="", salto=0.0):
    p = Image.new("RGB", (AN, AL), FONDO)
    d = ImageDraw.Draw(p)
    f = escena.crop(zona) if zona else escena
    ancho, alto = (1100, 660) if zona else (1600, 640)
    f = f.resize((ancho, alto), 0)
    x, y = (AN - ancho) // 2, 120
    d.rectangle((x - 8, y - 8, x + ancho + 7, y + alto + 7), fill="#4a2817")
    p.paste(f, (x, y))
    d.text((x, 38), arriba, font=MEDIA, fill=NARANJA)
    if cuenta: d.text((x + ancho, 42), cuenta, font=CHICA, fill=SUAVE, anchor="ra")
    d.text((AN // 2, 845 - int(14 * salto)), abajo, font=GRANDE, fill=TEXTO, anchor="mm")
    for i in range(-5, 6):
        j = actual + i
        if 0 <= j < len(tira):
            cx, m = AN // 2 + i * 160, muestras[tira[j]]
            d.rectangle((cx - 72, 910, cx + 72, 1040), fill=NARANJA if i == 0 else TARJETA)
            if i == 0: d.rectangle((cx - 66, 916, cx + 66, 1034), fill="#2e3f4b")
            z = 2 if m.width * 2 <= 128 and m.height * 2 <= 112 else 1
            m = m.resize((m.width * z, m.height * z), 0)
            p.paste(m, (cx - m.width // 2, 975 - m.height // 2), m)
    return p

golpes = []                        # cuadro en que cambia algo, para el sonido
def cuadros():
    n = 0
    def mover():
        e.t += 1 if n % 5 == 0 else 0
    e.fondo(10)
    e.vestir({})
    for i in range(FPS * 2):
        mover()
        yield pagina(e.cuadro({}, ("tecla1", "tecla2")[i // 6 % 2], (0, 1)[i // 6 % 2]), None, "Mis Tareas", "El ropero del cuy", cuenta=f"{total} cosas")
        n += 1
    c = 0
    for t, nombre in ropero.TIPOS:
        e.fondo({"mesa": 17, "cama": 22, "casa": 22}.get(t, 10))
        for i, k in enumerate(orden[t]):
            c += 1
            e.vestir({t: k})
            golpes.append(n)
            for j in range(CADA):
                mover()
                yield pagina(e.cuadro({}, "parpadeo" if 9 < j < 13 and i % 4 == 0 else "pie", 1 if j < 4 else 0), ZONAS.get(t), nombre, ropero.COSAS[k][1], orden[t], i, f"{c} de {total}", max(0, 1 - j / 5))
                n += 1
    for i, (nombre, puesto) in enumerate(PINTAS):
        e.fondo((22, 10, 10, 17, 22)[i])
        e.vestir(puesto)
        golpes.append(n)
        for j in range(FPS * 2):
            mover()
            yield pagina(e.cuadro({}, ("tecla1", "tecla2")[j // 6 % 2], (0, 1, 2, 1)[j // 5 % 4]), None, "Todo junto", nombre, salto=max(0, 1 - j / 5))
            n += 1

def musica(ruta, segundos):
    """Melodia de consola vieja, inventada aqui, y un golpecito en cada cambio."""
    R = 22050
    s = array.array("f", [0.0]) * int(R * segundos)
    def nota(t, f, dura, fuerza, cuadrada=True):
        a = int(t * R)
        for i in range(min(int(dura * R), len(s) - a)):
            x = f * i / R % 1
            s[a + i] += fuerza * (1 - i / (dura * R)) * ((1 if x < .25 else -1) if cuadrada else 4 * abs(x - .5) - 1)
    hz = lambda m: 440 * 2 ** ((m - 69) / 12)
    azar, paso = random.Random(3), 60 / 132 / 2
    escala = [69, 72, 74, 76, 79, 81, 84]
    frase = [azar.choice(escala) for _ in range(16)]
    for i in range(int(segundos / paso)):
        raiz = (45, 41, 48, 43)[i // 16 % 4]
        if i % 2 == 0: nota(i * paso, hz(raiz + (12 if i % 4 else 0)), paso * 1.6, .16, False)
        if i % 16 not in (3, 7, 11, 15): nota(i * paso, hz(frase[(i + i // 32 * 5) % 16]), paso * .9, .05)
    for g in golpes: nota(g / FPS, hz(88), .05, .09); nota(g / FPS + .04, hz(95), .08, .09)
    fin = int(R * 1.5)
    for i in range(fin): s[-1 - i] *= i / fin
    with wave.open(ruta, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(R)
        w.writeframes(array.array("h", (int(max(-1, min(1, x)) * 30000) for x in s)).tobytes())

ff = os.path.join(RAIZ, "app", "herramientas", "ffmpeg.exe")
salida = os.path.abspath(os.path.join(RAIZ, "Ropero del cuy.mp4"))
with tempfile.TemporaryDirectory() as d:
    mudo, son = os.path.join(d, "mudo.mp4"), os.path.join(d, "son.wav")
    p = subprocess.Popen([ff, "-hide_banner", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{AN}x{AL}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "fast", "-crf", "17", "-pix_fmt", "yuv420p", mudo], stdin=subprocess.PIPE)
    n = 0
    for f in cuadros():
        p.stdin.write(f.tobytes())
        n += 1
    p.stdin.close()
    assert p.wait() == 0
    musica(son, n / FPS)
    subprocess.run([ff, "-hide_banner", "-loglevel", "error", "-y", "-i", mudo, "-i", son, "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", salida], check=True)
print(salida, f"{n / FPS:.0f} segundos")
