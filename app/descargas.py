# Mis Tareas. Copyright (c) 2026 bod (Shamuel666z). Licencia MIT: conserva este aviso. https://github.com/Shamuel666z/mis-tareas
"""Baja videos publicos con yt-dlp, uno tras otro, sin congelar la ventana. No sabe nada de la interfaz."""
import os, re, shutil, subprocess, threading
from urllib.parse import urlsplit

SITIOS = "instagram.com facebook.com fb.watch fb.com tiktok.com youtube.com youtu.be".split()
PROGRAMAS = ("yt-dlp.exe", "ffmpeg.exe", "ffprobe.exe")
OCULTO = subprocess.CREATE_NO_WINDOW
NOMBRE = "%(title).90s [%(id)s] "
MODOS = {   # clave: (boton, explicacion, opciones de yt-dlp)
    "max": ("Máxima", "La mejor resolución que haya. Puede salir en webm o mkv.",
            ["-S", "res,fps", "-f", "bv*+ba/b/bv", "-o", NOMBRE + "%(height)sp.%(ext)s"]),
    "editar": ("Para editar", "MP4 H.264 si existe, para abrirlo en el editor. En YouTube suele llegar a 1080p.",
               ["-S", "vcodec:h264,res,fps,acodec:aac", "-f", "bv*+ba/b/bv", "--merge-output-format", "mp4/mkv", "-o", NOMBRE + "%(height)sp editar.%(ext)s"]),
    "audio": ("Solo audio", "Solo el sonido, en m4a.",
              ["-f", "ba[ext=m4a]/ba/b", "-x", "--audio-format", "m4a", "-o", NOMBRE + "audio.%(ext)s"]),
    "imagenes": ("Para Claude", "Muchas fotos del video y todo lo que dicen, escrito. Para que Claude lo entienda.",
                 ["-S", "res:1080,vcodec:h264", "-f", "bv*+ba/b/bv", "--merge-output-format", "mp4/mkv", "-o", NOMBRE + "para Claude.%(ext)s"]),
    "texto": ("Transcripción", "Solo lo que dicen, con el segundo de cada frase. Sale en .txt para leer y en .srt para subtítulos.",
              ["-f", "ba/b", "-o", NOMBRE + "transcripción.%(ext)s"]),
}
LADO = 1568                         # lado mayor de cada JPG: mas grande, Claude lo encoge
LETRA = "C\\:/Windows/Fonts/arialbd.ttf"
ERRORES = (
    (r"private", "El video es privado."),
    (r"sign in|log ?in|cookies|registered users|empty media response", "El sitio pide iniciar sesión. Solo sirven videos públicos."),
    (r"no video|there is no video", "Ese enlace no tiene video."),
    (r"unsupported url", "Ese enlace no lleva a un video."),
    (r"getaddrinfo|timed out|connection|resolve host", "Falló la conexión. Prueba otra vez."),
    (r"no space left", "No queda espacio en el disco."),
    (r"unavailable|not available|removed|404", "El video ya no está disponible."),
)

def ritmo(segundos):
    """Segun lo largo del video: fotos por segundo y momentos por segundo en las hojas, cada uno con su frase."""
    if 0 < segundos <= 90: return 5.0, "cinco por segundo", 2.0, "dos por segundo"
    if segundos <= 600: return 2.0, "dos por segundo", 0.5, "uno cada 2 segundos"
    return 1.0, "una por segundo", 0.2, "uno cada 5 segundos"

def valido(s):
    """Solo https de los cuatro sitios, sin usuario, puerto raro, espacios ni comillas."""
    try:
        u = urlsplit(s)
        sitio = (u.hostname or "").lower()
        return (u.scheme == "https" and u.port in (None, 443) and "@" not in u.netloc and not re.search(r'[\s"\\]', s)
                and any(sitio == x or sitio.endswith("." + x) for x in SITIOS) and len(u.path) > 1)
    except ValueError:
        return False

def explicar(error):
    for patron, texto in ERRORES:
        if re.search(patron, error, re.I):
            return texto
    return "No se pudo bajar. " + re.sub(r"^ERROR:\s*", "", error)[:160]

class Descarga:
    def __init__(self, url, modo, carpeta):
        self.url, self.modo, self.carpeta = url, modo, carpeta
        self.duracion = 0
        self.titulo, self.estado, self.pct, self.detalle, self.archivo = url.split("://")[1][:60], "espera", 0, "En cola", ""
        self.proceso = None

class Descargas:
    def __init__(self, bin):
        self.bin, self.lista = bin, []
        self.candado, self.trabajando = threading.Lock(), False

    def falta(self):
        return [p for p in PROGRAMAS if not os.path.isfile(os.path.join(self.bin, p))]

    def activas(self):
        return [d for d in self.lista if d.estado in ("espera", "bajando")]

    def agregar(self, url, modo, carpeta):
        with self.candado:
            igual = next((d for d in self.activas() if (d.url, d.modo) == (url, modo)), None)
            if igual:
                return igual
            d = Descarga(url, modo, carpeta)
            self.lista.append(d)
            if not self.trabajando:
                self.trabajando = True
                threading.Thread(target=self._trabajar, daemon=True).start()
        return d

    def cancelar(self, d):
        with self.candado:
            if d.estado not in ("espera", "bajando"):
                return
            d.estado, d.detalle = "cancelada", "Cancelada. Si la repites, sigue donde iba."
            p = d.proceso
        if p and p.poll() is None:   # yt-dlp abre hijos (el mismo y ffmpeg): se cierra todo su arbol
            subprocess.run(["taskkill", "/T", "/F", "/PID", str(p.pid)], creationflags=OCULTO, capture_output=True)

    def cancelar_todo(self):
        for d in self.activas()[::-1]:
            self.cancelar(d)

    def _trabajar(self):
        while True:
            with self.candado:
                d = next((d for d in self.lista if d.estado == "espera"), None)
                if not d:
                    self.trabajando = False
                    return
                d.estado, d.detalle = "bajando", "Buscando el video…"
            try:
                self._bajar(d)
            except Exception as e:
                self._fin(d, "error", str(e))

    def _fin(self, d, estado, detalle):
        with self.candado:
            if d.estado == "bajando":
                d.estado, d.detalle = estado, detalle

    def _bajar(self, d):
        falta = self.falta()
        if falta:
            raise RuntimeError("Falta " + ", ".join(falta) + " en " + self.bin)
        os.makedirs(d.carpeta, exist_ok=True)
        node = os.path.join(self.bin, "node.exe")     # YouTube lo necesita; si no esta aqui, se usa el del PC
        orden = [os.path.join(self.bin, "yt-dlp.exe"), "--ignore-config", "--js-runtimes", "node:" + node if os.path.isfile(node) else "node", "--no-playlist", "--max-downloads", "1",
                 "--no-overwrites", "--windows-filenames", "--trim-filenames", "140", "--no-colors", "--encoding", "utf-8",
                 "--ffmpeg-location", self.bin, "--newline", "--progress", "--no-quiet",
                 "--progress-template", "download:@AVANCE|%(progress._percent_str)s|%(progress._speed_str)s|%(progress._eta_str)s|%(info.vcodec)s",
                 "--print", "before_dl:@TITULO|%(title)s", "--print", "before_dl:@DURA|%(duration)s", "--print", "after_move:@ARCHIVO|%(filepath)s",
                 *MODOS[d.modo][2], "--", d.url]
        with self.candado:           # si la cancelaron justo antes, ni arranca
            if d.estado != "bajando":
                return
            d.proceso = p = subprocess.Popen(orden, cwd=d.carpeta, creationflags=OCULTO, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                                             stderr=subprocess.STDOUT, encoding="utf-8", errors="replace")
        error = ""
        with p:
            for l in p.stdout:
                l = l.strip()
                if d.estado != "bajando":
                    continue
                if l.startswith("@AVANCE|"):
                    _, pct, vel, resta, video = (x.strip() for x in l.split("|", 4))
                    m = re.match(r"\d+", pct)
                    if m:
                        d.pct = min(100, int(m[0]))
                        d.detalle = f"{'Audio' if video == 'none' else 'Video'} {d.pct}%" + (f" · {vel}" if "Unknown" not in vel and "N/A" not in vel else "") \
                                    + (f" · faltan {resta}" if re.match(r"[\d:]+$", resta) else "")
                elif l.startswith("@TITULO|"):
                    d.titulo = l.split("|", 1)[1]
                elif l.startswith("@DURA|"):
                    d.duracion = float(l[6:]) if re.fullmatch(r"[\d.]+", l[6:]) else 0
                elif l.startswith("@ARCHIVO|"):
                    d.archivo = l.split("|", 1)[1]
                elif l.startswith(("[Merger]", "[ExtractAudio]")):
                    d.pct, d.detalle = 100, "Juntando todo…"
                elif "ERROR:" in l:
                    error = l
        if p.returncode in (0, 101) and not error and os.path.isfile(d.archivo):   # 101: llego al maximo de un video
            if d.modo == "imagenes":
                return self._imagenes(d)
            if d.modo == "texto":
                return self._texto(d)
            d.pct = 100
            self._fin(d, "lista", f"Listo · {MODOS[d.modo][0]} · {os.path.getsize(d.archivo) / 1048576:.1f} MB")
        else:
            self._fin(d, "error", explicar(error or "yt-dlp terminó sin dejar el archivo."))

    # ---------- video para Claude: fotos, hojas y transcripcion ----------
    def _correr(self, d, orden, carpeta, texto, leer, prioridad=0):
        """Corre un programa y le pasa cada linea a leer(). Devuelve su codigo, o None si cancelaron."""
        with self.candado:
            if d.estado != "bajando":
                return None
            d.pct, d.detalle = 0, texto + "…"
            d.proceso = p = subprocess.Popen(orden, cwd=carpeta, creationflags=OCULTO | prioridad, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                                             stderr=subprocess.STDOUT, encoding="utf-8", errors="replace")
        def avance(segundo):
            if d.duracion and d.estado == "bajando":
                d.pct = min(100, int(segundo * 100 / d.duracion))
                d.detalle = f"{texto} {d.pct}%"
        with p:
            for l in p.stdout:
                leer(l.strip(), avance)
        return p.returncode if d.estado == "bajando" else None

    def _ffmpeg(self, d, video, opciones, carpeta, salida, texto):
        """Devuelve False si cancelaron. Escribe desde la carpeta: un % en su nombre confundiria a ffmpeg."""
        error = []
        def leer(l, avance):
            m = re.match(r"out_time_us=(\d+)", l)
            if m: avance(int(m[1]) / 1e6)
            elif l and "=" not in l: error.append(l)
        codigo = self._correr(d, [os.path.join(self.bin, "ffmpeg.exe"), "-hide_banner", "-loglevel", "error", "-nostats", "-progress", "pipe:1", "-y",
                                  "-i", video, "-sn", *opciones, salida], carpeta, texto, leer)
        if codigo:
            raise RuntimeError(f"Falló al preparar el video ({texto.lower()}). " + " ".join(error)[:160])
        return codigo is not None

    def _medir(self, archivo, que):
        """Pregunta algo a ffprobe y devuelve el texto."""
        return subprocess.run([os.path.join(self.bin, "ffprobe.exe"), "-v", "error", *que, "-of", "csv=p=0", archivo],
                              creationflags=OCULTO, capture_output=True, encoding="utf-8", errors="replace").stdout.strip()

    def _transcribir(self, d, video):
        """[(inicio, fin, texto)], o None si cancelaron. Whisper corre en este PC; nada sale a internet."""
        if not self._medir(video, ["-select_streams", "a", "-show_entries", "stream=index"]):
            return []
        oido = os.path.join(self.bin, "whisper")
        audio = f"audio-{os.getpid()}.wav"      # nombre simple y ruta corta: whisper no entiende rutas con tildes
        frases, error = [], []
        def leer(l, avance):
            m = re.match(r"\[(\d+):(\d+):([\d.]+) --> (\d+):(\d+):([\d.]+)\]\s*(.*)", l)
            if m:
                a, b = (int(m[i]) * 3600 + int(m[i + 1]) * 60 + float(m[i + 2]) for i in (1, 4))
                if m[7]: frases.append((a, b, m[7]))
                avance(b)
            elif "error" in l or "failed" in l:
                error.append(l)
        try:
            if not self._ffmpeg(d, video, ["-vn", "-ac", "1", "-ar", "16000"], oido, audio, "Sacando el audio"):
                return None
            codigo = self._correr(d, [os.path.join(oido, "whisper-cli.exe"), "-m", "modelo.bin" if d.duracion <= 900 else "modelo-rapido.bin", "--vad", "-vm", "voz.bin", "-l", "auto",
                                      "-t", str(max(2, (os.cpu_count() or 4) // 2)), "-bs", "1", "-bo", "1", "-ml", "90", "-sow", "-f", audio],
                                  oido, "Escuchando lo que dicen", leer, subprocess.BELOW_NORMAL_PRIORITY_CLASS)
            if codigo is None:
                return None
            if codigo:
                raise RuntimeError("Falló la transcripción. " + " ".join(error)[:160])
            return frases
        finally:
            try:
                os.remove(os.path.join(oido, audio))
            except OSError:
                pass

    def _texto(self, d):
        """Deja la transcripcion en .txt y .srt, y borra el audio que bajo para sacarla."""
        audio, d.archivo = d.archivo, ""
        frases = self._transcribir(d, audio)
        if frases is None:
            return
        if frases:
            def hora(s, coma=False):
                ms = round(s * 1000)
                h = f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d}"
                return h + f",{ms % 1000:03d}" if coma else h
            base = os.path.splitext(audio)[0]
            with open(base + ".srt", "w", encoding="utf-8-sig") as f:
                f.write("\n".join(f"{i}\n{hora(a, True)} --> {hora(b, True)}\n{t}\n" for i, (a, b, t) in enumerate(frases, 1)))
            with open(base + ".txt", "w", encoding="utf-8-sig") as f:
                f.write(f"{d.titulo}\n{d.url}\n\nCADA FRASE CON SU TIEMPO (horas:minutos:segundos)\n\n"
                        + "\n".join(f"[{hora(a)} a {hora(b)}] {t}" for a, b, t in frases)
                        + "\n\nTEXTO SEGUIDO\n\n" + " ".join(t for _, _, t in frases) + "\n")
            d.archivo, d.pct = base + ".txt", 100
        try:
            os.remove(audio)
        except OSError:
            pass
        if frases: self._fin(d, "lista", f"Listo · Transcripción · {len(frases)} frases")
        else: self._fin(d, "error", "No se detectó voz en el video.")

    def _imagenes(self, d):
        """Deja una carpeta con LEER PRIMERO.md, fotos y hojas. El video se borra al final."""
        video, (r, dicho, rh, dicho_h) = d.archivo, ritmo(d.duracion)
        d.archivo = ""
        fin = os.path.splitext(video)[0]
        obra = fin + " (a medias)"
        dir_fotos, dir_hojas = os.path.join(obra, "fotos"), os.path.join(obra, "hojas")
        shutil.rmtree(obra, ignore_errors=True)
        os.makedirs(dir_fotos)
        os.makedirs(dir_hojas)
        jpg = ["-an", "-pix_fmt", "yuvj420p", "-q:v", "3", "-vf"]
        try:
            # round=up: la foto del segundo N es lo que se ve justo en el segundo N
            if not self._ffmpeg(d, video, jpg + [f"fps={r}:round=up,scale=w='min({LADO},iw)':h='min({LADO},ih)':force_original_aspect_ratio=decrease"],
                                dir_fotos, "%05d.jpg", "Sacando fotos"):
                return
            fotos = sorted(os.listdir(dir_fotos))
            if not fotos:
                raise RuntimeError("El video no dejó ninguna imagen.")
            ancho, alto = map(int, self._medir(os.path.join(dir_fotos, fotos[0]), ["-show_entries", "stream=width,height"]).split(",")[:2])
            cols, filas, celda = (4, 2, 384) if alto > ancho else (3, 3, 512)
            if not self._ffmpeg(d, video, jpg + [f"fps={rh}:round=up,scale={celda}:-2,drawtext=fontfile='{LETRA}':text='%{{pts\\:hms}}':x=8:y=8:fontsize=26:"
                                                 f"fontcolor=white:box=1:boxcolor=black@0.7:boxborderw=6,tile={cols}x{filas}:padding=6:color=white"],
                                dir_hojas, "hoja %03d.jpg", "Armando hojas"):
                return
            hojas = len(os.listdir(dir_hojas))
            for i, n in enumerate(fotos):                      # el nombre dice el momento
                s = i / r
                seg = f"{s % 60:02.0f}" if r <= 1 else f"{int(s * 100 + .001) / 100 % 60:05.2f}"
                os.rename(os.path.join(dir_fotos, n), os.path.join(dir_fotos, f"{i + 1:05d} - {int(s // 60):02d}m{seg}s.jpg"))
            fallo = ""
            try:
                frases = self._transcribir(d, video)
                if frases is None:
                    return
            except (RuntimeError, OSError) as e:               # sin texto, las fotos sirven igual
                frases, fallo = [], str(e)

            hora = lambda s: f"{int(s // 60):02d}:{int(s % 60):02d}"
            hoja = lambda s: min(hojas, int(s * rh) // (cols * filas) + 1)
            foto = lambda s: min(len(fotos), int(s * r) + 1)
            guion = []
            for a, b, texto in frases:
                h = f"hoja {hoja(a):03d}" + (f" a {hoja(b):03d}" if hoja(b) > hoja(a) else "")
                guion.append(f"- **{hora(a)} a {hora(b)}** ({h}, fotos {foto(a):05d} a {foto(b):05d}): {texto}")
            nada = f"No hay transcripción: {fallo}" if fallo else "No se detectó voz en el video."
            with open(os.path.join(obra, "LEER PRIMERO.md"), "w", encoding="utf-8") as f:
                f.write(f"""# {d.titulo}

Esto es un video convertido en imágenes y texto, para entenderlo sin reproducirlo.

- Enlace: {d.url}
- Duración: {hora(d.duracion)} (minutos:segundos)
- Formato: {"vertical" if alto > ancho else "horizontal"}

## Cómo verlo

1. Lee la transcripción de abajo. Cada frase dice en qué hoja y en qué fotos se ve ese momento.
2. Mira las {hojas} imágenes de `hojas`, en orden. Cada una junta hasta {cols * filas} momentos ({dicho_h}), de izquierda a derecha y de arriba abajo, con su tiempo escrito.
3. Para ver un movimiento o un detalle, abre las {len(fotos)} imágenes de `fotos` ({dicho}). El nombre dice el minuto y el segundo.

## Qué dicen y dónde se ve

{chr(10).join(guion) or nada}

## Texto seguido

{" ".join(t for _, _, t in frases) or nada}

La transcripción es automática: puede fallar en nombres propios, marcas y música.
""")
            with self.candado:
                if d.estado != "bajando":
                    return
                destino, n = fin, 2
                while os.path.exists(destino):
                    destino, n = f"{fin} ({n})", n + 1
                os.rename(obra, destino)
                d.archivo, d.pct = destino, 100
                d.estado = "lista"
                d.detalle = f"Listo · {len(fotos)} fotos, {hojas} hoja{'s' * (hojas > 1)} y " + ("texto" if frases else "sin texto: " + ("falló" if fallo else "nadie habla"))
            try:
                os.remove(video)
            except OSError:
                pass
        finally:
            shutil.rmtree(obra, ignore_errors=True)
