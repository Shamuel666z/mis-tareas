# Mis Tareas. Copyright (c) 2026 bod (Shamuel666z). Licencia MIT: conserva este aviso. https://github.com/Shamuel666z/mis-tareas
"""Mis tareas: cuadrito siempre visible, con tareas editables, fechas, cortes de video y un cuy que come papa."""
import calendar, ctypes, datetime, json, os, re, subprocess, sys, threading, time, tkinter as tk, uuid, webbrowser
from ctypes import wintypes
from tkinter import filedialog

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
PRUEBA = os.environ.get("TAREAS_PRUEBA")          # lista de prueba, para no tocar la real
LISTA = PRUEBA or os.path.join(AQUI, "tareas.json")
if not os.path.exists(LISTA):                     # instalada: las tareas van en su carpeta datos
    if not PRUEBA: LISTA = os.path.join(AQUI, "datos", "tareas.json")
    os.makedirs(os.path.dirname(LISTA) or ".", exist_ok=True)
ICONO = os.path.join(AQUI, "cuy.ico")
TITULO, APP_ID = ("Mis tareas (prueba)", "bod.MisTareas.Prueba") if PRUEBA else ("Mis tareas", "bod.MisTareas")
MIAS, ESPERA, IDEAS = "MIS TAREAS", "ESPERANDO", "IDEAS PARA VIDEOS"
FONDO, TARJETA, CAMPO, TEXTO, SUAVE = "#18222b", "#23313c", "#2e3f4b", "#f8f0e0", "#9fb1b8"
NARANJA, ROJO, VERDE, TINTA = "#ffa552", "#ff7d6b", "#86d3a2", "#2a1a0c"
ALERTA, TARJETA_ROJA = "#e5383b", "#5c2229"      # lo urgente y lo atrasado
MESES = "ENE FEB MAR ABR MAY JUN JUL AGO SEP OCT NOV DIC".split()
MESES_L = "enero febrero marzo abril mayo junio julio agosto septiembre octubre noviembre diciembre".split()
DIAS = "LUNES MARTES MIÉRCOLES JUEVES VIERNES SÁBADO DOMINGO".split()

# Una sola ventana: si ya esta abierta, se trae al frente.
k32 = ctypes.WinDLL("kernel32", use_last_error=True)
u32 = ctypes.WinDLL("user32")
u32.FindWindowW.restype = ctypes.c_void_p
u32.ShowWindow.argtypes = [ctypes.c_void_p, ctypes.c_int]
u32.SetForegroundWindow.argtypes = [ctypes.c_void_p]
candado = k32.CreateMutexW(None, False, APP_ID)
if ctypes.get_last_error() == 183:
    h = u32.FindWindowW(None, TITULO)
    if h:
        u32.ShowWindow(h, 9)
        u32.SetForegroundWindow(h)
    sys.exit()
ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(APP_ID)
import ayudas, postales, ropero
from muneco import Escena, CuyNota, muestra, AN, E
from descargas import Descargas, MODOS, valido

hoy = datetime.date.today

# ---------- datos ----------
def completar(t):
    """Pone los campos que falten. Entiende listas viejas con 'JUEVES 24 DIC' en vez de fecha."""
    for k, x in dict(dia=MIAS, cliente="", nota="", link="", cortes="", repite="", hecho=False, urgente=False, dificil=False).items():
        if not isinstance(t.get(k), type(x)): t[k] = x
    t.setdefault("id", uuid.uuid4().hex[:8])
    if not isinstance(t.get("fecha"), str):
        t["fecha"] = ""
        m = re.search(r"\b(\d{1,2}) (%s)" % "|".join(MESES), t["dia"].upper())
        if m:
            h = hoy()
            try:
                f = datetime.date(h.year, MESES.index(m[2]) + 1, int(m[1]))
                if (h - f).days > 180: f = f.replace(year=h.year + 1)
                t["fecha"] = f.isoformat()
            except ValueError:
                pass
    return t

def cargar():
    return [completar(t) for t in ayudas.leer_lista(LISTA)]

def abrir_lista():
    """(tareas, aviso). Si la lista esta danada o no esta, abre la copia buena mas nueva. La danada se guarda aparte."""
    for intento in range(5):
        try:
            return cargar(), ""
        except FileNotFoundError:
            break
        except ValueError:
            os.replace(LISTA, f"{os.path.splitext(LISTA)[0]}.dañada-{datetime.datetime.now():%Y-%m-%d-%H%M%S}.json")
            break
        except OSError:                               # otro programa la tiene ocupada un momento
            if intento == 4: raise
            time.sleep(.4)
    else:
        raise OSError(LISTA)
    datos, dia = ayudas.recuperar(LISTA)
    with open(LISTA, "w", encoding="utf-8") as f:
        json.dump(datos or [], f, ensure_ascii=False, indent=2)
    if datos is not None: return cargar(), f"La lista falló. Abrí la copia del {int(dia[8:])} {MESES[int(dia[5:7]) - 1].lower()}."
    return [], "La lista falló y no había copia. La dañada quedó guardada." if any(".dañada-" in n for n in os.listdir(os.path.dirname(LISTA) or ".")) else ""

def guardar():
    global leido
    tmp = LISTA + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(tareas, f, ensure_ascii=False, indent=2)
        f.flush()
        os.fsync(f.fileno())                          # que un apagon no la deje a medias
    os.replace(tmp, LISTA)
    leido = os.path.getmtime(LISTA)
    ayudas.respaldar(LISTA, hoy())

def actualizar():
    """Lee tareas.json si lo cambiaron desde fuera."""
    global tareas, leido
    try:
        m = os.path.getmtime(LISTA)
        if m != leido:
            tareas, leido = cargar(), m
            return True
    except (OSError, ValueError):
        pass
    return False

def buscar(i):
    return next((t for t in tareas if t["id"] == i), None)

def fecha_de(t):
    try:
        return datetime.date.fromisoformat(t["fecha"]) if t["fecha"] else None
    except ValueError:
        return None

def es_urgente(t):
    """Atrasada, o marcada como urgente al editarla."""
    f = fecha_de(t)
    return not t["hecho"] and bool(t["urgente"] or (f and f < hoy()))

def poner_cuando(t, cuando):
    """cuando: una fecha, o MIAS / ESPERA / IDEAS."""
    if isinstance(cuando, datetime.date):
        t["fecha"] = cuando.isoformat()
        t["dia"] = f"{DIAS[cuando.weekday()]} {cuando.day} {MESES[cuando.month - 1]}"
    else:
        t["fecha"], t["dia"] = "", cuando

def grupo(t):
    """(orden, titulo, color) de la seccion donde va la tarea."""
    f = fecha_de(t)
    if f:
        d = (f - hoy()).days
        corta = f"{DIAS[f.weekday()].capitalize()} {f.day} {MESES[f.month - 1].lower()}"
        if d < 0:  return (0, f.toordinal()), f"Atrasada · {corta}", ROJO
        if d == 0: return (1, 0), f"Hoy · {corta}", NARANJA
        if d == 1: return (1, 1), f"Mañana · {corta}", VERDE
        return (1, d), corta, VERDE
    n = {MIAS: 2, ESPERA: 3, IDEAS: 5}.get(t["dia"], 4)
    return (n, t["dia"] if n == 4 else ""), {MIAS: "Sin fecha", ESPERA: "Esperando respuesta", IDEAS: "Ideas para videos"}.get(t["dia"], t["dia"].capitalize()), SUAVE

def fecha_corta(f):
    d = (f - hoy()).days
    return "Hoy" if d == 0 else "Mañana" if d == 1 else f"{DIAS[f.weekday()].capitalize()} {f.day} {MESES[f.month - 1].lower()}"

def tarea_escrita(texto, defecto, nota=""):
    """Crea una tarea con lo que se escribio: saca sola la fecha, la urgencia y la repeticion."""
    r = ayudas.interpretar(texto, hoy())
    t = completar({"cliente": r["nombre"], "nota": nota, **{k: r[k] for k in ("link", "urgente", "dificil", "repite")}})
    poner_cuando(t, {None: defecto, "sin": MIAS, "idea": IDEAS}.get(r["cuando"], r["cuando"]))
    return t

def resumen(t):
    f = fecha_de(t)
    return " · ".join([fecha_corta(f) if f else "Idea" if t["dia"] == IDEAS else "Sin fecha"] + ["Urgente"] * t["urgente"] + ["Difícil"] * t["dificil"]
                      + [ayudas.decir_repite(t["repite"])] * bool(t["repite"]))

# ---------- lo que se deja oculto ----------
VISTA = os.path.splitext(LISTA)[0] + ".vista.json"

def leer_vista():
    try:
        with open(VISTA, encoding="utf-8") as f:
            return set(json.load(f))
    except (OSError, ValueError):
        return set()

# ---------- ventana ----------
v = tk.Tk()
v.title(TITULO)
v.iconbitmap(default=ICONO)
v.attributes("-topmost", True)
v.resizable(False, False)
v.configure(bg=FONDO)
ANCHO = AN * E
tareas, aviso_inicial = abrir_lista()
leido = os.path.getmtime(LISTA)
ayudas.respaldar(LISTA, hoy())
cambiados, solo_urgentes, abiertas, ver_hechas, editando, borrada, dia_pintado = leer_vista(), False, set(), False, False, None, hoy()

def letrero(p, texto, tam=10, color=TEXTO, fondo=None, peso="normal", **k):
    return tk.Label(p, text=texto, bg=fondo or p["bg"], fg=color, font=("Segoe UI", tam, peso), **k)

def boton(p, texto, accion, color=TEXTO, fondo=CAMPO, tam=9, padx=9, pady=4):
    b = letrero(p, texto, tam, color, fondo, "bold", cursor="hand2", padx=padx, pady=pady)
    b.bind("<Button-1>", lambda e: accion())
    return b

def esquinas(f, fondo=FONDO):
    """Muerde las esquinas para que se vean de pixel."""
    for x, y, a in ((0, 0, "nw"), (1, 0, "ne"), (0, 1, "sw"), (1, 1, "se")):
        tk.Frame(f, bg=fondo, width=4, height=4).place(relx=x, rely=y, anchor=a, bordermode="outside")

def casilla(marcada):
    c = NARANJA if not marcada else VERDE
    im = tk.PhotoImage(width=9, height=9)
    for a in ((1, 0, 8, 1), (1, 8, 8, 9), (0, 1, 1, 8), (8, 1, 9, 8)):
        im.put(c, to=a)
    if marcada:
        im.put(c, to=(1, 1, 8, 8))
        for x, y in ((2, 4), (3, 5), (4, 4), (5, 3), (6, 2), (3, 6), (4, 5), (5, 4), (6, 3), (2, 5)):
            im.put(TINTA, (x, y))
    return im.zoom(2, 2)

VACIA, MARCADA = casilla(False), casilla(True)
escena = Escena(v)
escena.pack()
arriba = tk.Frame(v, bg=FONDO)
arriba.pack(fill="x", padx=12, pady=(7, 1))
titulo = tk.Label(arriba, bg=FONDO, fg=TEXTO, font=("Montserrat SemiBold", 12), anchor="w")
titulo.pack(side="left")
mandos = tk.Frame(arriba, bg=FONDO)
mandos.pack(side="right")

franja = tk.Frame(v, bg=ALERTA, cursor="hand2")
franja_n = letrero(franja, "", 10, "#ffffff", peso="bold", anchor="w", padx=9, pady=3)
franja_n.pack(side="left")
franja_v = letrero(franja, "", 9, "#ffffff", peso="bold", padx=9)
franja_v.pack(side="right")
for w in (franja, franja_n, franja_v):
    w.bind("<Button-1>", lambda e: ver_urgentes())
esquinas(franja)

# El reloj de la maleta: solo sale cuando el cuy esta por irse, o ya se fue.
reloj = tk.Frame(v, bg="#ffd45c", cursor="hand2")
reloj_n = letrero(reloj, "", 9, TINTA, peso="bold", anchor="w", padx=9, pady=4)
reloj_n.pack(side="left")
reloj_v = letrero(reloj, "", 10, TINTA, peso="bold", padx=9)
reloj_v.pack(side="right")
for w in (reloj, reloj_n, reloj_v):
    w.bind("<Button-1>", lambda e: ver_postales())
esquinas(reloj)

zona = tk.Frame(v, bg=FONDO)
zona.pack(fill="both")
lienzo = tk.Canvas(zona, bg=FONDO, width=ANCHO, height=10, highlightthickness=0, bd=0)
lienzo.pack()
cuerpo = tk.Frame(lienzo, bg=FONDO)
lienzo.create_window(12, 0, window=cuerpo, anchor="nw", width=ANCHO - 24)
barra = tk.Frame(zona, bg=CAMPO, width=4)
pie = tk.Frame(v, bg=FONDO)
pie.pack(fill="x", padx=12, pady=(6, 9))

aviso = letrero(pie, "", 9, NARANJA, peso="bold", cursor="hand2", anchor="w")

def avisar(texto):
    """Linea de 'Borrada. Deshacer' encima del campo de agregar; solo ocupa sitio cuando hace falta."""
    aviso.config(text=texto)
    if texto: aviso.pack(fill="x", pady=(0, 4), before=fila)
    else: aviso.pack_forget()

fijos = []      # partes del ropero que no se mueven con la rueda

def mover_barra(*_):
    a, b = lienzo.yview()
    if b - a < .999:
        barra.place(x=ANCHO - 6, rely=a, relheight=b - a)
    else:
        barra.place_forget()

def ajustar():
    """La ventana crece con la lista, pero nunca se sale de la pantalla."""
    v.update_idletasks()
    alto = cuerpo.winfo_reqheight()
    otros = escena.winfo_reqheight() + arriba.winfo_reqheight() + 8 + (franja.winfo_reqheight() + 7 if franja.winfo_manager() else 0) + (0 if editando else pie.winfo_reqheight() + 15) + sum(f.winfo_reqheight() for f in fijos) + (reloj.winfo_reqheight() + 6 if reloj.winfo_manager() else 0)
    tope = v.winfo_screenheight() - 100 - otros
    lienzo.config(height=min(alto, tope if editando and not fijos else min(tope, 400)), scrollregion=(0, 0, ANCHO, alto))
    v.update_idletasks()
    mover_barra()
    if v.winfo_ismapped() and v.state() == "normal":
        abajo = v.winfo_y() + v.winfo_height() + 32
        if abajo > v.winfo_screenheight() - 48:
            v.geometry(f"+{v.winfo_x()}+{max(0, v.winfo_screenheight() - 48 - v.winfo_height() - 32)}")

def rueda(e):
    if cuerpo.winfo_reqheight() > lienzo.winfo_height():
        lienzo.yview_scroll(-1 if e.delta > 0 else 1, "units")
        mover_barra()

lienzo.config(yscrollincrement=30)
v.bind_all("<MouseWheel>", rueda)

# ---------- la despensa del cuy ----------
# Cada tarea hecha da una papa y 5 monedas; una dificil, una mazorca y 12. La primera del dia, 5 mas.
# Con las monedas se compra en el ropero (ropero.py). Lo ganado no se pierde nunca.
DESPENSA = os.path.splitext(LISTA)[0] + ".cuy.json"
despensa = {"papas": 3, "mazorcas": 1, "racha": 0, "mejor": 0, "ultimo": "", "monedas": 30, "tengo": [], "puesto": {},
            "hecha": 0.0, "aviso": 0.0, "fuera": 0.0, "postal": 0.0, "postales": []}
try:
    with open(DESPENSA, encoding="utf-8") as f:
        despensa.update({k: x for k, x in json.load(f).items() if type(x) is type(despensa.get(k))})
except (OSError, ValueError, AttributeError):
    pass
despensa["tengo"] = [k for k in ropero.COSAS if k in despensa["tengo"]]
def existe(p):
    try:
        return bool(postales.leer(p[0])) and float(p[1]) >= 0
    except (KeyError, IndexError, ValueError, TypeError):
        return False
despensa["postales"] = [p for p in despensa["postales"] if existe(p)]
despensa["puesto"] = {t: k for t, k in despensa["puesto"].items() if isinstance(k, str) and k in ropero.COSAS and ropero.COSAS[k][0] == t}
COMIDA = {"papa": "papas", "sopa": "papas", "arepa": "mazorcas", "mazorca": "mazorcas"}

def guardar_despensa():
    try:
        with open(DESPENSA, "w", encoding="utf-8") as f:
            json.dump(despensa, f)
    except OSError:
        pass

def regalar():
    """Entrega lo que se gana por dias seguidos. Devuelve lo nuevo."""
    nuevo = [k for n, k in ropero.RACHAS if despensa["mejor"] >= n and k not in despensa["tengo"]]
    for k in nuevo:
        despensa["tengo"].append(k)
        despensa["puesto"][ropero.COSAS[k][0]] = k
    return nuevo

def vestir():
    regalar()
    escena.vestir(despensa["puesto"])

def premiar(t):
    """Da la comida de una tarea hecha, una sola vez. Devuelve lo que dice el cuy."""
    if t.get("premio"): return ""
    t["premio"] = True
    despensa["hecha"], despensa["aviso"] = time.time(), 0.0
    despensa["mazorcas" if t["dificil"] else "papas"] += 1
    h, plata = hoy(), 12 if t["dificil"] else 5
    primera, regalo = despensa["ultimo"] != h.isoformat(), ""
    if primera: plata += 5
    despensa["monedas"] += plata
    if primera:
        despensa["racha"] = despensa["racha"] + 1 if despensa["ultimo"] == (h - datetime.timedelta(1)).isoformat() else 1
        despensa["ultimo"] = h.isoformat()
        if despensa["racha"] > despensa["mejor"]:
            despensa["mejor"] = despensa["racha"]
            regalo = next((f"¡{despensa['mejor']} días seguidos! {ropero.COSAS[k][1]}" for k in regalar()), "")
    guardar_despensa()
    vestir()
    return regalo or f"¡{'Mazorca' if t['dificil'] else 'Papa'} y {plata} monedas!"

def contar_racha():
    falta = next(((n, p) for n, p in ((n, ropero.COSAS[k][1]) for n, k in ropero.RACHAS) if n > despensa["mejor"]), None)
    viva = despensa["ultimo"] >= (hoy() - datetime.timedelta(1)).isoformat()
    r = despensa["racha"] if viva else 0
    dias = f"{r} día{'s' * (r != 1)} seguido{'s' * (r != 1)}"
    return f"{dias}. Con {falta[0]}: {falta[1]}" if falta else dias if r else "¿Cocinamos?"

# ---------- el cuy ----------
def cuantas():
    n = sum(not t["hecho"] and t["dia"] != IDEAS for t in tareas)
    return f"Faltan {n}" if n > 1 else "Falta 1" if n else "¡Todo listo!"

def pintar_mandos(platos=False):
    """Botones del cuy. En Cocinar se cambian por los platos."""
    if not editando: titulo.config(text="¿Cocino?" if platos and not despensa["fuera"] else cuantas())
    for h in mandos.winfo_children():
        h.destroy()
    def cocinar(p):
        if not escena.cocina:
            if not despensa[COMIDA[p]]:
                escena.decir("Termina una difícil y hay mazorca" if COMIDA[p] == "mazorcas" else "Termina una tarea y hay papa", 24)
                return
            despensa[COMIDA[p]] -= 1
            guardar_despensa()
        escena.cocinar(p)
        pintar_mandos()
    if despensa["fuera"]:
        lista = [(f"Postales {len(despensa['postales'])}", ver_postales)]
    elif platos:
        escena.decir(contar_racha(), 24)
        lista = [(f"{n} {despensa[COMIDA[n.lower()]]}", lambda n=n: cocinar(n.lower())) for n in ("Papa", "Sopa", "Arepa", "Mazorca")] + [("✕", pintar_mandos)]
    else:
        lista = [("Cocinar", lambda: pintar_mandos(True)), ("Ropero", panel_ropero), ("Mimar", escena.acariciar), ("Jugar", escena.jugar),
                 ("Despertar" if escena.dormido else "Dormir", escena.dormir)]
    for i, (n, f) in enumerate(lista):
        b = boton(mandos, n, f, TINTA if n[:7] in ("Cocinar", "Postale") else TEXTO, NARANJA if n[:7] in ("Cocinar", "Postale") else CAMPO, 8, 6, 3)
        b.pack(side="left", padx=(4, 0))
        esquinas(b)

escena.al_dormir = lambda d: pintar_mandos()
escena.al_cocinar = lambda: pintar_mandos(True)

# ---------- acciones ----------
def marcar(i):
    actualizar()
    t = buscar(i)
    if t:
        t["hecho"] = not t["hecho"]
        if t["hecho"]:
            dice = premiar(t)
            if dice and (despensa["fuera"] or escena.que == "irse"):
                despensa["fuera"] = 0.0
                guardar_despensa()
                escena.volver()
                pintar_mandos()
            elif not escena.fuera: escena.celebrar(not any(not x["hecho"] and x["dia"] != IDEAS for x in tareas), dice)
            escena.maleta = escena.que == "irse"
            ver_reloj()
            repetir(t)
        else:
            otra = buscar(t.pop("siguiente", ""))      # se desmarco: se quita la que se habia creado sola
            if otra and not otra["hecho"]: tareas.remove(otra)
            t["repite"] = t.pop("repetia", t["repite"])
        guardar()
    pintar()

def repetir(t):
    """Al terminar una tarea que se repite, crea la proxima."""
    if not t["repite"]: return
    try:
        f = ayudas.siguiente(t["repite"], fecha_de(t) or hoy(), hoy())
    except (ValueError, OverflowError):
        return
    n = completar({k: t[k] for k in ("cliente", "nota", "link", "cortes", "repite", "dificil")})
    poner_cuando(n, f)
    tareas.append(n)
    t["siguiente"], t["repetia"], t["repite"] = n["id"], t["repite"], ""

def plegar(i):
    abiertas.symmetric_difference_update({i})
    pintar()

def desplegar(nombre):
    """Oculta o muestra una seccion, y lo recuerda al volver a abrir la app."""
    cambiados.symmetric_difference_update({nombre})
    try:
        with open(VISTA, "w", encoding="utf-8") as f:
            json.dump(sorted(cambiados), f, ensure_ascii=False)
    except OSError:
        pass
    pintar()

def ver_urgentes():
    global solo_urgentes
    solo_urgentes = not solo_urgentes
    lienzo.yview_moveto(0)
    pintar()

def deshacer(e=None):
    global borrada
    if borrada:
        actualizar()
        tareas.append(borrada)
        borrada = None
        guardar()
        pintar()
    avisar("")
    if not editando: ajustar()

def olvidar(t):
    global borrada
    if borrada is t:
        borrada = None
        avisar("")

aviso.bind("<Button-1>", deshacer)

def cambiar_ver():
    global ver_hechas
    ver_hechas = not ver_hechas
    pintar()

# ---------- lista ----------
def tarjeta(t):
    hecha = t["hecho"]
    urge = es_urgente(t)
    tono, suave = (TARJETA_ROJA, "#e9c3bd") if urge else (TARJETA, SUAVE)
    f = tk.Frame(cuerpo, bg=tono)
    f.pack(fill="x", pady=1)
    c = tk.Label(f, image=MARCADA if hecha else VACIA, bg=tono, cursor="hand2", padx=5, pady=3)
    c.pack(side="left", anchor="n", padx=(5, 3), pady=2)
    c.bind("<Button-1>", lambda e: marcar(t["id"]))
    lado = tk.Frame(f, bg=tono)
    lado.pack(side="right", anchor="n", padx=(0, 5), pady=2)
    cortes = [] if hecha else [l.strip() for l in t["cortes"].splitlines() if l.strip()]
    if cortes:
        boton(lado, f"{'▾' if t['id'] in abiertas else '▸'} {len(cortes)} corte{'s' * (len(cortes) > 1)}", lambda: plegar(t["id"]), VERDE, tono, padx=5, pady=2).pack(side="left")
    if t["link"] and not hecha:
        boton(lado, "Ver", lambda: webbrowser.open(t["link"]), NARANJA, tono, padx=5, pady=2).pack(side="left")
    baja = not hecha and valido(t["link"])
    if baja:
        boton(lado, "Bajar", lambda: bajar(t["link"]), VERDE, tono, padx=5, pady=2).pack(side="left")
    d = tk.Frame(f, bg=tono)
    d.pack(side="left", fill="x", expand=True, pady=3)
    ancho = 325 - (35 if t["link"] and not hecha else 0) - (68 if cortes else 0) - (46 if baja else 0)
    n = letrero(d, t["cliente"], 10, SUAVE if hecha else TEXTO, peso="overstrike" if hecha else "bold", anchor="w", justify="left", wraplength=ancho)
    n.pack(fill="x")
    toca = [d, n]
    if not hecha:
        if t["repite"]:
            x = letrero(d, "↻ " + ayudas.decir_repite(t["repite"]), 8, suave if urge else VERDE, anchor="w", justify="left", wraplength=ancho)
            x.pack(fill="x")
            toca.append(x)
        if t["nota"]:
            x = letrero(d, t["nota"], 8, suave, anchor="w", justify="left", wraplength=ancho)
            x.pack(fill="x")
            toca.append(x)
        if t["id"] in abiertas:
            for l in cortes:
                m = re.match(r"([\d:.]+(?:\s*(?:a|-|–)\s*[\d:.]+)?)\s*(.*)", l)
                r = tk.Frame(d, bg=tono)
                r.pack(fill="x", pady=1)
                if m:
                    letrero(r, m[1], 9, VERDE, peso="bold", anchor="nw", width=12).pack(side="left", anchor="n")
                letrero(r, m[2] if m else l, 9, TEXTO, anchor="w", justify="left", wraplength=130 if m else 230).pack(side="left", fill="x")
    for w in toca:
        w.config(cursor="hand2")
        w.bind("<Button-1>", lambda e: formulario(t))
    if urge:
        tk.Frame(f, bg=ALERTA, width=4).place(x=0, y=0, relheight=1)
    esquinas(f)

def pintar():
    global dia_pintado, solo_urgentes
    if editando:
        return
    dia_pintado = hoy()
    arriba_y = lienzo.yview()[0]
    for h in cuerpo.winfo_children():
        h.destroy()
    titulo.config(text=cuantas())
    urgen = sum(map(es_urgente, tareas))
    if not urgen: solo_urgentes = False
    if urgen:
        franja_n.config(text=f"{urgen} urgente{'s' * (urgen > 1)} o atrasada{'s' * (urgen > 1)}")
        franja_v.config(text="Ver todo" if solo_urgentes else "Ver solo estas")
        franja.pack(fill="x", padx=12, pady=(5, 2), before=zona)
    else:
        franja.pack_forget()
    antes = None
    quedan = sorted((t for t in tareas if not t["hecho"] and (es_urgente(t) or not solo_urgentes)), key=lambda t: (grupo(t)[0], not t["urgente"]))
    for t in quedan:
        g, nombre, color = grupo(t)
        # esperando, ideas y otros empiezan ocultos; lo demas empieza a la vista
        visible = solo_urgentes or (g[0] >= 3) == (nombre in cambiados)
        if g != antes:
            antes = g
            n = sum(grupo(x)[0] == g for x in quedan)
            if solo_urgentes:
                letrero(cuerpo, nombre, 9, color, peso="bold", anchor="w").pack(fill="x", pady=(4, 0))
            else:
                h = tk.Frame(cuerpo, bg=FONDO)
                h.pack(fill="x", pady=(4, 0))
                boton(h, f"{'▾' if visible else '▸'} {nombre}" + ("" if visible else f" ({n})"), lambda k=nombre: desplegar(k), color, FONDO, padx=0, pady=1).pack(side="left")
                boton(h, "Ocultar" if visible else "Mostrar", lambda k=nombre: desplegar(k), SUAVE, FONDO, 8, 4, 1).pack(side="right")
        if visible:
            tarjeta(t)
    hechas = [t for t in tareas if t["hecho"] and not solo_urgentes]
    if hechas:
        boton(cuerpo, f"{'▾' if ver_hechas else '▸'} Hechas ({len(hechas)})", cambiar_ver, SUAVE, FONDO, padx=0, pady=2).pack(anchor="w", pady=(4, 0))
        if ver_hechas:
            for t in hechas:
                tarjeta(t)
    ajustar()
    lienzo.yview_moveto(arriba_y)
    mover_barra()

# ---------- editar ----------
def formulario(t=None, texto="", con_mes=False):
    """Abre la tarea para editarla; sin tarea, crea una nueva."""
    global editando
    editando = True
    pie.pack_forget()
    franja.pack_forget()
    avisar("")
    for h in cuerpo.winfo_children():
        h.destroy()
    titulo.config(text="Editar tarea" if t else "Tarea nueva")
    est = {"cuando": (fecha_de(t) or t["dia"]) if t else hoy()}
    base = est["cuando"] if isinstance(est["cuando"], datetime.date) else hoy()
    est["mes"] = base.replace(day=1)
    est["ver"], est["urgente"], est["dificil"] = con_mes, bool(t and t["urgente"]), bool(t and t["dificil"])
    est["repite"] = t["repite"] if t else ""
    if isinstance(est["cuando"], datetime.date):      # lo comun se muestra con los botones; lo demas, con su nombre
        if est["repite"] in ("dias:7", f"semana:{est['cuando'].weekday()}"): est["repite"] = "semana"
        if est["repite"] == f"mes:1:{est['cuando'].day}": est["repite"] = "mes"
    propio = est["repite"] if est["repite"] not in ("", "dias:1", "semana", "mes") else ""

    def campo(nombre, valor, filas=1, ayuda=""):
        q = tk.Frame(cuerpo, bg=FONDO)
        q.pack(fill="x", pady=(5, 1))
        letrero(q, nombre, 9, SUAVE, peso="bold").pack(side="left")
        letrero(q, ayuda, 8, SUAVE).pack(side="right")
        m = tk.Frame(cuerpo, bg=CAMPO)
        m.pack(fill="x")
        w = tk.Text(m, height=filas, width=1, bg=CAMPO, fg=TEXTO, insertbackground=NARANJA, selectbackground=NARANJA, selectforeground=TINTA,
                    relief="flat", font=("Segoe UI", 10), wrap="word", padx=8, pady=4, undo=True)
        w.insert("1.0", valor)
        w.edit_reset()
        w.pack(fill="x")
        def tab(e, atras=False):
            (w.tk_focusPrev() if atras else w.tk_focusNext()).focus_set()
            return "break"
        w.bind("<Tab>", tab)
        w.bind("<Shift-Tab>", lambda e: tab(e, True))
        w.bind("<Control-Return>", lambda e: (listo(), "break")[1])
        if filas == 1:
            w.bind("<Return>", lambda e: (listo(), "break")[1])
        esquinas(m)
        return w

    nombre = campo("Qué hay que hacer", t["cliente"] if t else texto)
    q = tk.Frame(cuerpo, bg=FONDO)
    q.pack(fill="x", pady=(6, 3))
    letrero(q, "Para cuándo", 9, SUAVE, peso="bold").pack(side="left")
    def interruptor(clave, texto, fondo, tinta, color):
        def cambia(voltear=True):
            est[clave] = est[clave] != voltear
            b.config(bg=fondo if est[clave] else CAMPO, fg=tinta if est[clave] else color, text="✓ " * est[clave] + texto)
        b = boton(q, "", cambia, padx=8, pady=3)
        b.pack(side="right", padx=(4, 0))
        cambia(False)
        esquinas(b)
    interruptor("urgente", "Urgente", ALERTA, "#ffffff", ROJO)
    interruptor("dificil", "Difícil", "#ffd45c", TINTA, "#ffd45c")
    rapidos = tk.Frame(cuerpo, bg=FONDO)
    rapidos.pack(fill="x")
    mes = tk.Frame(cuerpo, bg=TARJETA)

    def elegir(c):
        est["cuando"] = c
        if isinstance(c, datetime.date): est["mes"] = c.replace(day=1)
        est["ver"] = False
        calendario()

    def ver_mes():
        est["ver"] = not est["ver"]
        calendario()

    def otro_mes(n):
        a = est["mes"].year * 12 + est["mes"].month - 1 + n
        est["mes"] = datetime.date(a // 12, a % 12 + 1, 1)
        calendario()

    def calendario():
        for p in (rapidos, mes):
            for h in p.winfo_children():
                h.destroy()
        for n, c in (("Hoy", hoy()), ("Mañana", hoy() + datetime.timedelta(1)), ("Sin fecha", MIAS), ("Esperando", ESPERA), ("Idea", IDEAS)):
            s = est["cuando"] == c
            b = boton(rapidos, n, lambda c=c: elegir(c), TINTA if s else TEXTO, NARANJA if s else CAMPO, padx=6)
            b.pack(side="left", padx=(0, 3))
            esquinas(b)
        f = est["cuando"]
        s = isinstance(f, datetime.date) and f not in (hoy(), hoy() + datetime.timedelta(1))
        b = boton(rapidos, f"{f.day} {MESES[f.month - 1].lower()}" if s else "Otra…", ver_mes, TINTA if s else NARANJA, NARANJA if s else CAMPO, padx=6)
        b.pack(side="left")
        esquinas(b)
        if not est["ver"]:
            mes.pack_forget()
            ajustar()
            return
        mes.pack(fill="x", pady=(5, 0), after=rapidos)
        q = tk.Frame(mes, bg=TARJETA)
        q.pack(fill="x", padx=8, pady=(5, 0))
        boton(q, "◀", lambda: otro_mes(-1), NARANJA, TARJETA).pack(side="left")
        boton(q, "▶", lambda: otro_mes(1), NARANJA, TARJETA).pack(side="right")
        letrero(q, f"{MESES_L[est['mes'].month - 1].capitalize()} {est['mes'].year}", 10, peso="bold").pack(expand=True, pady=4)
        r = tk.Frame(mes, bg=TARJETA)
        r.pack(fill="x", padx=8, pady=(0, 8))
        for i, n in enumerate("LMMJVSD"):
            r.columnconfigure(i, weight=1, uniform="d")
            letrero(r, n, 8, SUAVE).grid(row=0, column=i)
        for y, sem in enumerate(calendar.Calendar().monthdatescalendar(est["mes"].year, est["mes"].month), 1):
            for x, f in enumerate(sem):
                if f.month != est["mes"].month:
                    continue
                s, h = f == est["cuando"], f == hoy()
                b = letrero(r, str(f.day), 9, TINTA if s else NARANJA if h else SUAVE if f < hoy() else TEXTO, NARANJA if s else TARJETA,
                            "bold" if s or h else "normal", cursor="hand2", pady=2)
                b.grid(row=y, column=x, sticky="ew", padx=2, pady=1)
                b.bind("<Button-1>", lambda e, f=f: elegir(f))
        esquinas(mes)
        ajustar()

    q = tk.Frame(cuerpo, bg=FONDO)
    q.pack(fill="x", pady=(7, 0))
    letrero(q, "Se repite", 9, SUAVE, peso="bold").pack(side="left", padx=(0, 6))
    repeticion = tk.Frame(q, bg=FONDO)
    repeticion.pack(side="left")
    def elegir_repite(k):
        est["repite"] = k
        for h in repeticion.winfo_children():
            h.destroy()
        for c, n in [("", "No"), ("dias:1", "Día"), ("semana", "Semana"), ("mes", "Mes")] + ([(propio, corto(ayudas.decir_repite(propio) or propio, 16))] if propio else []):
            b = boton(repeticion, n, lambda c=c: elegir_repite(c), TINTA if c == k else TEXTO, NARANJA if c == k else CAMPO, padx=6)
            b.pack(side="left", padx=(0, 3))
            esquinas(b)
    elegir_repite(est["repite"])

    nota = campo("Nota", t["nota"] if t else "", 1 if not t or len(t["nota"]) < 45 else 2)
    cortes = campo("Cortes del video", t["cortes"] if t else "", min(6, max(2, t["cortes"].count("\n") + 1)) if t else 2, "uno por línea: 1:16 a 1:47 el golpe")
    link = campo("Link", t["link"] if t else "")

    def cerrar():
        global editando
        editando = False
        v.unbind("<Escape>")
        for h in cuerpo.winfo_children():
            h.destroy()
        pie.pack(fill="x", padx=12, pady=(6, 9))
        lienzo.yview_moveto(0)
        pintar()

    def listo():
        n = " ".join(nombre.get("1.0", "end").split())
        if not n:
            nombre.focus_set()
            return
        actualizar()
        x = buscar(t["id"]) if t else None
        if x is None:
            x = completar({"id": t["id"]} if t else {})
            tareas.append(x)
        x["cliente"], x["nota"] = n, nota.get("1.0", "end").strip()
        x["cortes"], x["link"] = cortes.get("1.0", "end").strip(), link.get("1.0", "end").strip()
        c, rep = est["cuando"], est["repite"]
        if rep and not isinstance(c, datetime.date): c = hoy()      # para repetirse necesita un dia
        poner_cuando(x, c)
        x["urgente"], x["dificil"] = est["urgente"], est["dificil"]
        x["repite"] = f"semana:{c.weekday()}" if rep == "semana" else f"mes:1:{c.day}" if rep == "mes" else rep
        if x["cortes"]: abiertas.add(x["id"])
        guardar()
        cerrar()

    def borrar():
        global borrada
        actualizar()
        x = buscar(t["id"])
        if x:
            tareas.remove(x)
            borrada = x
            guardar()
            v.after(10000, lambda: olvidar(x))
        cerrar()
        if borrada: avisar("Borrada. Deshacer"); ajustar()

    fin = tk.Frame(cuerpo, bg=FONDO)
    fin.pack(fill="x", pady=(9, 10))
    for b in (boton(fin, "Guardar", listo, TINTA, NARANJA, 10, 18, 6), boton(fin, "Cancelar", cerrar, TEXTO, CAMPO, 10, 12, 6)):
        b.pack(side="left", padx=(0, 6))
        esquinas(b)
    if t:
        boton(fin, "Borrar", borrar, ROJO, FONDO, 10, 8, 6).pack(side="right")
    v.bind("<Escape>", lambda e: cerrar())
    calendario()
    lienzo.yview_moveto(0)
    mover_barra()
    nombre.focus_set()

# ---------- agregar rapido ----------
cuando = "hoy"
fila = tk.Frame(pie, bg=CAMPO)
fila.pack(fill="x")
escrito = tk.StringVar()
nueva = tk.Entry(fila, textvariable=escrito, bg=CAMPO, fg=TEXTO, insertbackground=NARANJA, relief="flat", font=("Segoe UI", 10))
nueva.pack(side="left", fill="x", expand=True, ipady=5, padx=(10, 4))
opciones = tk.Frame(pie, bg=FONDO)
entendido = letrero(pie, "", 9, VERDE, peso="bold", anchor="w")

def al_escribir(*_):
    """Hoy, Mañana… aparecen solo cuando hay algo escrito."""
    if bool(escrito.get().strip()) != bool(opciones.winfo_manager()):
        if escrito.get().strip(): opciones.pack(fill="x", pady=(5, 0))
        else: opciones.pack_forget()
        if not editando: ajustar()
    ver_entendido()

def ver_entendido():
    """Si la frase trae fecha, urgencia o repeticion, dice como la entendio."""
    texto = escrito.get().strip()
    t = tarea_escrita(texto, elegida()) if texto else None
    dice = t and t["cliente"] != " ".join(texto.split())
    if dice: entendido.config(text=corto("→ " + resumen(t), 56))
    if bool(dice) != bool(entendido.winfo_manager()):
        if dice: entendido.pack(fill="x", pady=(3, 0), after=fila)
        else: entendido.pack_forget()
        if not editando: ajustar()

def elegida():
    return {"hoy": hoy(), "mañana": hoy() + datetime.timedelta(1), "sin": MIAS, "idea": IDEAS}[cuando]

escrito.trace_add("write", al_escribir)

def agregar(e=None):
    texto = nueva.get().strip()
    if not texto:
        nueva.focus_set()
        return
    actualizar()
    tareas.append(tarea_escrita(texto, elegida()))
    guardar()
    nueva.delete(0, "end")
    pintar()

def otra_fecha():
    texto = nueva.get().strip()
    nueva.delete(0, "end")
    formulario(None, texto, True)

def pintar_opciones(c=None):
    global cuando
    cuando = c or cuando
    for h in opciones.winfo_children():
        h.destroy()
    letrero(opciones, "Para", 9, SUAVE).pack(side="left", padx=(2, 6))
    for k, n in (("hoy", "Hoy"), ("mañana", "Mañana"), ("sin", "Sin fecha"), ("idea", "Idea")):
        s = k == cuando
        b = boton(opciones, n, lambda k=k: pintar_opciones(k), TINTA if s else TEXTO, NARANJA if s else CAMPO, padx=8)
        b.pack(side="left", padx=(0, 4))
        esquinas(b)
    b = boton(opciones, "Otra fecha…", otra_fecha, NARANJA, CAMPO, padx=8)
    b.pack(side="left")
    esquinas(b)
    ver_entendido()

boton(fila, "Agregar", agregar, TINTA, NARANJA, padx=12).pack(side="right", fill="y")
esquinas(fila)
nueva.bind("<Return>", agregar)

# ---------- libretica: anotar desde cualquier programa ----------
# Windows no deja registrar un atajo que ya tenga otro programa: ahi se prueba el siguiente.
ATAJOS = (("Win + Alt + A", 0x9, 0x41), ("Win + Alt + J", 0x9, 0x4A), ("Ctrl + Alt + Mayús + A", 0x7, 0x41), ("Ctrl + Alt + Mayús + J", 0x7, 0x4A))
atajo, hilo_atajo, atajo_listo, previa, libreta = "", 0, threading.Event(), None, None
u32.GetForegroundWindow.restype = ctypes.c_void_p

def oir_atajo():
    """Corre en otro hilo: espera el atajo sin gastar procesador y le avisa a la ventana."""
    global atajo, hilo_atajo, previa
    hilo_atajo = k32.GetCurrentThreadId()
    atajo = next((n for n, mods, tecla in ATAJOS if u32.RegisterHotKey(None, 1, mods | 0x4000, tecla)), "")
    atajo_listo.set()
    m = wintypes.MSG()
    while atajo and u32.GetMessageW(ctypes.byref(m), None, 0, 0) > 0:
        if m.message == 0x312:
            if not libreta: previa = u32.GetForegroundWindow()
            try:
                v.event_generate("<<Anotar>>", when="tail")
            except (RuntimeError, tk.TclError):
                pass

PAPEL, RAYA = "#fff3df", "#e2cfae"

def hojita(texto, cerrar, con_cuy=True):
    """Ventana de papel, siempre visible, que se arrastra por la cabeza. Devuelve (ventana, titulo, hoja, cuy)."""
    w = tk.Toplevel(v, bg=TINTA)
    w.withdraw()
    w.overrideredirect(True)
    w.attributes("-topmost", True)
    cabeza = tk.Frame(w, bg=NARANJA, cursor="fleur")
    cabeza.pack(fill="x", padx=3, pady=(3, 0))
    nombre = letrero(cabeza, texto, 10, TINTA, peso="bold", padx=9, pady=3)
    nombre.pack(side="left")
    boton(cabeza, "✕", cerrar, TINTA, NARANJA, 9, 9, 3).pack(side="right")
    anillos = tk.Frame(w, bg=PAPEL, height=9)
    anillos.pack(fill="x", padx=3)
    for i in range(18): tk.Frame(anillos, bg=TINTA, width=6, height=6).place(x=12 + i * 20, y=2)
    hoja = tk.Frame(w, bg=PAPEL)
    hoja.pack(fill="x", padx=3)
    cuy = CuyNota(hoja, PAPEL, despensa["puesto"])
    if con_cuy and not despensa["fuera"]: cuy.pack(side="right", anchor="s", padx=(0, 6), pady=(2, 0))
    tk.Frame(w, bg=RAYA, height=2).pack(fill="x", padx=3)
    agarre = [0, 0]
    for x in (cabeza, nombre):
        x.bind("<Button-1>", lambda e: agarre.__setitem__(slice(None), (e.x_root - w.winfo_x(), e.y_root - w.winfo_y())))
        x.bind("<B1-Motion>", lambda e: w.geometry(f"+{e.x_root - agarre[0]}+{e.y_root - agarre[1]}"))
    return w, nombre, hoja, cuy

def mostrar_hojita(w, corre=0):
    w.update_idletasks()
    alto = w.winfo_reqheight()
    w.geometry(f"380x{alto}+{max(0, (w.winfo_screenwidth() - 380) // 2 + corre)}+{(w.winfo_screenheight() - alto) // 3}")
    w.deiconify()
    w.lift()

saludo, dia_saludo = None, hoy()

def saludar():
    """Al abrir la app, y cada dia nuevo: el cuy recuerda lo atrasado, lo urgente y lo de hoy."""
    global saludo, dia_saludo
    dia_saludo = hoy()
    def cerrar():
        global saludo
        if saludo: saludo.destroy()
        saludo = None
    cerrar()
    faltan = sorted((t for t in tareas if not t["hecho"] and t["dia"] != IDEAS), key=lambda t: (grupo(t)[0], not t["urgente"]))
    ya = [t for t in faltan if es_urgente(t) or fecha_de(t) == hoy()]
    if ya: dice = "Esto es para hoy:" if len(ya) > 1 else "Hoy solo tienes una:"
    elif faltan: dice = "Hoy no hay nada con fecha. Lo que sigue:"
    else: dice = "No hay nada pendiente. ¡A descansar!"
    if despensa["fuera"]: dice += "\nEl cuy anda de paseo. Cumple una y vuelve."
    lista = (ya or faltan[:3])[:6]
    hora = datetime.datetime.now().hour
    w, _, hoja, cuy = hojita("¡Buenos días!" if 4 <= hora < 12 else "¡Buenas tardes!" if hora < 19 and hora >= 12 else "¡Buenas noches!", cerrar)
    saludo = w
    cuy.feliz = True
    w.after(2500, lambda: setattr(cuy, "feliz", False))
    letrero(hoja, dice, 11, TINTA, peso="bold", anchor="w", justify="left", wraplength=215).pack(fill="x", padx=(11, 0), pady=(8, 8))
    abajo = tk.Frame(w, bg=PAPEL)
    abajo.pack(fill="x", padx=3, pady=(0, 3))
    for t in lista:
        f, r = fecha_de(t), tk.Frame(abajo, bg=PAPEL)
        r.pack(fill="x", padx=11, pady=(5, 0))
        cuando_ = "Atrasada" if f and f < hoy() else "Urgente" if t["urgente"] else fecha_corta(f) if f else "Esperando" if t["dia"] == ESPERA else "Sin fecha"
        letrero(r, cuando_, 8, "#b3261e" if es_urgente(t) else "#2f7a4d", peso="bold").pack(side="right", anchor="n", pady=2)
        letrero(r, "• " + corto(t["cliente"], 80), 10, TINTA, anchor="w", justify="left", wraplength=250).pack(side="left", fill="x")
    fin = tk.Frame(abajo, bg=PAPEL)
    fin.pack(fill="x", padx=11, pady=(9, 9))
    b = boton(fin, "¡Vamos!", cerrar, TINTA, NARANJA, 9, 16, 4)
    b.pack(side="left")
    esquinas(b, PAPEL)
    if len(faltan) > len(lista): letrero(fin, f"y {len(faltan) - len(lista)} más en la lista", 9, "#8a6f4e").pack(side="right")
    mostrar_hojita(w)

# ---------- el cuy se va de paseo ----------
# 3 dias sin cumplir nada: empaca y sale el reloj. Un dia despues, se va y manda postales. Vuelve al cumplir una tarea.
PLAZO, ESPERA_RELOJ, CADA_POSTAL = 72 * 3600, 24 * 3600, 6 * 3600
postal_abierta = None

def hay_pendientes():
    return any(not t["hecho"] and t["dia"] != IDEAS for t in tareas)

def ver_reloj():
    """Pone, cambia o quita el reloj."""
    if despensa["fuera"]:
        n = len(despensa["postales"])
        reloj_n.config(text="Me fui de paseo. Cumple 1 tarea y vuelvo")
        reloj_v.config(text=f"{n} postal{'es' * (n != 1)}")
    elif despensa["aviso"]:
        q = max(0, int(despensa["aviso"] + ESPERA_RELOJ - time.time()))
        reloj_n.config(text="Cumple 1 tarea y me quedo")
        reloj_v.config(text=f"{q // 3600:02d}:{q // 60 % 60:02d}:{q % 60:02d}")
    hace_falta = bool(despensa["fuera"] or despensa["aviso"])
    if hace_falta != bool(reloj.winfo_manager()):
        if hace_falta: reloj.pack(fill="x", padx=12, pady=(6, 0), after=escena)
        else: reloj.pack_forget()
        ajustar()

def nueva_postal(ahora):
    clave = postales.siguiente([p[0] for p in despensa["postales"]])
    despensa["postales"] = (despensa["postales"] + [[clave, ahora]])[-200:]
    despensa["postal"] = ahora

def paseo():
    """Mira si toca empacar, irse o mandar postales. Devuelve si llego una postal."""
    ahora, llego = time.time(), False
    for k in ("hecha", "aviso", "fuera", "postal"):      # si cambiaron la hora del PC, no se cuenta de mas
        if despensa[k] > ahora: despensa[k] = ahora
    if despensa["fuera"]:
        faltan = int((ahora - despensa["postal"]) // CADA_POSTAL)
        for i in range(min(3, faltan)): nueva_postal(ahora)
        if faltan > 0:
            guardar_despensa()
            llego = True
    elif not hay_pendientes() or not despensa["hecha"]:  # sin pendientes no hay nada que reclamar
        if despensa["aviso"] or ahora - despensa["hecha"] > 3600:
            despensa["hecha"], despensa["aviso"] = ahora, 0.0
            guardar_despensa()
        escena.maleta = False
    elif despensa["aviso"] and ahora >= despensa["aviso"] + ESPERA_RELOJ:
        despensa["fuera"], despensa["aviso"] = ahora, 0.0
        nueva_postal(ahora)
        guardar_despensa()
        escena.irse()
        llego = True
        if not editando: pintar_mandos()
    elif not despensa["aviso"] and ahora >= despensa["hecha"] + PLAZO:
        despensa["aviso"] = ahora
        guardar_despensa()
        escena.decir("Ya empaqué mi maletica…", 40)
    escena.maleta = bool(despensa["aviso"] or despensa["fuera"])
    ver_reloj()
    return llego

def seguir_paseo():
    v.after(1000 if despensa["aviso"] else 20000, seguir_paseo)
    if paseo(): v.after(12000 if not escena.fuera else 500, ver_postales)

def ver_postales(e=None, n=None):
    """El album: abre la ultima y deja pasar las demas."""
    global postal_abierta
    def cerrar(e=None):
        global postal_abierta
        if postal_abierta: postal_abierta.destroy()
        postal_abierta = None
    lista = despensa["postales"]
    if not lista: return
    n = len(lista) - 1 if n is None else n % len(lista)
    donde = (postal_abierta.winfo_x(), postal_abierta.winfo_y()) if postal_abierta else None
    cerrar()
    clave, cuando_ = lista[n]
    lugar, texto = postales.leer(clave)[:2]
    w, _, hoja, _ = hojita(f"Postal desde {lugar}", cerrar, False)
    postal_abierta = w
    im = tk.PhotoImage(width=postales.AN, height=postales.AL)
    im.put(" ".join("{" + " ".join(f) + "}" for f in postales.dibujar(clave, despensa["puesto"])))
    w.imagen = im.zoom(4, 4)
    tk.Label(hoja, image=w.imagen, bg=TINTA, bd=0, padx=2, pady=2).pack(pady=(4, 8))
    abajo = tk.Frame(w, bg=PAPEL)
    abajo.pack(fill="x", padx=3, pady=(0, 3))
    tk.Label(abajo, text=texto, bg=PAPEL, fg=TINTA, font=("Segoe Print", 10), justify="left", anchor="w", wraplength=350).pack(fill="x", padx=11, pady=(6, 0))
    f = datetime.datetime.fromtimestamp(cuando_)
    firma = f"Tu cuy, {f.day} de {MESES_L[f.month - 1]}"
    tk.Label(abajo, text=firma, bg=PAPEL, fg="#8a6f4e", font=("Segoe Print", 9), anchor="e").pack(fill="x", padx=11)
    if despensa["fuera"]: letrero(abajo, "Cumple 1 tarea y vuelve con todo su ropero.", 9, "#b3261e", peso="bold", anchor="w").pack(fill="x", padx=11, pady=(4, 0))
    fin = tk.Frame(abajo, bg=PAPEL)
    fin.pack(fill="x", padx=11, pady=(7, 9))
    botones = [boton(fin, "Cerrar", cerrar, TINTA, NARANJA, 9, 14, 4)]
    if len(lista) > 1: botones += [boton(fin, "◀", lambda: ver_postales(n=n - 1), TINTA, RAYA, 9, 10, 4), boton(fin, "▶", lambda: ver_postales(n=n + 1), TINTA, RAYA, 9, 10, 4)]
    for b in botones:
        b.pack(side="left", padx=(0, 6))
        esquinas(b, PAPEL)
    letrero(fin, f"{n + 1} de {len(lista)}", 9, "#8a6f4e").pack(side="right")
    mostrar_hojita(w, -400 if saludo else 0)
    if donde: w.geometry(f"+{donde[0]}+{donde[1]}")

def abrir_libreta(e=None):
    """Hojita para anotar una tarea sin abrir la lista. Primer renglon: la tarea. Los demas: la nota."""
    global libreta
    if libreta:
        libreta.lift()
        libreta.campo.focus_force()
        return
    papel, raya = PAPEL, RAYA
    w, nombre, hoja, cuy = hojita("Anotar tarea", lambda: cerrar())
    libreta = w
    campo = w.campo = tk.Text(hoja, width=1, height=4, bg=papel, fg=TINTA, insertbackground=ALERTA, selectbackground=NARANJA, selectforeground=TINTA,
                              relief="flat", font=("Segoe UI", 11), wrap="word", padx=10, pady=4, undo=True)
    campo.pack(side="left", fill="x", expand=True)
    abajo = tk.Frame(w, bg=papel)
    abajo.pack(fill="x", padx=3, pady=(0, 3))
    dice = letrero(abajo, "", 9, "#2f7a4d", peso="bold", anchor="w", justify="left", wraplength=340)
    dice.pack(fill="x", padx=10, pady=(5, 2))
    fin = tk.Frame(abajo, bg=papel)
    fin.pack(fill="x", padx=10, pady=(2, 8))

    def partes():
        renglones = campo.get("1.0", "end").strip().splitlines()
        return (renglones[0].strip(), "\n".join(renglones[1:]).strip()) if renglones else ("", "")

    def al_teclear(e=None):
        texto = partes()[0]
        dice.config(text="→ " + resumen(tarea_escrita(texto, hoy())) if texto else "Ej.: Editar reel de la finca viernes urgente", fg="#2f7a4d" if texto else "#8a6f4e")

    def cerrar(e=None):
        global libreta
        if libreta is w:
            libreta = None
            w.destroy()
            if previa: u32.SetForegroundWindow(previa)      # vuelve a lo que estaba haciendo
        return "break"

    def anotar(e=None):
        texto, nota = partes()
        if not texto or cuy.feliz: return "break"
        actualizar()
        t = tarea_escrita(texto, hoy(), nota)
        tareas.append(t)
        try:
            guardar()
        except OSError:
            tareas.remove(t)
            dice.config(text="No se pudo guardar. Prueba otra vez.", fg=ALERTA)
            return "break"
        pintar()
        cuy.feliz = True
        nombre.config(text="¡Anotado!")
        w.after(700, cerrar)
        return "break"

    for b in (boton(fin, "Anotar", anotar, TINTA, NARANJA, 9, 14, 4), boton(fin, "Cancelar", cerrar, TINTA, raya, 9, 10, 4)):
        b.pack(side="left", padx=(0, 6))
        esquinas(b, papel)
    letrero(fin, "Mayús + Enter: nota", 8, "#8a6f4e").pack(side="right")
    campo.bind("<Return>", anotar)
    campo.bind("<Shift-Return>", lambda e: None)
    campo.bind("<Escape>", cerrar)
    campo.bind("<Key>", lambda e: cuy.teclear(), add="+")
    campo.bind("<KeyRelease>", al_teclear)
    al_teclear()
    mostrar_hojita(w)
    campo.focus_force()

def libreta_a_mano():
    global previa
    previa = None
    abrir_libreta()

v.bind("<<Anotar>>", abrir_libreta)
threading.Thread(target=oir_atajo, daemon=True).start()
atajo_listo.wait(2)
pista = letrero(pie, f"Anotar desde cualquier programa: {atajo}" if atajo else "Abrir la libretica", 8, SUAVE, cursor="hand2", anchor="w")
pista.bind("<Button-1>", lambda e: libreta_a_mano())

# ---------- bajar videos ----------
AJUSTES = os.path.splitext(LISTA)[0] + ".descargas.json"
ajustes = {"carpeta": os.path.join(os.path.expanduser("~"), "Videos", "VideoPC"), "modo": "max"}
try:
    with open(AJUSTES, encoding="utf-8") as f:
        ajustes.update({k: x for k, x in json.load(f).items() if k in ajustes and isinstance(x, str)})
except (OSError, ValueError, AttributeError):
    pass

def modos_elegidos():
    """ajustes["modo"] guarda uno o varios modos separados por comas: "max,audio"."""
    return [k for k in MODOS if k in ajustes["modo"].split(",")] or ["max"]

descargas = Descargas(os.path.join(AQUI, "herramientas"))
pintar_cola, avisada, cierre_avisado = None, None, False      # pintar_cola: solo con el panel abierto

def guardar_ajustes():
    try:
        with open(AJUSTES, "w", encoding="utf-8") as f:
            json.dump(ajustes, f, ensure_ascii=False, indent=2)
    except OSError:
        pass

def corto(texto, n):
    return texto if len(texto) <= n else texto[:n - 1].rstrip() + "…"

def bajar(url):
    global cierre_avisado
    cierre_avisado = False
    for k in modos_elegidos():
        descargas.agregar(url, k, ajustes["carpeta"])
    seguir_descargas(False)

def abrir(ruta, senalar=False):
    """Abre un archivo o carpeta; con senalar, lo muestra dentro de su carpeta."""
    try:
        if senalar and os.path.isfile(ruta): subprocess.Popen(f'explorer /select,"{os.path.normpath(ruta)}"')
        else: os.startfile(ruta)
    except OSError:
        pass

# Franja de abajo: abre el panel, y muestra el avance mientras se usa la lista.
tira = tk.Frame(pie, bg=TARJETA, cursor="hand2")
tira.pack(side="bottom", fill="x", pady=(6, 0))
tira_n = letrero(tira, "", 9, TEXTO, peso="bold", anchor="w", padx=10, pady=4)
tira_n.pack(side="left")
tira_v = letrero(tira, "", 9, VERDE, peso="bold", padx=10)
tira_v.pack(side="right")
tira_b = tk.Frame(tira, bg=VERDE, height=3)
esquinas(tira)
pista.pack(side="bottom", fill="x", pady=(4, 0))
for w in (tira, tira_n, tira_v):
    w.bind("<Button-1>", lambda e: panel_videos())

def pintar_tira():
    activas = descargas.activas()
    ultima = descargas.lista[-1] if descargas.lista else None
    d = next((x for x in activas if x.estado == "bajando"), None)
    if d:
        tira_n.config(text=corto(d.titulo, 34), fg=TEXTO)
        tira_v.config(text=f"{d.pct}%" + (f" · {len(activas) - 1} en cola" if len(activas) > 1 else ""), fg=VERDE)
        tira_b.place(x=0, rely=1, anchor="sw", relwidth=d.pct / 100)
        return
    tira_b.place_forget()
    if ultima and ultima is not avisada and ultima.estado in ("lista", "error"):
        bien = ultima.estado == "lista"
        tira_n.config(text=corto(ultima.titulo, 34), fg=TEXTO)
        tira_v.config(text="Listo" if bien else "No se pudo", fg=VERDE if bien else ROJO)
    else:
        tira_n.config(text="Bajar un video", fg=TEXTO)
        tira_v.config(text="YouTube · Instagram · TikTok · Facebook", fg=SUAVE)

def seguir_descargas(repetir=True):
    pintar_tira()
    if pintar_cola: pintar_cola()
    if repetir: v.after(300 if pintar_cola or descargas.activas() else 1000, seguir_descargas)

def panel_videos(motivo=""):
    """Panel para bajar videos. Al volver a la lista, las descargas siguen."""
    global editando, pintar_cola, avisada
    editando = True
    avisada = descargas.lista[-1] if descargas.lista else None
    pie.pack_forget()
    franja.pack_forget()
    avisar("")
    for h in cuerpo.winfo_children():
        h.destroy()
    titulo.config(text="Bajar video")

    letrero(cuerpo, "Enlace de YouTube, Instagram, TikTok o Facebook", 9, SUAVE, peso="bold", anchor="w").pack(fill="x", pady=(5, 1))
    m = tk.Frame(cuerpo, bg=CAMPO)
    m.pack(fill="x")
    enlace = tk.Entry(m, bg=CAMPO, fg=TEXTO, insertbackground=NARANJA, selectbackground=NARANJA, selectforeground=TINTA, relief="flat", font=("Segoe UI", 10))
    enlace.pack(side="left", fill="x", expand=True, ipady=5, padx=(10, 4))
    dice = letrero(cuerpo, motivo, 9, ROJO, anchor="w", justify="left", wraplength=ANCHO - 30)

    def decir(texto):
        dice.config(text=texto)
        if texto: dice.pack(fill="x", pady=(3, 0), after=m)
        else: dice.pack_forget()
        ajustar()

    def copiado():
        try:
            return v.clipboard_get().strip()
        except tk.TclError:
            return ""

    def pegar():
        enlace.delete(0, "end")
        enlace.insert(0, copiado())
        enlace.focus_set()
        decir("" if valido(enlace.get()) else "Lo copiado no es un enlace de esos sitios.")

    def empezar(e=None):
        url = enlace.get().strip()
        if not valido(url):
            decir("Pega un enlace https de YouTube, Instagram, TikTok o Facebook.")
            enlace.focus_set()
            return
        enlace.delete(0, "end")
        decir("")
        bajar(url)

    boton(m, "Pegar", pegar, NARANJA, CAMPO, padx=12).pack(side="right", fill="y")
    esquinas(m)
    enlace.bind("<Return>", empezar)

    q = tk.Frame(cuerpo, bg=FONDO)
    q.pack(fill="x", pady=(8, 2))
    letrero(q, "Qué bajar", 9, SUAVE, peso="bold").pack(side="left")
    letrero(q, "puedes marcar varias", 8, SUAVE).pack(side="right")
    modos = tk.Frame(cuerpo, bg=FONDO)
    modos.pack(fill="x")
    for i in range(3): modos.columnconfigure(i, weight=1, uniform="m")
    explica = letrero(cuerpo, "", 8, SUAVE, anchor="w", justify="left", wraplength=ANCHO - 30)
    explica.pack(fill="x", pady=(3, 0))

    def elegir_modo(k=None):
        """Marca o desmarca un modo. Siempre queda al menos uno."""
        marcados = modos_elegidos()
        if k:
            nuevos = [c for c in MODOS if (c in marcados) != (c == k)]
            if nuevos:
                marcados = nuevos
                ajustes["modo"] = ",".join(marcados)
                guardar_ajustes()
        for h in modos.winfo_children():
            h.destroy()
        for i, (c, (n, _, _)) in enumerate(MODOS.items()):
            s = c in marcados
            b = boton(modos, ("✓ " if s else "") + n, lambda c=c: elegir_modo(c), TINTA if s else TEXTO, NARANJA if s else CAMPO, padx=4)
            b.grid(row=i // 3, column=i % 3, sticky="ew", padx=(0, 4) if i % 3 < 2 else 0, pady=(0, 4))
            esquinas(b)
        explica.config(text=MODOS[marcados[0]][1] if len(marcados) == 1 else "De cada enlace salen: " + ", ".join(MODOS[c][0] for c in marcados) + ".")
        ajustar()

    q = tk.Frame(cuerpo, bg=CAMPO)
    q.pack(fill="x", pady=(9, 0))
    tk.Frame(q, bg=NARANJA, width=4).pack(side="left", fill="y")
    rotulo = tk.Frame(q, bg=CAMPO)
    donde = letrero(rotulo, "", 10, TEXTO, peso="bold", anchor="w")

    def ver_carpeta():
        c = ajustes["carpeta"]
        donde.config(text=c if len(c) <= 28 else "…" + c[-27:])

    def cambiar():
        c = filedialog.askdirectory(parent=v, title="Dónde guardar los videos", initialdir=ajustes["carpeta"])
        if c:
            ajustes["carpeta"] = os.path.normpath(c)
            guardar_ajustes()
            ver_carpeta()

    def abrir_carpeta():
        try:
            os.makedirs(ajustes["carpeta"], exist_ok=True)
        except OSError as e:
            decir(f"No se pudo abrir la carpeta: {e.strerror}")
            return
        abrir(ajustes["carpeta"])

    for b in (boton(q, "Cambiar", cambiar, TINTA, NARANJA, padx=8), boton(q, "Abrir", abrir_carpeta, TEXTO, FONDO, padx=8)):
        b.pack(side="right", padx=(0, 6))
        esquinas(b, CAMPO)
    letrero(rotulo, "Guardar en", 9, NARANJA, peso="bold", anchor="w").pack(fill="x")
    donde.pack(fill="x")
    rotulo.pack(side="left", fill="x", padx=(8, 0), pady=5)
    esquinas(q)
    ver_carpeta()

    def volver():
        global editando, pintar_cola, avisada
        editando, pintar_cola = False, None
        avisada = next((x for x in descargas.lista[::-1] if x.estado in ("lista", "error", "cancelada")), None)
        v.unbind("<Escape>")
        for h in cuerpo.winfo_children():
            h.destroy()
        pie.pack(fill="x", padx=12, pady=(6, 9))
        lienzo.yview_moveto(0)
        pintar_tira()
        pintar()

    fin = tk.Frame(cuerpo, bg=FONDO)
    fin.pack(fill="x", pady=(9, 6))
    for b in (boton(fin, "Bajar", empezar, TINTA, NARANJA, 10, 18, 6), boton(fin, "Volver a mis tareas", volver, TEXTO, CAMPO, 10, 12, 6)):
        b.pack(side="left", padx=(0, 6))
        esquinas(b)

    cola = tk.Frame(cuerpo, bg=FONDO)
    cola.pack(fill="x", pady=(2, 8))
    vivos, forma = {}, [None]

    def detalle(d):      # el mismo video puede estar varias veces: se dice cual es cual
        return d.detalle if d.estado == "lista" else f"{MODOS[d.modo][0]} · {d.detalle}"

    def fila_video(d):
        f = tk.Frame(cola, bg=TARJETA)
        f.pack(fill="x", pady=1)
        lado = tk.Frame(f, bg=TARJETA)
        lado.pack(side="right", anchor="n", padx=(0, 5), pady=3)
        if d.estado in ("espera", "bajando"):
            acciones = [("Cancelar", lambda: descargas.cancelar(d), ROJO)]
        elif d.estado == "lista" and d.modo == "imagenes":
            def copiar():
                v.clipboard_clear()
                v.clipboard_append(d.archivo)
                vivos[d][0].config(text="Ruta copiada. Pégasela a Claude.")
            acciones = [("Abrir", lambda: abrir(d.archivo), VERDE), ("Copiar ruta", copiar, NARANJA)]
        elif d.estado == "lista":
            acciones = [("Ver", lambda: abrir(d.archivo), VERDE), ("Carpeta", lambda: abrir(d.archivo, True), NARANJA)]
        else:
            def otra():
                descargas.lista.remove(d)
                descargas.agregar(d.url, d.modo, d.carpeta)
            acciones = [("Reintentar", otra, NARANJA)]
        for n, a, c in acciones:
            boton(lado, n, a, c, TARJETA, padx=5, pady=2).pack(side="left")
        x = tk.Frame(f, bg=TARJETA)
        x.pack(side="left", fill="x", expand=True, padx=(10, 0), pady=(3, 6))
        letrero(x, corto(d.titulo, 70), 9, TEXTO, peso="bold", anchor="w", justify="left", wraplength=250).pack(fill="x")
        det = letrero(x, detalle(d), 8, ROJO if d.estado == "error" else SUAVE, anchor="w", justify="left", wraplength=250)
        det.pack(fill="x")
        av = tk.Frame(f, bg=VERDE, height=3)
        vivos[d] = det, av
        esquinas(f)

    def pintar_cola_():
        nueva_forma = [(id(d), d.estado, d.titulo) for d in descargas.lista]
        if nueva_forma != forma[0]:
            forma[0] = nueva_forma
            vivos.clear()
            for h in cola.winfo_children():
                h.destroy()
            for d in descargas.lista[::-1]:
                fila_video(d)
            ajustar()
        for d, (det, av) in vivos.items():
            if d.estado == "bajando":
                det.config(text=detalle(d))
                av.place(x=0, rely=1, anchor="sw", relwidth=d.pct / 100)

    pintar_cola = pintar_cola_
    if valido(copiado()) and not any(d.url == copiado() for d in descargas.lista):
        enlace.insert(0, copiado())
    v.bind("<Escape>", lambda e: volver())
    elegir_modo()
    decir(motivo)
    pintar_cola()
    lienzo.yview_moveto(0)
    mover_barra()
    enlace.focus_set()

# ---------- el ropero ----------
MUESTRAS = {}

def panel_ropero():
    """Tienda y armario del cuy. Al tocar algo se lo prueba; si no es suyo, abajo sale el precio."""
    global editando
    if editando:
        if not en_ropero[0]: escena.decir("Primero termina lo que tienes abierto", 24)
        return
    editando = en_ropero[0] = True
    pie.pack_forget()
    franja.pack_forget()
    avisar("")
    for h in cuerpo.winfo_children():
        h.destroy()
    prueba, est = dict(despensa["puesto"]), {"tipo": "cabeza", "elegida": None}
    arriba_, abajo_ = tk.Frame(v, bg=FONDO, padx=12), tk.Frame(v, bg=FONDO, padx=12)
    arriba_.pack(fill="x", before=zona)
    abajo_.pack(fill="x", after=zona)
    fijos[:] = arriba_, abajo_
    lugares = tk.Frame(arriba_, bg=FONDO)
    lugares.pack(fill="x", pady=(5, 0))
    for i in range(4): lugares.columnconfigure(i, weight=1, uniform="l")
    caja = tk.Frame(arriba_, bg=TARJETA)
    caja.pack(fill="x", pady=(3, 6))
    dice = letrero(caja, "", 9, TEXTO, peso="bold", anchor="w", justify="left", wraplength=230, padx=10, pady=9)
    dice.pack(side="left")
    comprar = boton(caja, "", lambda: pagar(), TINTA, NARANJA, 9, 12, 5)
    esquinas(caja)
    rejilla = tk.Frame(cuerpo, bg=FONDO)
    rejilla.pack(fill="x")
    for i in range(4): rejilla.columnconfigure(i, weight=1, uniform="r")

    def tocar(k):
        """Se pone, se quita o se prueba."""
        tipo, nombre, precio, _ = ropero.COSAS[k]
        est["elegida"] = None
        if k in despensa["tengo"]:
            if despensa["puesto"].get(tipo) == k and prueba.get(tipo) == k: del despensa["puesto"][tipo]
            else: despensa["puesto"][tipo] = k
            guardar_despensa()
            prueba.clear()
            prueba.update(despensa["puesto"])
        else:
            prueba.clear()
            prueba.update(despensa["puesto"])
            prueba[tipo] = est["elegida"] = k
        escena.vestir(prueba)
        mostrar()

    def pagar():
        k = est["elegida"]
        precio = ropero.COSAS[k][2] if k else -1
        if precio < 0 or k in despensa["tengo"] or despensa["monedas"] < precio: return
        despensa["monedas"] -= precio
        despensa["tengo"].append(k)
        despensa["puesto"][ropero.COSAS[k][0]] = k
        guardar_despensa()
        est["elegida"] = None
        escena.celebrar(premio=f"¡{ropero.COSAS[k][1]}!")
        mostrar()

    def cambiar_lugar(t):
        est["tipo"], est["elegida"] = t, None
        prueba.clear()
        prueba.update(despensa["puesto"])
        escena.vestir(prueba)
        lienzo.yview_moveto(0)
        mostrar()

    def mostrar():
        titulo.config(text=f"● {despensa['monedas']}")
        for p in (lugares, rejilla):
            for h in p.winfo_children():
                h.destroy()
        for i, (t, n) in enumerate(ropero.TIPOS):
            s = t == est["tipo"]
            b = boton(lugares, n, lambda t=t: cambiar_lugar(t), TINTA if s else TEXTO, NARANJA if s else CAMPO, padx=4)
            b.grid(row=i // 4, column=i % 4, sticky="ew", padx=(0, 4) if i % 4 < 3 else 0, pady=(0, 4))
            esquinas(b)
        k = est["elegida"]
        comprar.pack_forget()
        if k:
            _, nombre, precio, _ = ropero.COSAS[k]
            falta = precio - despensa["monedas"]
            dice.config(text=f"{nombre}: se gana con {-precio} días seguidos" if precio < 0 else f"{nombre}: te faltan {falta} monedas" if falta > 0 else nombre)
            if precio >= 0 >= falta:
                comprar.config(text=f"Comprar · {precio}")
                comprar.pack(side="right", padx=8)
        else:
            dice.config(text=f"{despensa['monedas']} monedas. Tienes {len(despensa['tengo'])} de {len(ropero.COSAS)} cosas. Toca una para probarla.")
        cosas = sorted((c for c, x in ropero.COSAS.items() if x[0] == est["tipo"]), key=lambda c: (c not in despensa["tengo"], c not in ropero.NUEVAS, ropero.COSAS[c][2] < 0, ropero.COSAS[c][2]))
        for i, c in enumerate(cosas):
            _, nombre, precio, _ = ropero.COSAS[c]
            mio, puesta = c in despensa["tengo"], despensa["puesto"].get(est["tipo"]) == c
            tono = CAMPO if c == k or puesta else TARJETA
            if c not in MUESTRAS: MUESTRAS[c] = muestra(c)
            f = tk.Frame(rejilla, bg=tono)
            f.grid(row=i // 4, column=i % 4, sticky="nsew", padx=(0, 4) if i % 4 < 3 else 0, pady=(0, 4))
            partes = [f, tk.Label(f, image=MUESTRAS[c], bg=tono, height=46, width=84), letrero(f, nombre, 8, TEXTO, wraplength=84, height=2),
                      letrero(f, "✓ Puesto" if puesta else "Tuyo" if mio else f"{-precio} días" if precio < 0 else f"● {precio}", 8, VERDE if mio else SUAVE if precio < 0 or precio > despensa["monedas"] else "#ffd45c", peso="bold")]
            for w in partes:
                if w is not f: w.pack(fill="x")
                w.config(cursor="hand2")
                w.bind("<Button-1>", lambda e, c=c: tocar(c))
            esquinas(f)
        ajustar()

    def volver():
        global editando
        editando = en_ropero[0] = False
        v.unbind("<Escape>")
        escena.vestir(despensa["puesto"])
        for h in cuerpo.winfo_children() + fijos:
            h.destroy()
        fijos.clear()
        pie.pack(fill="x", padx=12, pady=(6, 9))
        lienzo.yview_moveto(0)
        pintar()

    fin = boton(abajo_, "Volver a mis tareas", volver, TEXTO, CAMPO, 10, 12, 6)
    fin.pack(side="left", pady=(6, 10))
    esquinas(fin)
    if despensa["postales"]:
        b = boton(abajo_, f"Postales ({len(despensa['postales'])})", ver_postales, NARANJA, CAMPO, 10, 12, 6)
        b.pack(side="left", padx=6, pady=(6, 10))
        esquinas(b)
    firma = letrero(abajo_, "hecho por bod", 8, SUAVE, cursor="hand2")
    firma.pack(side="right", pady=(6, 10))
    firma.bind("<Button-1>", lambda e: webbrowser.open("https://github.com/Shamuel666z/mis-tareas"))
    v.bind("<Escape>", lambda e: volver())
    lienzo.yview_moveto(0)
    mostrar()

en_ropero = [False]

def cerrar_app():
    """Con una descarga a medias, la primera vez avisa; la segunda, la corta y cierra."""
    global cierre_avisado
    if descargas.activas() and not cierre_avisado:
        cierre_avisado = True
        if editando and not pintar_cola:      # hay una tarea a medio escribir: no se toca
            titulo.config(text="Bajando video. ¿Cerrar?")
        else:
            panel_videos("Todavía se está bajando un video. Cierra otra vez para cancelarlo y salir.")
        return
    descargas.cancelar_todo()
    v.destroy()

v.protocol("WM_DELETE_WINDOW", cerrar_app)

def revisar():
    v.after(5000, revisar)
    if hoy() != dia_pintado: ayudas.respaldar(LISTA, hoy())
    if hoy() != dia_saludo and datetime.datetime.now().hour >= 6: saludar()
    if not editando and (actualizar() or hoy() != dia_pintado):
        pintar()

abiertas.update(t["id"] for t in tareas if t.get("abierto"))
vestir()
v.bind_all("<Button-1>", escena.tocar, add="+")
v.bind_all("<Key>", escena.tocar, add="+")
if despensa["fuera"]: escena.irse(True)
pintar_mandos()
pintar_opciones()
seguir_descargas()
if aviso_inicial: avisar(aviso_inicial)
pintar()
v.update_idletasks()
v.geometry(f"+{v.winfo_screenwidth() - v.winfo_reqwidth() - 30}+{max(0, v.winfo_screenheight() - v.winfo_reqheight() - 110)}")
nueva.focus_set()
ver_reloj()
v.after(5000, revisar)
if __name__ == "__main__":
    v.after(900, saludar)
    v.after(1500, seguir_paseo)
    v.mainloop()
