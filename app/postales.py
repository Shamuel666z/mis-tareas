# Mis Tareas. Copyright (c) 2026 bod (Shamuel666z). Licencia MIT: conserva este aviso. https://github.com/Shamuel666z/mis-tareas
"""Las postales del cuy cuando se va de paseo: historias por capitulos, dibujadas por codigo. Sin ventana.
Golpes de caricatura: ojo morado, curitas y chichon."""
import math, random
import muneco, ropero
from muneco import COL, POSES, contorno

AN, AL = 90, 46

def persona(pelo, piel, ropa, pantalon, boca="d", ojos="e"):
    f = ["..11111..", ".1111111.", ".1222221.", ".2o222o2.", ".2222222.", "..22522..", ".3333333.", "333333333", "323333323", "323333323", "..33333..", "..44444..", "..44.44..", "..44.44..", "..jj.jj.."]
    return [x.translate(str.maketrans({"1": pelo, "2": piel, "3": ropa, "4": pantalon, "5": boca, "o": ojos})) for x in f]

COSITAS = dict(
    ladron=persona("j", "j", "j", "z", "j", "i"), policia=persona("B", "y", "B", "B"), marciano=persona("v", "v", "S", "S", "V", "j"), zombi=persona("V", "g", "b", "P", "j", "i"),
    maestro=persona("i", "y", "j", "j", "d", "j"), nino=persona("r", "y", "B", "z"), cocinero=persona("i", "y", "i", "z"), jefe=persona("T", "y", "x", "z", "r"), pirata=persona("r", "y", "H", "T", "j"),
    ovni=["......DDDDDD......", ".....DDiDDDDD.....", "..SSSSSSSSSSSSSS..", "SSnSSrSSnSSrSSnSSS", "..zzzzzzzzzzzzzz.."],
    palma=["..gg...gg..", ".gggg.gggg.", "gg.ggggg.gg", "g..gdgdg..g", "....tt.....", "....tt.....", ".....tt....", ".....tt....", ".....tt....", "....tt.....", "....tt.....", "...tttt...."],
    coco=["..r.", "..r.", "tttt", "twwt", "tttt", ".tt."],
    camioneta=[".iiiiiiiiiiiiiii....", "iiiiiiiiiiiiDDDii...", "iiiiiiiiiiiiDDDDii..", "iiiSSiiiiiiiDDDDiii.", "iiiiiiiiiiiiiiiiiiii", "iiiiiiiiiiiiiiiiiiin", "SSSSSSSSSSSSSSSSSSSS", "..jjj.........jjj...", ".jjxjj.......jjxjj..", "..jjj.........jjj..."],
    silla=["tt...........", "tt...........", "tt...........", "tt...........", "tttttttttttt.", "tttttttttttt.", "tt........tt.", "tt........tt."],
    olla=["S.SSSSSSSSSSSSSSSSSSSSSSSS.S", "SSbDbbbDbbbbDbbbbDbbbbDbbbSS", ".xxxxxxxxxxxxxxxxxxxxxxxxxx.", ".xzxxxxxxxxxxxxxxxxxxxxxxxx.", ".xzxxxxxxxxxxxxxxxxxxxxxxxx.", ".xzxxxxxxxxxxxxxxxxxxxxxxxx.", "..zzzzzzzzzzzzzzzzzzzzzzzz.."],
    fuego=["....s....s....s.....", "s..sns..sn...sns..s.", "sn.sIns.snns.sIns.sn", "nIsnIInsnIInsnIInsnI"],
    gallo=["....rr....", "...rrrr...", "...wwew...", "n..wwwnn..", "nn.wwrr...", "nnswwww...", ".sswwwww..", ".ssswwww..", "..sssww...", "...n.n....", "..nn.nn..."],
    verde=["vVvvVv", "vjjvjj", "vjjvjj", "vvjjvv", "vjjjjv", "vjvvjv", ".vVvv.", ".vvVv.", ".Vvvv.", ".vvvV.", "vVvvVv", "vv..vv"],
    boom=["...s....s...", ".s.ss..ss.s.", "..ssnssnss..", "ssnnInnInnss", ".snIIiiIIns.", "ssnIiiiiInss", ".snIIiiIIns.", "ssnnInnInnss", "..ssnssnss..", ".s.ss..ss.s.", "...s....s..."],
    bola=ropero.COSAS["bola"][3], llama=ropero.COSAS["llama"][3], dedo=ropero.COSAS["dedo"][3], raton=ropero.COSAS["raton"][3], perro=ropero.COSAS["perro"][3],
    tiburon=["......xx........", ".....xxx........", "....xxxx........", "..xxxxxxxxxx....", ".xexxxxxxxxxxx.x", "xxxxxxxxxxxxxxxx", "iriririixxxxxx.x", ".iiiiiiiiixx...."],
    dino=["......gggggg.", "......gegggg.", "......gggggg.", "......gggiri.", "g.....gggg...", "g....ggggg...", "gg..ggggggg..", "ggggggggg.g..", ".gggggggg....", "..ggggggg....", "...ggg.gg....", "...gg...g....", "...gg...gg..."],
    bandera=["tnnnnn", "tbbbbb", "trrrrr", "t.....", "t.....", "t.....", "t....."], roca=["..xxxx..", ".xxSxxx.", "xxxxxzxx", "xzxxxxzx"], cactus=["..gg...", "g.gg...", "g.gg.g.", "gggg.g.", "..gggg.", "..gg...", "..gg...", "..gg..."],
    yunque=["zzzzzzzzz.", ".zzzzzzzzz", "...zzzz...", "..zzzzzz.."], corona=["n.n.n", "nnnnn", "nrnhn"], computador=muneco.MESA, corazon=muneco.CORAZON, papa=muneco.PAPA[0], maleta=muneco.MALETA,
    celular=["jjjjj", "jvvvj", "jviij", "jvvvj", "jviij", "jvvvj", "jjjjj"], microfono=[".xxx.", "xzxzx", ".xxx.", "..j..", "..j..", "..j.."],
    tumba=["..xxxxx..", ".xxxxxxx.", ".xxzzzxx.", ".xxxxxxx.", ".xxzzzxx.", ".xxxxxxx.", ".xxxxxxx.", "gggggggggg"[:9]], velas=["n...n...n", "w...w...w", "w...w...w"],
    rayo=["...nn", "..nn.", ".nnnn", "..nn.", ".nn..", ".n..."], tabla=["tttttttttttttttttttttttttt", "TTTTTTTTTTTTTTTTTTTTTTTTTT"], luz=None)

# ---------- fondos ----------
def fondo(nombre):
    g = [["#000000"] * AN for _ in range(AL)]
    azar = random.Random(nombre)
    def r(c, x, y, w=1, h=1):
        for j in range(max(0, y), min(AL, y + h)):
            for i in range(max(0, x), min(AN, x + w)): g[j][i] = c
    def cielo(tonos, hasta=AL):
        for y in range(AL): r(tonos[min(len(tonos) - 1, y * len(tonos) // hasta)], 0, y, AN)
    def loma(c, base, alto, largo, fase=0):
        for x in range(AN):
            h = base + round(alto * math.sin(x / largo + fase))
            r(c, x, AL - h, 1, h)
    def estrellas(n, hasta):
        for _ in range(n): r(azar.choice(("#ffffff", "#c9d2ff", "#8f9be0")), azar.randrange(AN), azar.randrange(hasta))
    def ladrillo(c, l, hasta=36):
        r(c, 0, 0, AN, hasta)
        for y in range(0, hasta, 4):
            r(l, 0, y, AN)
            for x in range(0 if y % 8 else 5, AN, 10): r(l, x, y, 1, 4)
    def piso(a, b, y=36):
        for j in range(y, AL):
            for x in range(AN): g[j][x] = a if (x // 5 + j // 3) % 2 else b
    if nombre == "playa":
        cielo(muneco.DIA, 26); r("#ffd45c", 70, 5, 8, 8); r("#ffe9a0", 71, 4, 6, 10)
        r("#2b8fc4", 0, 24, AN, 10); [r("#8fdcf0", azar.randrange(AN), azar.randrange(25, 33), 5) for _ in range(12)]
        r("#ffffff", 0, 33, AN); r("#f0d79a", 0, 34, AN, 12); [r("#d9b975", azar.randrange(AN), azar.randrange(36, 46), 2) for _ in range(25)]
    elif nombre == "ruinas":
        cielo(muneco.DIA, 34)
        for x in range(AN):
            h = max(0, 34 - abs(x - 60) * 1.5); r("#4c8a57", x, AL - int(h) - 6, 1, 60)
            h = max(0, 22 - abs(x - 18)); r("#6aa56a", x, AL - h - 6, 1, 60)
        for i in range(5): r("#7a7f88" if i % 2 else "#a7acb5", 44 + i * 3, 34 - i * 4, 38 - i * 6, 4)
        for x in (50, 58, 66): r("#3b3f48", x, 28, 3, 5)
        r("#79b87a", 0, 37, AN, 9)
    elif nombre in ("espacio", "luna"):
        cielo(["#05060f", "#0a0d22", "#121636"]); estrellas(60, 40)
        if nombre == "luna":
            r("#3f86d6", 66, 5, 12, 10); r("#3f86d6", 68, 3, 8, 14); r("#5fc27a", 69, 6, 5, 4); r("#5fc27a", 73, 11, 3, 3)
            loma("#a7acb5", 11, 1.5, 9); [r("#7f858f", azar.randrange(AN), azar.randrange(38, 45), 5, 1) for _ in range(9)]
    elif nombre == "nave":
        r("#2a3350", 0, 0, AN, AL); [r("#37436a", x, 0, 1, 36) for x in range(0, AN, 9)]
        for x in (6, 32, 58): r("#0a0d22", x, 6, 16, 9); r("#8ff0ff", x, 15, 16)
        estrellas(0, 1); piso("#46527c", "#3b466c")
    elif nombre in ("calle", "calleron"):
        cielo(muneco.NOCHE, 36); estrellas(20, 14)
        for x in range(0, AN, 13):
            h = azar.randrange(14, 30); r("#262b44", x, 36 - h, 11, h)
            for j in range(38 - h, 34, 4):
                for i in (2, 5, 8): r(azar.choice(("#ffd45c", "#3b4166", "#3b4166")), x + i, j, 2, 2)
        r("#3a3d49", 0, 36, AN, 10); [r("#ffd45c", x, 41, 7) for x in range(2, AN, 14)]
    elif nombre in ("celda", "sotano"):
        ladrillo("#4a4d5a", "#3a3c47"); piso("#5a5d69", "#4f525e")
        if nombre == "celda":
            for x in range(3, AN, 8): r("#8d94a1", x, 0, 2, 36)
        else: r("#ffe9a0", 44, 0, 1, 7); r("#fff3b0", 42, 7, 5, 3); [r("#5e6170", 38 - i, 10 + i, 13 + i * 2) for i in range(0, 26, 2)]
    elif nombre == "ring":
        cielo(["#2b1030", "#3d1640"], 30); [r(azar.choice(("#6d4560", "#4b3a66", "#7a4a3e")), x, 14 + azar.randrange(5), 5, 16) for x in range(0, AN, 5)]
        for y, c in ((20, "#ef5b5b"), (25, "#fff3df"), (30, "#4f9fd0")): r(c, 0, y, AN)
        r("#d8dce6", 0, 34, AN, 12); r("#ef5b5b", 0, 34, AN); r("#c93a3f", 3, 16, 3, 20); r("#3a62c9", 84, 16, 3, 20)
    elif nombre == "cocina":
        ladrillo("#d9c9a4", "#c7b58c"); piso("#a7acb5", "#8d94a1"); [r("#8d94a1", x, 3, 1, 4) for x in (10, 18, 70, 78)]; [r("#c9ced8", x - 2, 7, 5, 3) for x in (10, 18, 70, 78)]
    elif nombre == "volcan":
        cielo(["#2b0f1c", "#5a1a24", "#a33a2a", "#e0702f"], 36)
        for x in range(AN): h = max(0, 32 - abs(x - 45)); h = min(h, 25); r("#3a2a30", x, 38 - h, 1, h)
        r("#ff8a3c", 39, 13, 13, 2); [r("#ffd45c", 44 + i % 3, 15 + i, 2) for i in range(20)]; r("#ff8a3c", 0, 37, AN, 9); [r("#ffd45c", azar.randrange(AN), azar.randrange(38, 45), 5) for _ in range(16)]
    elif nombre == "cubos":
        cielo(muneco.DIA, 34); r("#fff6c4", 72, 4, 7, 7)
        for x, y in ((10, 6), (45, 9)): r("#ffffff", x, y, 15, 3); r("#ffffff", x + 4, y - 3, 8, 3)
        for x in range(0, AN, 5):
            h = 10 + 5 * azar.choice((0, 0, 1, 2)) * (x > 55); r("#8a5a36", x, AL - h, 5, h); r("#5fb04a", x, AL - h, 5, 2); r("#6e4629", x + azar.randrange(4), AL - 5, 2, 2)
        r("#7a5236", 4, 18, 4, 18); r("#3f8a4d", -2, 8, 16, 11); [r("#57a85f", azar.randrange(13), azar.randrange(8, 18), 2, 2) for _ in range(9)]
    elif nombre == "pradera":
        cielo(muneco.DIA, 34); loma("#9ccfa0", 18, 3, 8); loma("#79b87a", 13, 1, 6); r("#5ea364", 0, 36, AN, 10); [r("#7cc97a", azar.randrange(AN), azar.randrange(37, 45), 1, 2) for _ in range(40)]
    elif nombre == "bola":
        cielo(["#ff8f8f", "#ef5b5b", "#c93a3f"], 22); r("#20202b", 0, 22, AN, 3); r("#e8ebf2", 0, 25, AN, 21); r("#20202b", 38, 17, 14, 13); r("#ffffff", 40, 19, 10, 9)
    elif nombre == "dominio":
        cielo(["#05060f", "#14123a", "#2a1c5c", "#46307e"]); estrellas(80, AL)
        for i in range(0, 360, 6):
            for k, c in ((15, "#8ff0ff"), (17, "#9b59d0"), (19, "#ffffff")): r(c, 45 + int(k * 1.7 * math.cos(i / 57.3)), 20 + int(k * .9 * math.sin(i / 57.3)))
    elif nombre == "maldito":
        cielo(["#1c0508", "#3d0c12", "#6b1620"], 38); r("#e8dcc4", 28, 14, 34, 3); r("#7b1f2b", 25, 11, 40, 3); r("#7b1f2b", 31, 17, 4, 20); r("#7b1f2b", 55, 17, 4, 20)
        r("#4a0a12", 0, 37, AN, 9); [r("#e8dcc4", azar.randrange(AN), azar.randrange(38, 45), 2) for _ in range(20)]
    elif nombre == "desierto":
        cielo(["#ffd98a", "#ffe3a8", "#fff0cc"], 32); r("#ff8a3c", 40, 4, 10, 10); r("#ffb566", 42, 2, 6, 14); loma("#e8b566", 17, 3, 11); loma("#d99e4c", 11, 1.5, 7, 2)
    elif nombre == "mar":
        cielo(muneco.TARDE, 30); r("#20587c", 0, 29, AN, 17); [r("#3f86a8", azar.randrange(AN), azar.randrange(30, 45), 6) for _ in range(20)]
    elif nombre == "cementerio":
        cielo(muneco.NOCHE, 38); estrellas(25, 15); r("#fff3c9", 70, 4, 7, 9); r("#fff3c9", 69, 5, 9, 7); loma("#1f3d38", 14, 2, 9); r("#2c5247", 0, 36, AN, 10)
    elif nombre == "oficina":
        r("#c9ced8", 0, 0, AN, AL); [r("#ffffff", x, 2, 14, 2) for x in (6, 38, 70)]; [r("#b4bac6", x, 12, 1, 24) for x in (22, 44, 66)]; piso("#8d94a1", "#7f8693")
    elif nombre == "capilla":
        r("#7a2a5a", 0, 0, AN, AL); [r(azar.choice(("#ff5fa2", "#ffd45c", "#2fd6c8")), x, y, 2, 2) for x in range(2, AN, 7) for y in (2, 7)]; r("#fff3df", 28, 12, 3, 24); r("#fff3df", 60, 12, 3, 24); r("#fff3df", 28, 10, 35, 3); piso("#c93a3f", "#b8383f")
    elif nombre == "nieve":
        cielo(["#8fb4d9", "#b3d0e8", "#d9e8f2"], 36)
        for x in range(AN): h = max(0, 32 - abs(x - 30)); r("#7f95ad", x, 38 - h, 1, h); r("#ffffff", x, 38 - h, 1, max(0, h - 20))
        r("#f4f8fc", 0, 36, AN, 10); [r("#ffffff", azar.randrange(AN), azar.randrange(AL)) for _ in range(70)]
    elif nombre == "selva":
        cielo(["#1f5c44", "#2c7a55", "#3f9a66"]); [r(azar.choice(("#174a37", "#256b4a", "#123b2c")), azar.randrange(AN), azar.randrange(24), 9, 5) for _ in range(40)]; [r("#4a3324", x, 0, 4, 38) for x in (6, 77)]; r("#2a5a34", 0, 36, AN, 10)
    elif nombre == "luzfinal":
        cielo(["#fffbe8", "#fff3c9", "#ffe9a0"]); [r("#ffffff", 45 - i, 0, i * 2, AL) for i in range(3, 20, 5)]; [r("#ffffff", azar.randrange(AN), azar.randrange(36, 46), 12, 2) for _ in range(20)]
    return g

# ---------- las historias ----------
# Cada una es una lista de capitulos: (lugar, texto, fondo, cosas detras, cuy, cosas delante)
# cuy: (x, y de los pies, marcas). Marcas: g golpeado, c amarrado, e mirando a la izquierda, n sin cuy, d dormido, m come
HISTORIAS = {
    "playa": [("Cartagena", "El coco costó 45 mil. Me sentí secuestrado antes de que me secuestraran. El mar muy lindo. Tú, más.", "playa", [("palma", 6, 24)], (34, 42, ""), [("coco", 60, 36), ("maleta", 22, 36)])],
    "ruinas": [("Machu Picchu", "Subí 1.600 escalones. Abajo hay un restaurante con mi foto. No era un homenaje: era el menú. Me voy corriendo.", "ruinas", [("llama", 66, 31)], (28, 42, ""), [])],
    "secuestro": [
        ("una camioneta blanca", "Me ofrecieron lechuga gratis. La camioneta no tenía placas. Sí, me subí. Era buena lechuga.", "calle", [("camioneta", 48, 31), ("ladron", 36, 26)], (8, 42, ""), []),
        ("un sótano (no sé cuál)", "Piden de rescate UNA tarea cumplida. Les dije que mejor pidieran plata, que era más fácil contigo. Se rieron. Después me pegaron.", "sotano", [("silla", 30, 30), ("ladron", 66, 25), ("ladron", 8, 25)], (31, 36, "gc"), []),
        ("el mismo sótano", "Hoy me torturaron con audios de WhatsApp de catorce minutos. A velocidad normal. Hablé. Les di tu clave del wifi.", "sotano", [("ladron", 66, 25), ("silla", 26, 30)], (27, 36, "gc"), [("celular", 53, 26)]),
        ("la libertad", "Me soltaron. Dicen que como mucho y que lloro dormido. Uno me abrazó. Creo que ahora tengo un tío.", "calleron", [("ladron", 62, 26)], (30, 42, "g"), [("corazon", 54, 22), ("maleta", 20, 36)])],
    "marcianos": [
        ("arriba, muy arriba", "Vi una luz y pensé: por fin cumplió la tarea. No. Eran extraterrestres.", "pradera", [("ovni", 35, 2), ("luz", 0, 0)], (33, 28, ""), []),
        ("la nave", "Me hicieron experimentos. Me pusieron una sonda. Era un termómetro. Igual lloré.", "nave", [("marciano", 12, 24), ("marciano", 68, 24)], (33, 38, "gc"), [("tabla", 31, 38)]),
        ("el planeta Cuyón 7", "Actualización: ahora soy su presidente. Prometí papa para todos. No hay papa. Se viene el golpe de Estado.", "luna", [("marciano", 8, 24), ("marciano", 20, 25), ("bandera", 74, 30)], (42, 41, "k"), [])],
    "robo": [("un callejón", "Me robaron la maleta, las papas y la dignidad. Corrí detrás del ladrón. Lo alcancé. Fue un error.", "calle", [("ladron", 68, 26)], (28, 42, "g"), [("maleta", 78, 35)])],
    "pelea": [
        ("un ring clandestino", "Me metí a pelear por plata contra un gallo. Se llama Don Ramiro. Tiene hijos. No parece tener miedo.", "ring", [("gallo", 62, 28)], (16, 41, ""), []),
        ("el piso del ring", "Duré cuatro segundos. Récord personal. Don Ramiro me firmó la curita.", "ring", [("gallo", 64, 28)], (24, 42, "gd"), [("corazon", 50, 22)])],
    "olla": [("un restaurante muy elegante", "Me invitaron a cenar. Qué agua tan calientica, qué zanahorias tan ricas. Un momento.", "cocina", [("cocinero", 74, 24)], (32, 31, ""), [("olla", 28, 31), ("fuego", 32, 39)])],
    "volcan": [("adentro de un volcán", "Me tiraron como sacrificio. El volcán me devolvió. Dijo que no aceptaba cosas sin terminar. Así como tus tareas.", "volcan", [("roca", 12, 38), ("roca", 70, 39)], (32, 38, "g"), [("fuego", 34, 38)])],
    "cubos": [
        ("un mundo de cubos", "Aquí todo es cuadrado. Le pegué a un árbol con la mano y funcionó. Hice una casa de tierra. Soy feliz.", "cubos", [], (26, 36, ""), [("maleta", 18, 30)]),
        ("donde quedaba mi casa", "Un señor verde vino callado, me hizo «sss» y me abrazó. Ya no hay casa. Me queda medio corazón.", "cubos", [("boom", 58, 24), ("verde", 50, 24)], (24, 36, "g"), [("corazon", 14, 20)])],
    "captura": [
        ("la hierba alta", "Un niño de gorra me tiró una bola en la frente. Dice que ahora somos amigos. Nadie me preguntó.", "pradera", [("nino", 70, 24), ("bola", 50, 20)], (18, 42, "g"), []),
        ("adentro de la bola", "No tiene wifi. Me saca solo para que un ratón amarillo me electrocute. Aprendí un ataque: llorar. Es muy efectivo.", "bola", [("raton", 72, 36), ("rayo", 62, 32)], (28, 44, "g"), [])],
    "hechizo": [
        ("un colegio muy raro", "Vi un chorizo en una caja y me lo comí. No era chorizo. Era el dedo de un rey maldito. Sabe a pie.", "maldito", [("maestro", 72, 24)], (22, 40, "m"), [("dedo", 46, 32), ("velas", 6, 36)]),
        ("el vacío infinito", "Un tipo vendado me dijo «expansión de dominio». Ahora sé todo sobre todo. Y tu lista sigue igual.", "dominio", [("maestro", 72, 20)], (30, 34, ""), []),
        ("mi propio cuerpo, creo", "El rey maldito quiso manejarme el cuerpo. Vio mis patas, suspiró y se fue. Ni para maldición sirvo.", "maldito", [("perro", 6, 32)], (32, 42, "g"), [("rayo", 60, 24)])],
    "carcel": [("la cárcel", "Me agarraron por viajar sin pasaporte. Les dije que soy un cuy. Me dieron cadena perpetua, o sea ocho años.", "celda", [("policia", 74, 24)], (28, 42, "g"), [])],
    "desierto": [("el desierto", "Llevo tres días caminando. Vi un oasis. Era un cactus. Lo abracé igual. Necesitaba un abrazo.", "desierto", [("cactus", 58, 30), ("roca", 8, 38)], (34, 42, "g"), [])],
    "luna": [("la Luna", "Primer cuy en la Luna. No hay papa. No hay aire. Hay silencio, y en el silencio pienso en ti y en tus pendientes.", "luna", [("bandera", 60, 29)], (30, 41, ""), [("maleta", 18, 34)])],
    "piratas": [("un barco pirata", "Me hacen caminar por la tabla. El tiburón parece buena gente. Se está riendo con todos los dientes.", "mar", [("pirata", 4, 11)], (22, 26, "c"), [("tabla", 0, 26), ("tiburon", 58, 34)])],
    "zombis": [("el apocalipsis", "Un zombi me mordió. Se enfermó él. Ahora los zombis me tienen miedo y yo tengo rabia, pero de la otra.", "cementerio", [("tumba", 6, 30), ("zombi", 72, 25), ("tumba", 58, 30)], (26, 42, "g"), [])],
    "boda": [("Las Vegas", "Me casé con una llama. Duró dos horas. Se quedó con la mitad de mi ropero. Mentira, es tuyo: está completo.", "capilla", [("llama", 60, 30)], (30, 42, ""), [("corazon", 52, 18)])],
    "oficina": [("una oficina", "Conseguí trabajo. Me gritan, no me dan almuerzo y me piden todo para ayer. Me acordé de tus clientes. Ánimo, de verdad.", "oficina", [("jefe", 6, 24), ("computador", 58, 25)], (32, 39, "g"), [])],
    "dino": [("hace 65 millones de años", "Entré a un baño y resultó ser una máquina del tiempo. El dinosaurio es vegetariano. El meteorito, no sé.", "selva", [("dino", 60, 24), ("boom", 4, 0)], (24, 42, ""), [])],
    "yunque": [("la mitad de la calle", "Iba tranquilo pensando en ti y me cayó un yunque. ¿Quién tiene un yunque en un apartamento?", "calleron", [], (32, 42, "g"), [("yunque", 44, 23)])],
    "muerte": [("el más allá", "Me morí un ratico. Vi una luz al final del túnel. Era la nevera abierta. Me devolvieron por falta de cupo.", "luzfinal", [], (32, 40, "k"), [("papa", 62, 30)])],
    "nieve": [("el nevado", "Hace menos ocho grados. Se me congeló una lágrima y la usé de hielo para el jugo. Te extraño, y también la cobija.", "nieve", [("roca", 70, 34)], (32, 42, ""), [("maleta", 20, 35)])],
    "cantante": [("mi gira mundial", "Me volví cantante. Fueron tres personas. Dos se equivocaron de puerta. La tercera me tiró un zapato. Bis.", "capilla", [], (30, 42, "g"), [("microfono", 56, 34)])],
}
TODAS = [(h, i) for h, cs in HISTORIAS.items() for i in range(len(cs))]

def siguiente(vistas, azar=random):
    """La postal que sigue: termina la historia empezada; si no, una nueva. vistas: lista de "historia:capitulo"."""
    if vistas:
        h, _, i = vistas[-1].partition(":")
        if h in HISTORIAS and int(i) + 1 < len(HISTORIAS[h]): return f"{h}:{int(i) + 1}"
    veces = {h: sum(v == f"{h}:0" for v in vistas) for h in HISTORIAS}
    ultima = vistas[-1].split(":")[0] if vistas else ""
    menos = min(n for h, n in veces.items() if h != ultima)
    return azar.choice([h for h, n in veces.items() if n == menos and h != ultima]) + ":0"

def leer(clave):
    h, _, i = clave.partition(":")
    return HISTORIAS[h][int(i)]

def cuy(puesto, marcas):
    """El cuy de la postal, con su ropa y lo que le haya pasado."""
    pose = "dormir" if "d" in marcas else "masca" if "m" in marcas else "tecla1" if "k" in marcas else "pie"
    g = [list(f) for f in ropero.vestir(POSES[pose], puesto)]
    T = ropero.TECHO
    def pon(filas, x, y): ropero.encima(g, filas, x, T + y)
    if "c" in marcas:
        for y in (4, 7):
            for x in range(1, 13):
                if g[T + y][x] != ".": g[T + y][x] = "k" if x % 2 else "a"
    if "g" in marcas:
        pon(["P..P", "qPPq", ".qq."], 14, 3)                              # ojo morado
        pon(["y.y", ".y.", "y.y"], 9, 2); pon(["yky"], 5, 5)               # curitas
        pon(["r", "r"], 19, 7); pon(["b", "b"], 17, 6)                      # nariz y lagrima
        if not puesto.get("cabeza"): pon([".p.", "ppr"], 16, -1)            # chichon
    f = contorno(["".join(x) for x in g])
    return [x[::-1] for x in f] if "e" in marcas else f

def dibujar(clave, puesto):
    """Filas de colores, AN x AL."""
    _, _, nombre, detras, (x, y, marcas), delante = leer(clave)
    g = fondo(nombre)
    def pega(filas, x, y):
        for j, f in enumerate(filas):
            for i, c in enumerate(f):
                if c != "." and 0 <= y + j < AL and 0 <= x + i < AN: g[y + j][x + i] = COL[c]
    def cosa(n, x, y):
        if n == "luz":                                   # rayo que sube al cuy
            for j in range(8, 40):
                for i in range(44 - j // 2, 45 + j // 2 + 1):
                    if (i + j) % 2: g[j][i] = "#d8ff8a"
        else: pega(contorno(COSITAS[n]), x - 1, y - 1)
    for c in detras: cosa(*c)
    if "n" not in marcas:
        f = cuy(puesto, marcas)
        pega(f, x - 1, y - len(f) + 1)
    for c in delante: cosa(*c)
    return g
