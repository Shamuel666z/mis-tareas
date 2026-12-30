# Mis Tareas. Copyright (c) 2026 bod (Shamuel666z). Licencia MIT: conserva este aviso. https://github.com/Shamuel666z/mis-tareas
"""El cuy de Mis tareas: su cocina en pixel art, dibujada por codigo, sin imagenes externas."""
import datetime, math, random, time, tkinter as tk
import ropero

E, AN, AL = 4, 100, 40            # tamaño del pixel y medidas de la escena
COL = dict(o="#d08a4c", O="#9c5f33", w="#fff3df", W="#d8c7aa", d="#8a5230", p="#f29c93", e="#241512", r="#ef5b5b",
           a="#d9ab62", A="#a97b40", y="#fff0b8", k="#b89a72", K="#94774f", g="#6fbf5b", G="#3f8a4d",
           t="#7a5236", T="#573826", c="#2b3140", C="#56617a",
           m="#fff8ea", M="#dccbb0", X="#4a2817",      # sabanas de la camita y contorno del cuy
           u="#6673d6", U="#4a55ad", b="#4f9fd0", n="#ffd45c", N="#e0a93a", R="#b8383f", l="#dfe8e8")

ARRIBA = [".....ooooowwwwdddo....", "...oooooowwwwdpdoooo..", "..ooooooowwwwddoooooo."]
OJOS = [".oooooooowwwwooewooow.", ".oooooooowwwwooeeowwwp", "oooooooowwwwwoooowwwwp"]
CERRADO = [".oooooooowwwwoooooooo.", ".oooooooowwwwoeeeowwwp", "oooooooowwwwwoooowwwwp"]
BOCA = ["oooooooowwwwwwopowwew.", "oooooooowwwwwwwwwwww.."]
MUERDE = ["oooooooowwwwwwopowwwe.", "oooooooowwwwwwwwwwwe.."]
PANZA = [".ooooooowwwwwwwwwww...", ".OOooooowwwwwwwwwww...", "..OOOOOOWWWWWWWWWW...."]
MANOS = [".ooooooowwwwwwwwwppp..", ".OOooooowwwwwwwwwww...", "..OOOOOOWWWWWWWWWW...."]
MANOS2 = [".ooooooowwwwwwwwwww...", ".OOooooowwwwwwwwwppp..", "..OOOOOOWWWWWWWWWW...."]
P1, P2, P3 = ["....pp.......pp......."], ["...pp.........pp......"], [".....pp.....pp........"]
POSES = dict(pie=ARRIBA + OJOS + BOCA + PANZA + P1, paso1=ARRIBA + OJOS + BOCA + PANZA + P2, paso2=ARRIBA + OJOS + BOCA + PANZA + P3,
             parpadeo=ARRIBA + CERRADO + BOCA + PANZA + P1, masca=ARRIBA + OJOS + MUERDE + MANOS + P1, traga=ARRIBA + CERRADO + BOCA + MANOS + P1,
             dormir=ARRIBA + CERRADO + BOCA + PANZA, tecla1=ARRIBA + OJOS + BOCA + MANOS + P1, tecla2=ARRIBA + OJOS + BOCA + MANOS2 + P1)
CORAZON = [".r.r.", "rrrrr", "rrrrr", ".rrr.", "..r.."]
ZETA = ["bbb", "..b", ".b.", "bbb"]
PAPA = [["..aaaa.", ".aaaaaa", "aaaAaaa", "aaaaaAa", ".AaaaA.", "..AAA.."], ["...aaa.", "..yaaaa", ".yyAaaa", ".yyaaAa", "..yaaA.", "...AA.."],
        [".......", "....aa.", "...yaaa", "...yyaa", "....yA.", "......."]]
SOPA = ["..w...w", ".w...w.", "yyyyyyy", "bbbbbbb", "bbbbbbb", ".bbbbb."]
AREPA = [".......", "..yyyy.", ".yyKyyy", ".yyyyKy", ".OOOOOO", "..OOOO."]
MAZORCA = [".......", "g.nnnnn", "ggnNnNn", "GgnnnnN", "G.NnNnn", "......."]
PELOTA = [".rrr.", "rrwrr", "rwwwr", "rrwrr", ".rrr."]
OLLA = ["....ll....", ".llllllll.", "lrrrrrrrrl", ".rrrrrrrr.", ".rrrrrrrr.", ".RRRRRRRR."]
SARTEN = ["..........", "..........", "..........", ".yyyyyy...", "llllllllTT", ".llllll..."]
MESA = ["....lllllllllll", "....lcccccccccl", "....lcccccccccl", "....lcccccccccl", "....lcccccccccl", "....lcccccccccl", "....lllllllglll",
        "........WWW....", "..wwwwWWWWWWW..", "aaaaaaaaaaaaaaa", "AAAAAAAAAAAAAAA", ".tt.........tt.", ".tt.........tt.", ".tt.........tt."]

COL.update(ropero.COLORES)

def contorno(filas):
    """Le pone un borde oscuro de un pixel, para que no se pierda con el fondo. Crece uno por cada lado."""
    an = len(filas[0]) + 2
    g = ["." * an] + ["." + f + "." for f in filas] + ["." * an]
    lleno = lambda x, y: 0 <= y < len(g) and 0 <= x < an and g[y][x] != "."
    return ["".join("X" if c == "." and (lleno(x - 1, y) or lleno(x + 1, y) or lleno(x, y - 1) or lleno(x, y + 1)) else c
                    for x, c in enumerate(f)) for y, f in enumerate(g)]

def bloques(an, al, *partes):
    """Arma un dibujo con rectangulos: (color, x, y, ancho, alto)."""
    g = [["."] * an for _ in range(al)]
    for c, x, y, w, h in partes:
        for j in range(y, y + h): g[j][x:x + w] = c * w
    return ["".join(f) for f in g]

# La camita: vacia y tendida; la cobija abultada, y la tabla de adelante, que van encima del cuy dormido.
CAMA = bloques(28, 14, ("t", 0, 0, 2, 14), ("a", 0, 0, 2, 1), ("t", 26, 4, 2, 10), ("a", 26, 4, 2, 1), ("w", 2, 8, 24, 3), ("m", 2, 6, 8, 3), ("M", 2, 8, 8, 1),
               ("u", 11, 7, 15, 4), ("m", 11, 7, 2, 4), ("n", 16, 8, 1, 1), ("n", 20, 9, 1, 1), ("n", 24, 8, 1, 1), ("t", 0, 11, 28, 2), ("T", 2, 12, 24, 1))
COBIJA = bloques(15, 12, ("u", 3, 0, 9, 1), ("u", 1, 1, 13, 2), ("u", 0, 3, 15, 9), ("U", 13, 4, 2, 8), ("U", 2, 11, 13, 1), ("m", 0, 3, 2, 9), ("m", 1, 1, 2, 2),
                 *(("n", x, y, 1, 1) for x, y in ((5, 2), (9, 4), (5, 6), (12, 2), (9, 8), (5, 10), (12, 6))))
TABLA = bloques(28, 3, ("t", 0, 0, 28, 1), ("T", 2, 1, 24, 1), ("t", 0, 1, 2, 2), ("t", 26, 1, 2, 2))

# La casa: techo, paredes y una ventanita, detras de la cama. Los colores los cambia ropero.py
CASA = bloques(32, 28, *(("r" if i % 3 else "R", 14 - i * 2 + (i > 6), i, 4 + i * 4 - 2 * (i > 6), 1) for i in range(8)),
               ("a", 3, 8, 26, 20), ("A", 3, 8, 26, 1), ("A", 3, 12, 26, 1), ("A", 3, 16, 26, 1), ("t", 2, 8, 2, 20), ("t", 28, 8, 2, 20), ("n", 14, 4, 4, 2))
MALETA = ["..TTT..", ".aaaaa.", "aarrraa", "aarrraa", "aaaaaaa", ".j...j."]
NOTA = ["wwwwwww", "wKKKKww", "wwwwwww", "wKKKwrw", "wwwwwww"]
LAPIZ = ["...nn", "..nn.", ".nn..", "e...."]
CUADERNO = ["wwwwwwwwwww", "wKKKKKKwKKw", "bbbbbbbbbbb"]

def imagen(filas, espejo=False, z=E):
    im = tk.PhotoImage(width=len(filas[0]), height=len(filas))
    for y, f in enumerate(filas):
        for x, c in enumerate(f[::-1] if espejo else f):
            if c != ".":
                im.put(COL[c], (x, y))
    return im.zoom(z, z)

def muestra(clave):
    """Dibujo pequeño de una cosa del ropero, para su tarjeta."""
    tipo, _, _, d = ropero.COSAS[clave]
    p = {tipo: clave}
    f = {"cabeza": lambda: d[0], "cara": lambda: d[0], "nevera": lambda: d, "cuerpo": lambda: ropero.vestir(POSES["pie"], p)[ropero.TECHO:], "mesa": lambda: ropero.mesa(MESA, p),
         "cama": lambda: ropero.cama(CAMA, p), "casa": lambda: ropero.casa(CASA, p)[:18], "piso": lambda: ropero.alfombra(p)}[tipo]()
    return imagen(contorno(f), z=4 if tipo in ("cabeza", "cara", "nevera") else 2)

TARDE = "#5a3f8f #7a4799 #9e4f9b #c45a93 #e06a86 #f27f76 #fb9668 #ffae62 #ffc56b #ffd97f #ffe79b #fff0b8".split()      # de arriba a abajo

NOCHE = "#0a0f2c #0e1436 #131a41 #19214d #20295a #283267 #323b74 #3f4481 #504e8c #645894 #7a639a #90709e".split()
DIA = "#5fb4e2 #6bbbe5 #77c2e7 #83c9e9 #8fcfea #9bd6eb #a7dceb #b3e1ec #bfe6ec #cbebec #d6efec #e0f3ec".split()
CUADROS = 48                       # lo que dura una vuelta del paisaje

def cielo(hora):
    return "dia" if 6 <= hora < 16 else "tarde" if 16 <= hora < 19 else "noche"

def paisaje(momento):
    """Lo que se ve por la ventana, en cuadros ya dibujados: moverlo despues casi no gasta."""
    tonos, lejos, loma, pasto = dict(dia=(DIA, "#9ccfa0", "#79b87a", "#5ea364"), tarde=(TARDE, "#a85a78", "#7a4a6e", "#5c3a5c"), noche=(NOCHE, "#2c3a68", "#1f3d50", "#2f5f5c"))[momento]
    azar = random.Random(4)
    estrellas = [(x, azar.randrange(9), azar.randrange(16)) for x in range(0, 24, 2)]
    vuelta = 2 * math.pi / CUADROS
    salen = []
    for n in range(CUADROS):
        im = tk.PhotoImage(width=24, height=15)
        def r(c, x, y, w=1, h=1):
            a, b, x2, y2 = max(0, x), max(0, y), min(24, x + w), min(15, y + h)
            if a < x2 and b < y2: im.put(c, to=(a, b, x2, y2))
        def nube(c, x, y, w):                      # cruza y vuelve a empezar sin saltos
            x = (x + n * 32 // CUADROS) % 32 - 8
            r(c, x, y, w); r(c, x + 1, y - 1, w - 3)
        for y in range(15): r(tonos[min(11, y)], 0, y, 24)
        if momento == "noche":
            for x, y, k in estrellas:              # titilan, cada una a su tiempo
                f = (n + k) % 16
                r("#ffffff" if f < 3 else "#aab6f0" if f < 10 else "#5c68a8", x, y)
            if 30 <= n < 38:                       # estrella fugaz
                for k, c in enumerate(("#ffffff", "#b9c4ff", "#6f7bb8")): r(c, 1 + (n - 30) * 2 - k, n - 30 - k)
            r("#2b3570", 15, 0, 7, 7); r("#3a4688", 16, 1, 5, 5)      # luna con su resplandor
            r("#fff3c9", 17, 1, 3, 5); r("#fff3c9", 16, 2, 5, 3); r("#ecd9a0", 17, 4); r("#ecd9a0", 19, 2)
            nube("#454e90", 6, 8, 8)
        elif momento == "tarde":                   # sol grande que se esconde
            r("#ffc861", 12, 7, 9, 7); r("#ffc861", 13, 6, 7, 9); r("#fff3b0", 13, 7, 7, 7); r("#fffbe0", 14, 8, 5, 5)
            nube("#ff9fb0", 4, 2, 8); nube("#ffc2b0", 20, 5, 7)
        else:
            r("#ffe9a0", 17, 1, 3, 5); r("#ffe9a0", 16, 2, 5, 3); r("#ffd45c", 17, 2, 3, 3)
            nube("#ffffff", 4, 3, 8); nube("#f2fbff", 20, 7, 6)
        if momento != "noche":                     # dos pajaros que cruzan aleteando
            for dx, y in ((0, 6), (5, 4)):
                x, a = n * 32 // CUADROS - 6 + dx, (n // 2 + dx) % 2
                r("#4b2a55", x, y + a); r("#4b2a55", x + 1, y + 1 - a); r("#4b2a55", x + 2, y + a)
        for x in range(24):
            h = 4 + round(1.6 * math.sin(x / 3 + 2)); r(lejos, x, 15 - h, 1, h)
        for x in range(24):
            h = 2 + round(math.sin(x / 4)); r(loma, x, 15 - h, 1, h)
        if momento == "noche":                     # casita con la luz prendida, y luciernagas
            r("#4a3350", 17, 10, 4, 3); r("#6d4560", 16, 9, 6); r("#6d4560", 17, 8, 4)
            r("#ffd45c", 18, 11, 2)
            for k in range(3):
                if (n + k * 5) % 16 < 7: r("#d8ff8a", 8 + k * 3 + round(math.sin((n + k * 16) * vuelta)), 11 + k % 2)
        m = round(math.sin(n * 3 * vuelta))        # arbol: la copa se mece
        r("#4a3040" if momento != "dia" else "#7a5236", 4, 10, 1, 4)
        r(pasto, 2, 8, 5, 3); r(pasto, 3 + m, 6, 4, 2); r(pasto, 4 + m, 5, 2)
        for x in range(0, 24, 3):                  # el pasto se dobla en olas
            r(pasto, x + round(.8 * math.sin(n * 3 * vuelta - x / 4)), 13)
        r(pasto, 0, 14, 24)
        r({"dia": "#ffd45c", "tarde": "#ffdf9c", "noche": "#8fb6a0"}[momento], n * 32 // CUADROS - 3, 9 + round(1.5 * math.sin(n * 2 * vuelta)))      # una hojita
        salen.append(im.zoom(E, E))
    return salen

PLATOS = {"papa": PAPA, "sopa": SOPA, "arepa": AREPA, "mazorca": MAZORCA}
SUELO, HORNO, LECHO = 37, 28, 3   # donde pisa el cuy; donde empieza la estufa; donde se acuesta
CONFETI = ["#ffa552", "#ef5b5b", "#86d3a2", "#ffe08a", "#4f9fd0", "#f29c93"]

def mordidas(filas, plato):
    """Tres momentos del plato: entero, mordido y casi terminado."""
    if plato == "papa": return [imagen(f) for f in filas]
    if plato == "sopa": return [imagen(filas), imagen(filas), imagen([".......", "......."] + filas[2:])]
    return [imagen(["." * n + f[n:] for f in filas]) for n in (0, 2, 4)]

class Escena(tk.Canvas):
    def __init__(self, padre):
        super().__init__(padre, width=AN * E, height=AL * E, highlightthickness=0, bd=0, cursor="hand2")
        self.cor, self.zeta, self.pelota, self.olla, self.sarten = map(imagen, (CORAZON, ZETA, PELOTA, OLLA, SARTEN))
        self.puesto, self.pintado = None, None
        self.vestir({})
        self.platos = {n: mordidas(f, n) for n, f in PLATOS.items()}
        self.x, self.meta, self.izq, self.t, self.hora = 40, 40, False, 0, None
        self.que, self.queda, self.fiesta, self.baile, self.mimos = "comer", 90, 0, 0, 0
        self.plato, self.cocina, self.confeti = "papa", None, []
        self.dice, self.habla = "", 0
        self.bola = [60.0, 32.0, 0.0, 0.0]
        self.al_dormir = self.al_cocinar = lambda *a: None      # los pone la ventana
        self.dormido = self.siesta = self.lento = self.fuera = self.maleta = False
        self.equipaje, self.nota = imagen(contorno(MALETA)), imagen(contorno(NOTA))
        self.toque, self.pintado, self.momento, self.vista = time.monotonic(), None, None, []
        self.bind("<Button-1>", self.clic)
        self.paso()

    def vestir(self, puesto):
        """puesto: {tipo: clave de ropero.COSAS}. Solo rehace lo que cambio."""
        antes, self.puesto = self.puesto, dict(puesto)
        cambio = lambda *t: antes is None or any(antes.get(k) != puesto.get(k) for k in t)
        if cambio("cabeza", "cuerpo", "cara"):
            self.img = {(n, m): imagen(contorno(ropero.vestir(f, puesto, n != "dormir")), m) for n, f in POSES.items() for m in (False, True)}
            self.gorro = ropero.alto_gorro(puesto)
        if cambio("mesa"): self.mesa = imagen(contorno(ropero.mesa(MESA, puesto)))
        if cambio("cama"): self.cama, self.cobija, self.tabla = imagen(contorno(ropero.cama(CAMA, puesto))), imagen(contorno(ropero.cama(COBIJA, puesto))), imagen(ropero.cama(TABLA, puesto))
        if cambio("casa"): self.casa = imagen(contorno(ropero.casa(CASA, puesto))) if ropero.dibujo(puesto, "casa") else None
        if cambio("piso"): self.piso = imagen(ropero.alfombra(puesto)) if ropero.dibujo(puesto, "piso") else None
        if cambio("nevera"): self.adorno = imagen(contorno(ropero.dibujo(puesto, "nevera"))) if ropero.dibujo(puesto, "nevera") else None
        self.pintado = None

    # ----- lo que se le puede pedir -----
    def decir(self, texto, cuanto=16):
        self.dice, self.habla = texto, cuanto

    def hacer(self, que, x, queda, manda=False):
        if self.que == "irse" and not manda: return      # ya se va, o ya se fue
        self.que, self.meta, self.queda, self.mimos = que, x, queda, 0
        self.siesta = False

    def tocar(self, e=None):
        """La app se esta usando: si se habia dormido solo, se despierta."""
        self.toque = time.monotonic()
        if self.siesta: self.hacer("mirar", self.x, 22)

    def irse(self, ya=False):
        """Sale caminando con su maleta. Con ya, de una vez no esta."""
        self.fiesta = self.mimos = self.habla = 0
        self.cocina, self.confeti = None, []
        self.hacer("irse", AN + 2, 10 ** 9, True)
        self.maleta = True
        if ya: self.x, self.fuera = AN + 2, True
        else: self.decir("Me voy de paseo. ¡Chao!", 40)

    def volver(self):
        self.fuera = self.maleta = False
        self.x = AN
        self.hacer("mirar", 36, 40, True)
        self.decir("¡Volví! Te extrañé mucho", 60)
        self.confeti = [[random.randrange(AN), random.randrange(-60, 2), random.choice(CONFETI), random.choice((1, 1, 2))] for _ in range(140)]

    def clic(self, e):
        if self.que == "irse": return
        x, y = e.x // E, e.y // E
        if self.x <= x < self.x + 22 and y >= SUELO - 13: self.acariciar()
        elif HORNO <= x < HORNO + 15: self.al_cocinar()
        elif x >= 80 and y >= 21: self.hacer("trabajar", 59, 90)
        elif x < 29 and y >= 22: self.dormir()
        else: self.hacer("mirar", max(2, min(59, x - 11)), 14)

    def acariciar(self):
        if self.que == "irse": return
        if self.que == "dormir": self.hacer("mirar", self.x, 20)
        self.meta, self.mimos = self.x, 16
        self.decir(random.choice(("cui cui", "¡Más, más!", "Qué rico")))

    def cocinar(self, plato):
        if self.cocina:
            self.decir("¡Ya casi está!")
            return
        self.cocina = [plato, 52]
        self.hacer("esperar", 45, 999)
        self.decir({"papa": "¡Papa!", "sopa": "¡Sopita!", "arepa": "¡Arepa!", "mazorca": "¡Mazorca!"}[plato])

    def jugar(self):
        self.bola = [float(min(74, self.x + 26)), 12.0, 1.0, 0.0]
        self.hacer("jugar", self.x, 95)
        self.decir("¡Pelota!")

    def dormir(self):
        if self.que == "dormir":
            self.hacer("mirar", self.x, 22)
            self.decir("¡Ya desperté!")
        else:
            self.hacer("dormir", LECHO, 3500)     # unos 10 minutos, o hasta que lo despierten

    def celebrar(self, todo=False, premio=""):
        """Al completar una tarea: baila, da una vuelta corriendo o salta. Con todo listo, dura mas."""
        if self.que in ("dormir", "jugar"): self.hacer("mirar", self.x, 20)
        self.meta = self.x
        self.mimos, self.baile = 0, (self.baile + 1) % 3
        self.fiesta = 60 if todo else 34
        self.decir(premio if premio and (not todo or "días" in premio) else "¡Todo listo, a descansar!" if todo else random.choice(("¡Una menos!", "¡Esa es!", "¡Qué duro!", "¡Vamos, vamos!")), self.fiesta - 4)
        self.confeti = [[random.randrange(AN), random.randrange(-34 if todo else -14, 2), random.choice(CONFETI), random.choice((1, 1, 2))] for _ in range(110 if todo else 60)]

    # ----- lo que hace solo -----
    def elegir(self):
        if self.cocina:
            self.hacer("esperar", 45, 999)
            return
        if time.monotonic() - self.toque > 1200:       # 20 minutos sin usar la app: se acuesta hasta que vuelvan
            self.hacer("dormir", LECHO, 3500)
            self.siesta = True
            return
        q = random.choice([q for q in ("comer", "comer", "trabajar", "trabajar", "dormir", "pasear", "mirar") if q != self.que])
        if q == "comer": self.plato = "papa"
        self.hacer(q, dict(trabajar=59, comer=random.choice((31, 36, 48)), dormir=LECHO, mirar=self.x).get(q, random.randint(2, 56)),
                   dict(trabajar=90, comer=90, dormir=80, mirar=22).get(q, 6))

    def fondo(self, hora):
        """La cocina. Por la ventana se ve la hora que es."""
        self.hora = hora
        momento = cielo(hora)
        if momento != self.momento: self.momento, self.vista = momento, paisaje(momento)
        noche = momento == "noche"
        im = tk.PhotoImage(width=AN, height=AL)
        def r(c, x, y, w, h):
            im.put(c, to=(x, y, x + w, y + h))
        pared, linea = ("#3f5570", "#4a627f") if noche else ("#cf8d80", "#dda28f") if momento == "tarde" else ("#8fc9bf", "#a3d6cc")
        r(pared, 0, 0, AN, 31)
        for y in range(3, 31, 5): r(linea, 0, y, AN, 1)
        for y in range(0, 31, 5):
            for x in range(3 if y % 2 else 7, AN, 8): r(linea, x, max(0, y - 1), 1, 4)
        for y in range(31, AL, 3):
            for x in range(-3, AN, 6):
                r("#d9b98a", max(0, x), y, 6, min(3, AL - y))
                r("#b98f63", max(0, x + (y % 2) * 3), y, 3, min(3, AL - y))
        r("#2b3140", 0, 30, AN, 1)
        if momento == "tarde":                     # la luz dorada entra por la ventana y cae en el piso
            for y in range(21, 30):
                for x in range(58 - (y - 19), 82 - (y - 19)):
                    if (x + y) % 2: r("#eab48c", x, y, 1, 1)
            for y in range(31, 38):
                for x in range(47 - (y - 31), 67 - (y - 31)):
                    r("#ffdf9c" if (x // 3 + y // 3) % 2 else "#f3c27c", x, y, 1, 1)
        if noche:                                  # claro de luna
            for y in range(31, 38):
                for x in range(47 - (y - 31), 67 - (y - 31)):
                    r("#a3a6bd" if (x // 3 + y // 3) % 2 else "#8a8cab", x, y, 1, 1)
        # nevera
        r("#c9d6d8", 1, 8, 12, 23); r("#eaf2f0", 1, 8, 11, 22); r("#9fb1b8", 1, 15, 12, 1)
        r("#7d8f98", 10, 10, 1, 4); r("#7d8f98", 10, 18, 1, 6); r("#ef5b5b", 3, 10, 2, 2); r("#ffd45c", 5, 18, 3, 3)
        # repisa con frascos
        r("#7a5236", 15, 11, 12, 1); r("#573826", 15, 12, 12, 1)
        for x, c in ((16, "#ef5b5b"), (20, "#ffd45c"), (24, "#6fbf5b")):
            r(c, x, 8, 2, 3); r("#fff3df", x, 7, 2, 1)
        # muebles: puertas color crema y meson de madera
        for x, w in ((13, 15), (43, 11)):
            r("#e9dcc0", x, 20, w, 11); r("#a97b40", x, 18, w, 2); r("#c9b48c", x, 30, w, 1)
            for p in range(x + 1, x + w - 3, 6):
                r("#d3c19c", p, 22, 5, 7); r("#f6ecd6", p, 22, 4, 6); r("#a97b40", p + 3, 25, 1, 1)
        r("#9fb1b8", 16, 18, 8, 1); r("#c9d6d8", 19, 14, 1, 4); r("#c9d6d8", 19, 14, 3, 1)      # lavaplatos
        r("#b8653f", 47, 15, 4, 3); r("#6fbf5b", 46, 12, 2, 3); r("#3f8a4d", 48, 10, 2, 5); r("#6fbf5b", 50, 12, 2, 3)   # matica
        # estufa y campana
        r("#7d8f98", HORNO + 4, 0, 7, 3); r("#9fb1b8", HORNO + 2, 3, 11, 2); r("#c9d6d8", HORNO + 1, 5, 13, 2)
        r("#56617a", HORNO, 18, 15, 13); r("#2b3140", HORNO, 18, 15, 1); r("#2b3140", HORNO + 2, 23, 11, 6)
        for x in (2, 5, 9, 12): r("#ffa552", HORNO + x, 20, 1, 1)
        r("#c9d6d8", HORNO + 3, 22, 9, 1)
        # ventana
        r("#4a2817", 56, 1, 28, 19); r("#b57a45", 57, 2, 26, 17); r("#d9a066", 57, 2, 26, 1)      # marco de madera
        r("#4a2817", 53, 19, 34, 3); r("#d9a066", 54, 19, 32, 1); r("#b57a45", 54, 20, 32, 1)      # repisa
        r("#4a2817", 52, 0, 36, 1); r("#ffd45c", 52, 0, 1, 1); r("#ffd45c", 87, 0, 1, 1)           # barra de la cortina
        for x, d in ((53, 1), (83, -1)):           # cortinas recogidas a los lados
            r("#4a2817", x - (d < 0), 1, 5, 18)
            for y in range(1, 18):
                w = 4 if y < 9 or y > 13 else 3
                i = x if d > 0 else x + 4 - w
                r("#fff3df", i, y, w, 1); r("#dcc6a4", i + 1 if d > 0 else i + w - 2, y, 1, 1)
            r("#ef5b5b", x if d > 0 else x + 1, 11, 3, 1)
        # reloj
        r("#fff3df", 89, 5, 6, 6); r("#7a5236", 89, 4, 6, 1); r("#7a5236", 89, 11, 6, 1); r("#7a5236", 88, 5, 1, 6); r("#7a5236", 95, 5, 1, 6)
        r("#2b3140", 91, 6, 1, 3); r("#2b3140", 91, 8, 3, 1)
        self.f = im.zoom(E, E)

    def pix(self, c, x, y, w=1, h=1):
        self.create_rectangle(x * E, y * E, (x + w) * E, (y + h) * E, width=0, fill=c)

    def rodar(self):
        """La pelota rebota y el cuy la persigue. Devuelve la pose."""
        b = self.bola
        b[0] += b[2]; b[1] += b[3]; b[3] += .8
        if b[1] > SUELO - 5: b[1], b[3] = SUELO - 5, -b[3] * .6 if b[3] > 1.5 else 0
        if not 2 <= b[0] <= 78: b[0], b[2] = max(2, min(78, b[0])), -b[2]
        b[2] *= .97
        centro = self.x + 9
        falta = b[0] - centro
        self.izq = falta < 0
        if abs(falta) > 9:
            self.x = max(0, min(60, self.x + (-2 if self.izq else 2)))
        elif b[1] > SUELO - 9:
            lado = 1 if b[0] < 12 else -1 if b[0] > 68 else (-1 if self.izq else 1)
            b[2], b[3] = lado * random.uniform(2, 3.4), -random.uniform(2.4, 3.6)
        self.meta = self.x
        return ("paso1", "pie", "paso2", "pie")[self.t % 4]

    def paso(self):
        n = 3 if self.lento else 1                     # dormido se mueve despacio: casi no gasta
        self.after(170 * n, self.paso)
        if self.winfo_toplevel().state() == "iconic":
            return
        self.t += n
        self.queda -= n - 1
        hora = datetime.datetime.now().hour
        if hora != self.hora:
            self.fondo(hora)
        if self.cocina:
            self.cocina[1] -= 1
            if self.cocina[1] <= 0 and not self.fiesta and not self.mimos:
                self.plato, self.cocina = self.cocina[0], None
                self.hacer("comer", 36, 90)
                self.decir("¡A comer!")
        pose, sube, extra = "pie", 0, []
        if self.que == "irse" and self.x == self.meta: self.fuera = True
        if self.fuera:
            self.lento = True
            self.dibujar(pose, 0, [])
            return
        if self.fiesta:
            self.fiesta -= 1
            n = self.fiesta
            if self.baile == 0:                    # baila de lado a lado
                self.izq = n // 3 % 2 == 0
                sube, pose = (0, 2, 3)[n % 3], ("tecla1", "tecla2")[n % 2]
            elif self.baile == 1:                  # corre por toda la cocina
                if self.x >= 58: self.izq = True
                if self.x <= 2: self.izq = False
                self.x = max(0, min(60, self.x + (-4 if self.izq else 4)))
                sube, pose = n % 2, ("paso1", "paso2")[n % 2]
            else:                                  # salta con corazones
                sube, pose = (0, 3, 6, 7, 6, 3, 0)[n % 7], "parpadeo"
                extra = [(self.cor, self.x + 2 + 7 * i, 14 + (n + 3 * i) % 7) for i in range(3)]
            self.meta = self.x
        elif self.mimos:
            self.mimos -= 1
            pose, sube = "parpadeo", self.mimos // 2 % 2
            extra = [(self.cor, self.x + 2 + 8 * i, 13 + (self.mimos + 4 * i) % 9) for i in range(3)]
        elif self.x != self.meta:
            self.izq = self.meta < self.x
            self.x += -1 if self.izq else 1
            pose = ("paso1", "pie", "paso2", "pie")[self.t % 4]
        else:
            self.queda -= 1
            if self.queda <= 0:
                if self.que == "comer" and self.plato != "papa": self.decir("¡Qué rico!")
                self.elegir()
            elif self.que == "trabajar":
                self.izq = False
                pose = "tecla1" if self.t % 3 else "tecla2"
                if self.t % 26 > 23: pose = "parpadeo"
            elif self.que == "comer":
                self.izq = False
                pose = "traga" if self.t % 20 > 15 else "masca" if self.t % 4 < 2 else "tecla1"
                extra = [(self.platos[self.plato][min(2, (90 - self.queda) // 30)], self.x + 19, 30)]
            elif self.que == "esperar":            # mira la olla y da brinquitos
                self.izq = True
                sube = 1 if self.t % 6 < 2 else 0
            elif self.que == "jugar":
                pose = self.rodar()
                extra = [(self.pelota, self.bola[0], self.bola[1])]
            elif self.que == "dormir":
                pose, self.izq = "dormir", True
                k = self.t // 3
                extra = [(self.zeta, self.x + (2 if self.izq else 18) + i * 4, 20 - (k + i * 4) % 9) for i in range(2)]
            else:
                pose = "parpadeo" if self.t % 17 < 2 else "pie"
        self.lento = pose == "dormir" and not self.habla and not self.cocina
        self.dibujar(pose, sube, extra)
        d = self.que == "dormir"
        if d != self.dormido:
            self.dormido = d
            self.al_dormir(d)

    def dibujar(self, pose, sube, extra):
        # si el cuadro queda igual al anterior, no se vuelve a pintar
        activo = self.que == "trabajar" and self.x == self.meta and not self.fiesta and not self.mimos
        cuadro = (self.fuera, self.maleta, pose, sube, self.izq, self.x, self.hora, activo and self.t // 3 % 9, self.cocina and self.t, bool(self.habla) and self.dice,
                  pose == "dormir" and self.t // 7 % 2, [(str(im), round(x), round(y)) for im, x, y in extra])
        vista = self.vista[self.t // 2 % CUADROS]
        if cuadro == self.pintado and not self.confeti:
            self.itemconfig("vista", image=vista)      # solo se mueve el paisaje
            self.habla = max(0, self.habla - 1)
            return
        self.pintado = cuadro
        self.delete("all")
        self.create_image(0, 0, image=self.f, anchor="nw")
        self.create_image(58 * E, 3 * E, image=vista, anchor="nw", tags="vista")
        if self.piso: self.create_image(30 * E, 33 * E, image=self.piso, anchor="nw")
        if self.adorno: self.create_image(7 * E, 9 * E, image=self.adorno, anchor="s")
        if self.casa: self.create_image(-2 * E, 9 * E, image=self.casa, anchor="nw")
        if self.cocina:
            plato, t = self.cocina
            for i in range(4):                     # candela y vapor
                self.pix("#ffd45c" if (self.t + i) % 2 else "#ff7d3c", HORNO + 4 + i * 2, 17)
            for i in range(4):
                k = (self.t + i * 3) % 8
                self.pix("#fff3df", HORNO + 4 + i * 2 + (self.t // 2 + i) % 2, 10 - k)
            self.create_image((HORNO + 3) * E, (11 - (self.t % 4 == 0)) * E, image=self.sarten if plato == "arepa" else self.olla, anchor="nw")
        else:
            self.create_image((HORNO + 3) * E, 12 * E, image=self.olla, anchor="nw")
        self.create_image(79 * E, 22 * E, image=self.mesa, anchor="nw")
        # pantalla: linea de tiempo de edicion que avanza
        for i, (a, b, c) in enumerate([(0, 5, "#8fe0d0"), (2, 8, "#ff9d3c"), (1, 4, "#e58f7b"), (5, 9, "#ffe08a")]):
            self.pix(c if activo else "#7f93bd", 85 + a, 24 + i, b - a)
        if activo:
            px = 85 + (self.t // 3) % 9
            self.create_rectangle(px * E, 24 * E, px * E + 2, 29 * E, width=0, fill="#fff6e4")
        y = SUELO - len(POSES[pose]) - sube
        self.create_image(0, 22 * E, image=self.cama, anchor="nw")
        if self.maleta and not self.fuera:         # la lleva al lado; mientras espera, la deja lista en el piso
            self.create_image((self.x - 8 if self.que == "irse" else 31) * E, (SUELO - 7) * E, image=self.equipaje, anchor="nw")
        if self.fuera:                             # solo queda una notica
            self.create_image(45 * E, (SUELO - 5) * E, image=self.nota, anchor="nw")
        elif pose == "dormir":                       # acostado: la cobija respira con el
            y = 21
            self.create_image((self.x - 1) * E, (y - 1 - ropero.TECHO) * E, image=self.img[pose, True], anchor="nw")
            self.create_image(12 * E, (21 - self.t // 7 % 2) * E, image=self.cobija, anchor="nw")
            self.create_image(E, 34 * E, image=self.tabla, anchor="nw")
        else:
            self.pix("#8a6540", self.x + 2 + sube // 3, SUELO, 17 - sube // 3 * 2)      # sombra
            self.create_image((self.x - 1) * E, (y - 1 - ropero.TECHO) * E, image=self.img[pose, self.izq], anchor="nw")
        for im, x, yy in extra:
            self.create_image(round(x) * E, round(yy) * E, image=im, anchor="nw")
        for c in self.confeti:
            c[1] += c[3]
            if c[1] >= 0: self.pix(c[2], c[0] + (c[1] // 3) % 2, c[1])
        self.confeti = [c for c in self.confeti if c[1] < AL]
        if self.habla:
            self.habla -= 1
            cx = (self.x + 11) * E
            t = self.create_text(cx, max(3, y - 6 - (self.gorro if pose != "dormir" else 0)) * E, text=self.dice, font=("Segoe UI", 10, "bold"), fill="#241512")
            a, b, c, d = self.bbox(t)
            dx = max(0, 12 - a) - max(0, c + 12 - AN * E)
            self.move(t, dx, 0)
            a, c = a + dx - 7, c + dx + 7
            for q in ((a, b - 2, c, d + 2), (a + 4, b - 6, c - 4, d + 6), (cx - 4, d + 6, cx + 4, d + 10)):
                self.create_rectangle(*q, width=0, fill="#fff3df")
            self.tag_raise(t)

class CuyNota(tk.Canvas):
    """El cuy de la libretica: escribe en su cuaderno al ritmo de las teclas."""
    def __init__(self, padre, fondo, puesto):
        super().__init__(padre, width=33 * E, height=22 * E, highlightthickness=0, bd=0, bg=fondo)
        self.img = {n: imagen(contorno(ropero.vestir(POSES[n], puesto))) for n in ("tecla1", "tecla2", "parpadeo", "pie")}
        self.lapiz, self.cuaderno, self.cor = imagen(contorno(LAPIZ)), imagen(contorno(CUADERNO)), imagen(CORAZON)
        self.t, self.golpes, self.feliz, self.pintado = 0, 0, False, None
        self.paso()

    def teclear(self):
        self.golpes = min(6, self.golpes + 3)

    def paso(self):
        self.after(110, self.paso)
        self.t += 1
        sube, mano = 0, 0
        if self.feliz: pose, sube = "parpadeo", self.t % 4 // 2 * 2
        elif self.golpes:
            self.golpes -= 1
            mano = self.t % 3
            pose = ("tecla1", "tecla2")[self.t % 2]
        else: pose = "parpadeo" if self.t % 30 < 2 else "tecla1"
        cuadro = pose, sube, mano, self.feliz
        if cuadro == self.pintado: return
        self.pintado = cuadro
        self.delete("all")
        self.create_image(0, (7 - sube - ropero.TECHO) * E, image=self.img[pose], anchor="nw")
        self.create_image(20 * E, 17 * E, image=self.cuaderno, anchor="nw")
        if self.feliz: self.create_image(26 * E, (8 - sube) * E, image=self.cor, anchor="nw")
        else: self.create_image((21 + mano) * E, (13 - (mano == 1)) * E, image=self.lapiz, anchor="nw")
