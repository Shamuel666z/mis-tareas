# Mis Tareas. Copyright (c) 2026 bod (Shamuel666z). Licencia MIT: conserva este aviso. https://github.com/Shamuel666z/mis-tareas
"""Lo que no se ve: copias de seguridad, entender lo que se escribe y tareas que se repiten. Sin interfaz."""
import calendar, datetime, json, os, re, shutil, unicodedata

# ---------- la lista y sus copias ----------
COPIAS = 7

def leer_lista(ruta):
    """Lee la lista. Si no es una lista de tareas, da ValueError."""
    with open(ruta, encoding="utf-8-sig") as f:
        datos = json.load(f)
    if not isinstance(datos, list) or not all(isinstance(t, dict) for t in datos):
        raise ValueError("no es una lista de tareas")
    return datos

def copias(ruta):
    """Las copias diarias, de la mas nueva a la mas vieja."""
    carpeta, base = os.path.join(os.path.dirname(ruta), "respaldos"), os.path.splitext(os.path.basename(ruta))[0]
    if not os.path.isdir(carpeta): return []
    return [os.path.join(carpeta, n) for n in sorted(os.listdir(carpeta), reverse=True) if re.fullmatch(re.escape(base) + r"\.\d{4}-\d\d-\d\d\.json", n)]

def respaldar(ruta, hoy):
    """Pone al dia la copia de hoy y deja solo las ultimas 7."""
    carpeta, base = os.path.join(os.path.dirname(ruta), "respaldos"), os.path.splitext(os.path.basename(ruta))[0]
    try:
        os.makedirs(carpeta, exist_ok=True)
        destino = os.path.join(carpeta, f"{base}.{hoy.isoformat()}.json")
        shutil.copyfile(ruta, destino + ".tmp")
        os.replace(destino + ".tmp", destino)
        for vieja in copias(ruta)[COPIAS:]: os.remove(vieja)
    except OSError:
        pass

def recuperar(ruta):
    """(tareas, fecha) de la copia buena mas nueva, o (None, "")."""
    for c in copias(ruta):
        try:
            return leer_lista(c), c[-15:-5]
        except (OSError, ValueError):
            pass
    return None, ""

# ---------- tareas que se repiten ----------
# "dias:N" cada N dias · "semana:0,3" cada lunes y jueves · "mes:N:D" cada N meses, el dia D
DIAS = "lunes martes miércoles jueves viernes sábado domingo".split()
MESES = "enero febrero marzo abril mayo junio julio agosto septiembre octubre noviembre diciembre".split()

def sumar_meses(f, n, dia):
    a = f.year * 12 + f.month - 1 + n
    return datetime.date(a // 12, a % 12 + 1, min(dia, calendar.monthrange(a // 12, a % 12 + 1)[1]))

def siguiente(repite, fecha, despues):
    """La proxima vez, siguiendo el ritmo de fecha y siempre pasado el dia 'despues'."""
    tipo, _, resto = repite.partition(":")
    tope = max(fecha, despues)
    if tipo == "dias":
        n = max(1, int(resto))
        return fecha + datetime.timedelta(((tope - fecha).days // n + 1) * n)
    if tipo == "semana":
        dias = {int(x) for x in resto.split(",")} & set(range(7))
        if not dias: raise ValueError(repite)
        return next(f for f in (tope + datetime.timedelta(i) for i in range(1, 8)) if f.weekday() in dias)
    if tipo == "mes":
        n, dia = map(int, resto.split(":"))
        n, i = max(1, n), 0 if dia > fecha.day else 1
        while sumar_meses(fecha, i * n, max(1, dia)) <= tope: i += 1
        return sumar_meses(fecha, i * n, max(1, dia))
    raise ValueError(repite)

def decir_repite(repite):
    try:
        tipo, _, resto = repite.partition(":")
        if tipo == "dias":
            n = int(resto)
            return "Cada día" if n == 1 else "Cada semana" if n == 7 else f"Cada {n // 7} semanas" if n % 7 == 0 else f"Cada {n} días"
        if tipo == "semana":
            d = [DIAS[int(x)] for x in resto.split(",")]
            return "Cada " + (", ".join(d[:-1]) + " y " + d[-1] if len(d) > 1 else d[0])
        if tipo == "mes":
            n, dia = map(int, resto.split(":"))
            return ("Cada mes" if n == 1 else "Cada año" if n == 12 else f"Cada {n} meses") + f", el {dia}"
    except (ValueError, IndexError):
        pass
    return ""

# ---------- entender lo que se escribe ----------
def plano(s):
    """Minusculas y sin tildes, del mismo largo que el original."""
    return "".join((unicodedata.normalize("NFD", c)[0].lower() + " ")[0] for c in s)

DIA = r"(?:lunes|martes|miercoles|jueves|viernes|sabado|domingo)"
CORTOS = {plano(m)[:3]: i for i, m in enumerate(MESES, 1)} | {"set": 9}
MES = "(?:" + "|".join([plano(m) for m in MESES] + ["setiembre", "sept"] + list(CORTOS)) + ")"
CUANTOS = {"un": 1, "una": 1, "dos": 2, "tres": 3, "cuatro": 4}
NUM = r"(\d{1,3}|un|una|dos|tres|cuatro)"
ANTES = r"\b(?:para |antes d)?"

def interpretar(texto, hoy):
    """Saca de una frase la fecha, la urgencia, la repeticion y el link. Lo que queda es el nombre.
    cuando: una fecha, "sin", "idea", o None si no dice nada."""
    r = dict(nombre="", cuando=None, urgente=False, dificil=False, repite="", link="")
    s = texto
    mas = lambda n: hoy + datetime.timedelta(n)
    dia_num = lambda p: DIAS.index(next(d for d in DIAS if plano(d) == p))

    def sacar(patron, valor=lambda m: True):
        """Busca, calcula y, solo si dio algo, quita ese pedazo de la frase."""
        nonlocal s
        m = re.search(patron, plano(s))
        if not m: return None
        try:
            x = valor(m)
        except (ValueError, OverflowError):
            return None
        if x is not None: s = s[:m.start()] + " " + s[m.end():]
        return x

    m = re.search(r"https?://\S+", s)
    if m: r["link"], s = m[0], s[:m.start()] + " " + s[m.end():]
    if not sacar(r"\bno (?:es )?urgente\b"):
        r["urgente"] = bool(sacar(r"\b(?:muy |es )?urgente\b|!!+"))

    cuanto = lambda x: CUANTOS.get(x) or int(x)
    def unidad(m):
        n = cuanto(m[1])
        if not n: return None
        return f"mes:{n}:0" if m[2] == "mes" else f"dias:{n * (7 if m[2] == 'semana' else 1)}"
    def dia_mes(m):
        return f"mes:1:{int(m[1])}" if 1 <= int(m[1]) <= 31 else None
    r["repite"] = (
        sacar(rf"\b(?:cada|todos los) ({DIA}s?(?:(?:, ?y |, ?| y ){DIA}s?)*)\b",
              lambda m: "semana:" + ",".join(map(str, sorted({dia_num(d) for d in re.findall(DIA, m[1])}))))
        or sacar(r"\b(?:el |los )?(?:dia )?(\d{1,2}) de cada mes\b", dia_mes)
        or sacar(r"\bcada (?:mes,? el )?(?:dia )?(\d{1,2})(?: del? mes)?\b(?! (?:dia|semana|mes|hora|minuto|segundo|video))", dia_mes)
        or sacar(rf"\bcada {NUM} (dia|semana|mes)(?:e?s)?\b", unidad)
        or sacar(r"\b(?:cada dia|todos los dias)\b", lambda m: "dias:1")
        or sacar(r"\b(?:cada semana|todas las semanas)\b", lambda m: "dias:7")
        or sacar(r"\bcada quincena\b", lambda m: "dias:15")
        or sacar(r"\b(?:cada mes|todos los meses)\b", lambda m: "mes:1:0")
        or sacar(r"\b(?:cada ano|todos los anos)\b", lambda m: "mes:12:0") or "")

    def con_mes(m):
        mes = CORTOS[m[2][:3]]
        if m[3]: return datetime.date(int(m[3]), mes, int(m[1]))
        f = datetime.date(hoy.year, mes, int(m[1]))
        return f if f >= hoy else f.replace(year=hoy.year + 1)
    def con_barra(m):
        a = int(m[3]) + (2000 if len(m[3]) == 2 else 0) if m[3] else 0
        f = datetime.date(a or hoy.year, int(m[2]), int(m[1]))
        return f if a or f >= hoy else f.replace(year=hoy.year + 1)
    def faltan(m):
        n = cuanto(m[1])
        return sumar_meses(hoy, n, hoy.day) if m[2] == "mes" else mas(n * (7 if m[2] == "semana" else 1))
    def solo_dia(m):
        d = int(m[1])
        return siguiente(f"mes:1:{d}", mas(-1), mas(-1)) if 1 <= d <= 31 else None
    r["cuando"] = (
        sacar(r"^\s*idea\s*:", lambda m: "idea") or sacar(r"\bsin fecha\b", lambda m: "sin")
        or sacar(r"\b(?:para |de )?pasado manana\b", lambda m: mas(2))
        or sacar(rf"{ANTES}(?:el )?(?:{DIA},? )?(\d{{1,2}})(?: de)? ({MES})\b\.?(?: (?:del? )?(\d{{4}})\b)?", con_mes)
        or sacar(r"\b(?:para |antes d)?(?:el |para )(\d{1,2})/(\d{1,2})(?:/(\d{4}|\d\d))?\b", con_barra)
        or sacar(rf"\b(?:en|dentro de) {NUM} (dia|semana|mes)(?:e?s)?\b", faltan)
        or sacar(rf"(?<!\bdel )(?<!\bde ){ANTES}(?:el |este )?(?:proximo )?({DIA})(?: que viene| proximo)?\b(?! (?:santo|negro))",
                 lambda m: mas((dia_num(m[1]) - hoy.weekday() - 1) % 7 + 1))
        or sacar(r"(?<!\bla )\b(?:para |de )?manana\b", lambda m: mas(1))
        or sacar(r"\b(?:para |de )?hoy\b", lambda m: hoy)
        or sacar(rf"{ANTES}el (?:dia )?(\d{{1,2}})\s*$", solo_dia))
    r["dificil"] = bool(sacar(r"\b(?:muy |es )?dificil[\s.,]*$"))

    if r["repite"]:
        if not isinstance(r["cuando"], datetime.date):
            tipo = r["repite"].split(":")[0]
            fijo = tipo == "semana" or tipo == "mes" and not r["repite"].endswith(":0")
            r["cuando"] = siguiente(r["repite"], mas(-1), mas(-1)) if fijo else hoy
        if r["repite"].endswith(":0") and r["repite"].startswith("mes"):
            r["repite"] = r["repite"][:-1] + str(r["cuando"].day)
    n = re.sub(r"\s+([,.;:])", r"\1", " ".join(s.split())).strip(" ,;:-")
    r["nombre"] = re.sub(r"(?i)\s+(?:para|el)$", "", n) or " ".join(texto.split())
    return r
