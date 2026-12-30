# Mis Tareas. Copyright (c) 2026 bod (Shamuel666z). Licencia MIT: conserva este aviso. https://github.com/Shamuel666z/mis-tareas
"""El ropero del cuy: todo lo que se gana con monedas o con dias seguidos. Solo dibujos y precios, sin ventana.
Para agregar algo, basta una linea en COSAS. Cada letra es un color de COL (en muneco.py) o de COLORES."""
COLORES = dict(f="#ff5fa2", h="#2fd6c8", i="#ffffff", j="#20202b", q="#9b59d0", s="#ff8a3c", v="#4be36a", x="#8d94a1", z="#5a6170", B="#2f5fd0",
               D="#8ff0ff", H="#7b1f2b", F="#c2475f", I="#f7d774", S="#c9ced8", P="#46307e", V="#1f9d55")
TIPOS = (("cabeza", "Cabeza"), ("cuerpo", "Ropa"), ("cara", "Cara"), ("mesa", "Mesa"), ("cama", "Cama"), ("casa", "Casa"), ("piso", "Alfombra"), ("nevera", "Nevera"))
CAIDA = (8, 7, 6, 5, 4, 4, 3, 3, 2, 3)   # donde empieza la tela en cada fila: angosta en el cuello, ancha abajo
TECHO = 8                          # filas libres encima del cuy, para los sombreros

wiphala = ["".join("rsnigbq"[(x + y) % 7] for x in range(7)) for y in range(8)] + ["n."]

# clave: (tipo, nombre, precio, dibujo). Precio negativo: dias seguidos que lo regalan.
# cabeza y cara: (filas, columna, fila donde termina; 0 es la primera del cuy)
# cuerpo: 9 filas de tela que se repiten a lo ancho; el punto deja ver el pelo
COSAS = {
    # ---------- cabeza: andinas ----------
    "vueltiao": ("cabeza", "Vueltiao", -3, ([".XXXXX.", ".wwXww.", ".XwwwX.", "wXwXwXw"], 12, -1)),
    "chullo": ("cabeza", "Chullo rojo", 15, (["....n....", "...rrr...", "..rnrnr..", ".rrrrrrr.", ".hnhnhnh.", ".rr...rr."], 11, 1)),
    "chullo2": ("cabeza", "Chullo del nevado", 20, (["....i....", "...BBB...", "..BiBiB..", ".BBBBBBB.", ".iDiDiDi.", ".BB...BB."], 11, 1)),
    "aguadeno": ("cabeza", "Aguadeño", 15, (["..wwww...", ".wwwwww..", ".jjjjjj..", "wwwwwwwww"], 11, 0)),
    "bombin": ("cabeza", "Bombín de cholita", 20, (["..TTT..", ".TTTTT.", ".aaaaa.", "TTTTTTT"], 12, 0)),
    "flores": ("cabeza", "Corona de flores", 25, ([".f..n..f.", "fnfnfnfnf", "gfg.g.gfg"], 11, 1)),
    "plumas": ("cabeza", "Penacho del sol", 40, (["..r.n.h..", ".rr.n.hh.", ".rrnnnhh.", "..rnnnh..", ".nNnrnNn."], 11, 1)),
    "inca": ("cabeza", "Corona del Inca", 60, (["....n....", "...nIn...", ".n.nrn.n.", ".nnnrnnn.", ".NrNhNrN."], 11, 0)),
    # ---------- cabeza: gamers ----------
    "fontanero": ("cabeza", "Gorra de fontanero", 20, (["..rrrr...", ".rriirr..", ".rrrrrrr.", "...RRRRRR"], 11, 0)),
    "hermano": ("cabeza", "Gorra del hermano", 20, (["..gggg...", ".ggiigg..", ".ggggggg.", "...GGGGGG"], 11, 0)),
    "heroe": ("cabeza", "Gorro del héroe", 25, (["..gg......", ".ggggg....", "gg.gggggg.", "g.gggggggg", "...IIIIII."], 10, 0)),
    "audifonos": ("cabeza", "Audífonos gamer", 30, (["..jjjjj..", ".jj...jj.", ".j.....j.", "jvj....j.", "jvj......", "jvj......"], 11, 4)),
    "mago": ("cabeza", "Sombrero de mago", 30, (["......q..", ".....qq..", "....qqq..", "...qqnq..", "..qnqqqq.", ".PPPPPPP.", "qqqqqqqqq"], 11, 0)),
    "cubo": ("cabeza", "Cabeza de cubo", 35, (["vVvvVvvV", "vjjvvjjv", "vjjvvjjv", "VvvjjvvV", "vvjjjjvv"], 11, 0)),
    "minero": ("cabeza", "Casco de diamante", 45, (["..DDDDD..", ".DDiDDDD.", ".DDDDDDD.", ".hh...hh."], 11, 1)),
    "vikingo": ("cabeza", "Casco vikingo", 30, (["i.......i", "ii.SSS.ii", ".iSSSSSi.", "..SxSxS..", ".nnnnnnn."], 11, 0)),
    "astronauta": ("cabeza", "Antena espacial", 25, (["...r.....", "...x.....", "..xSSS...", ".SSSSSSS.", ".sSSSSSs."], 11, 0)),
    "erizo": ("cabeza", "Púas veloces", 30, (["..B...B...", ".BB..BB...", "BBB.BBBB..", ".BBBBBBBB.", "..BBBBBBB."], 9, 0)),
    "rey": ("cabeza", "Corona de jefe final", 70, ([".n..n..n.", ".nn.n.nn.", ".nnnnnnn.", ".nrnhnrn.", ".NNNNNNN."], 11, 0)),
    "chef": ("cabeza", "Gorro de chef", 15, ([".iiiiii..", "iiSiiSii.", ".iiiiii..", ".SiSiSi..", ".iiiiii.."], 11, 0)),
    "navidad": ("cabeza", "Gorro navideño", 15, (["...rrr...", "..rrrrr..", "ii.rrrrr.", "ii.rrrrr.", "..iiiiiii"], 11, 0)),
    "leyenda": ("cabeza", "Halo de leyenda", -30, ([".IIIIIII.", "Ii.....iI", ".nnnnnnn."], 11, -3)),
    # ---------- ropa: andina ----------
    "ponchorojo": ("cuerpo", "Poncho rojo", 15, ["r", "R", "nrr", "yn", "gy", "yn", "nrr", "r", "n."]),
    "wiphala": ("cuerpo", "Poncho arcoíris", 35, wiphala),
    "ruana": ("cuerpo", "Ruana boyacense", 20, ["x", "x", "z", "x", "S", "S", "x", "z", "x."]),
    "paisa": ("cuerpo", "Poncho paisa", 15, ["yyyk"] * 8 + ["y."]),
    "nocheandina": ("cuerpo", "Poncho noche andina", 25, ["P", "PPPn", "P", "qh", "hq", "P", "PnPP", "P", "h."]),
    "nevado": ("cuerpo", "Poncho del nevado", 25, ["B", "B", "iBBB", "iiBi", "D", "Bi", "B", "D", "i."]),
    "arhuaca": ("cuerpo", "Mochila arhuaca", 20, ["......HH.", ".....HH..", "XXXXHXX..", "XwwwwwX..", "XHwHwHX..", "XwHwHwX..", "XHwHwHX..", "XwwwwwX..", ".XXXXX..."]),
    "alpaca": ("cuerpo", "Saco de alpaca", 25, ["w", "w", "dw", "w", "wwdww", "wdddw", "w", "dw", "W"]),
    # ---------- ropa: gamer ----------
    "overol": ("cuerpo", "Overol de fontanero", 25, ["r", "r", "rrBrrrBrr", "rrBrrrBrr", "BBnBBBnBB", "B", "B", "B", "B"]),
    "caparazon": ("cuerpo", "Caparazón verde", 30, ["g", "gGg", "ggG", "GgG", "gGg", "ggG", "G", "i", "I"]),
    "armadura": ("cuerpo", "Armadura de caballero", 35, ["S", "iSS", "S", "x", "S", "iSS", "S", "x", "zS"]),
    "diamante": ("cuerpo", "Armadura de diamante", 60, ["D", "iDD", "D", "h", "D", "iDD", "D", "h", "Dh"]),
    "neon": ("cuerpo", "Buzo neón", 25, ["j", "j", "v", "j", "f", "j", "h", "j", "j"]),
    "capa": ("cuerpo", "Capa de héroe", 30, ["n", "r", "r", "rrR", "rrR", "rrR", "rrR", "rRR", "R"]),
    "huesos": ("cuerpo", "Pijama de huesos", 20, ["j", "i", "j", "jii", "j", "jii", "j", "jii", "j"]),
    "invasores": ("cuerpo", "Saco de marcianitos", 35, ["P", "PvPPPvPPP", "PPvvvPPPP", "PvjvjvPPP", "PvvvvvPPP", "PvPPPvPPP", "P", "vP", "P"]),
    "dorado": ("cuerpo", "Traje de leyenda", -14, ["n", "I", "nNn", "I", "nnN", "I", "nNn", "I", "N"]),
    # ---------- cara ----------
    "pixel": ("cara", "Gafas de ganador", 20, (["jjjjjjjj", ".jijjjij", "..jj..jj"], 13, 5)),
    "redondas": ("cara", "Gafas de mago", 15, ([".nnn.", "n.e.n", "n...n", ".nnn."], 13, 5)),
    "tresd": ("cara", "Gafas 3D", 20, (["iiiiiiii", "irriihhi", ".iii.iii"], 13, 5)),
    "antifaz": ("cara", "Antifaz ninja", 15, (["BBBBBBBBB", "BBBeiBBBB"], 12, 4)),
    "parche": ("cara", "Parche pirata", 15, (["j......", ".jjjjj.", "..jjj.."], 12, 5)),
    "bigote": ("cara", "Bigotón", 10, (["TT.TT", ".TTT."], 16, 7)),
    "bufanda": ("cara", "Bufanda tejida", 20, (["XrrrX", "XnnnX", "XrrrX", "XhhhX", "XrrrX", "XnnnX", "XrrrX", "XhhhrX", ".XrrrX", ".XnXnX"], 9, 9)),
    "visor": ("cara", "Visor futurista", 35, (["zzzzzzzzz", "zhhDhhhhz", ".zzzzzzz."], 12, 5)),
    # ---------- mesas: cambios de color y filas nuevas. La pantalla no se mueve ----------
    "mgamer": ("mesa", "Setup gamer RGB", 45, (dict(l="j", W="j", a="z", w="v", g="f"), {10: "fshvhBqfshvhBqf", 11: ".jj.........jj.", 12: ".jj...j.....jj.", 13: ".jj..jjj....jj."})),
    "minca": ("mesa", "Mesa de piedra inca", 30, (dict(l="S", W="x", a="S", g="n"), {10: "xxxzxxxzxxxzxxx", 11: ".SSzSSSzSSSzSS.", 12: ".zzzzzzzzzzzzz.", 13: ".SzSSSzSSSzSSS."})),
    "mtelar": ("mesa", "Mesa de telar", 30, (dict(g="n"), {9: "rnhrnhrnhrnhrnh", 10: "hrnhrnhrnhrnhrn", 11: ".tr.n.h.r.n.tt.", 12: ".tt.........tt."})),
    "marcade": ("mesa", "Maquinita arcade", 50, (dict(l="q", W="P", w="P", g="n"), {7: "....PPPPPPPPPPP", 8: "....PrPnPvPhPPP", 9: "qqqqqqqqqqqqqqq", 10: "PPPPPPPPPPPPPPP", 11: ".PPnPPPnPPPnPP.", 12: ".PPPPPPPPPPPPP.", 13: ".qqqqqqqqqqqqq."})),
    "mcubo": ("mesa", "Mesa de crafteo", 35, (dict(l="t", W="T", g="v"), {9: "aAtaAtaAtaAtaAt", 10: "ttttttttttttttt", 11: ".aStaaataaatna.", 12: ".atSaaataaatan.", 13: ".AAAAAAAAAAAAA."})),
    "mneon": ("mesa", "Mesa neón", 30, (dict(l="P", W="P", a="f", A="q", t="h", w="D", g="v"), {})),
    "moro": ("mesa", "Escritorio de El Dorado", 70, (dict(l="n", W="N", a="I", A="n", t="N", g="r"), {10: "nNnrnNnhnNnrnNn"})),
    "mhielo": ("mesa", "Mesa de hielo", 30, (dict(l="i", W="D", a="i", A="D", t="b", g="B"), {})),
    # ---------- camas: la cobija se teje con este dibujo; despues, cambios de color de la madera ----------
    "candina": ("cama", "Cobija andina", 25, (["rrrrrr", "nrnrnr", "hhhhhh", "ihihih", "ffffff"], {})),
    "cgalaxia": ("cama", "Cama galaxia", 30, (["PPPPiPP", "PqPPPPP", "PPPPPhP", "PPiPPPP"], dict(t="j", T="j", a="q"))),
    "ccubo": ("cama", "Cama de cubos", 25, (["rrrr", "rrRr", "rrrr", "Rrrr"], {})),
    "cneon": ("cama", "Cama gamer", 35, (["jjjjj", "jvjjj", "jjjfj", "jjjjj"], dict(t="z", T="v", a="v"))),
    "cnube": ("cama", "Cama nube", 30, (["iiii", "iDii", "iiii", "iiiD"], dict(t="S", T="D", a="i"))),
    "clava": ("cama", "Cama de lava", 40, (["srrs", "rsnr", "srrs", "nrsr"], dict(t="z", T="j", a="s"))),
    "cpasto": ("cama", "Cama bosque", 20, (["gggg", "gGgg", "ggfg", "gggG"], {})),
    "coro": ("cama", "Cama de El Dorado", 65, (["nnnn", "nInn", "nnnN", "nnIn"], dict(t="N", T="N", a="I"))),
    # ---------- casas: alrededor de la cama ----------
    "casita": ("casa", "Casita de madera", -7, ({}, None)),
    "hongo": ("casa", "Casa hongo", 40, (dict(a="w", A="W", t="W", n="i"), ["rrrrrr", "riirrr", "riirrr", "rrrrrr"])),
    "templo": ("casa", "Templo del sol", 50, (dict(a="S", A="x", t="z", n="n"), ["SSSx", "xxxx"])),
    "castillo": ("casa", "Castillo del jefe", 60, (dict(a="z", A="j", t="j", n="s"), ["HHHj", "jjjj"])),
    "arcade": ("casa", "Casa arcade", 50, (dict(a="P", A="q", t="f", n="v"), ["hhhh", "ffff"])),
    # ---------- alfombras: 5 filas que se repiten ----------
    "aandina": ("piso", "Alfombra andina", 20, ["rrrrrrrr", "nrrnnrrn", "hnnhhnnh", "nrrnnrrn", "rrrrrrrr"]),
    "aarcoiris": ("piso", "Alfombra arcoíris", 25, ["r", "s", "n", "g", "b"]),
    "aarcade": ("piso", "Alfombra come puntos", 30, ["BBBBBBBBBBBB", "jnnjjjjjjrrj", "jnjjijijirir", "jnnjjjjjjrrr", "BBBBBBBBBBBB"]),
    "aajedrez": ("piso", "Alfombra ajedrez", 15, ["jjii", "iijj", "jjii", "iijj", "jjii"]),
    "acorazon": ("piso", "Alfombra corazones", 20, ["ffffffff", "fifiifif", "fiiiiiif"[:8], "ffiiiiff", "fffiifff"]),
    "aoveja": ("piso", "Piel de oveja", 15, ["iiSi", "iiii", "Siii", "iiii", "iiSi"]),
    "alava": ("piso", "El piso es lava", 35, ["srrsnsrr", "rsnnsrrs", "snIInsrs", "rrsnsrrn", "srrsrrsn"]),
    "anazca": ("piso", "Líneas de Nazca", 30, ["kkkkkkkkkkkk", "kwkkkwwwwkkk", "kkwwwwkkwwwk", "kwkkkwwwwkkk", "kkkkkkkkkkkk"]),
    # ---------- encima de la nevera: hasta 12 x 7 ----------
    "llama": ("nevera", "Llamita", 25, ["w.w.......", "www.......", "wew......w", "www.rnhr.w", ".wwwrnhrw.", "..wwwwwww.", "..w.w..w.w"[:10]]),
    "cactus": ("nevera", "Cactus", 10, ["...f...", "g.ggg..", "g.gGg.g", "ggggGgg", "..gGg..", ".sssss.", "..sss.."]),
    "sorpresa": ("nevera", "Bloque sorpresa", 20, ["nnnnnnn", "nniiinn", "nnnninn", "nnniinn", "nnnnnnn", "nnninnn", "NNNNNNN"]),
    "hongorojo": ("nevera", "Hongo de vida", 20, ["..rrrr..", ".riirrr.", "rriirrir", "rrrrrrrr", ".wewwew.", ".wwwwww."]),
    "consola": ("nevera", "Consola retro", 30, ["SSSSSS", "SvvvvS", "SvVvvS", "SSSSSS", "SjSSrS", "jjjSSr", "SjSSSS"]),
    "control": ("nevera", "Control", 15, [".jjjjjjjj.", "jjzjjjjrjj", "jzzzjjbjnj", "jjzjjjjgjj", "jjj....jjj", "jj......jj"]),
    "trofeo": ("nevera", "Copa de campeón", 35, ["nnnnnnn", "n.nIn.n", "nnnInnn", "..nnn..", "...n...", "..NNN..", ".TTTTT."]),
    "colibri": ("nevera", "Colibrí", 25, ["....hh....", "...hhV....", "..vvVV....", "jjvevvv...", "..rrvvvV..", "....vv.VV."]),
    "slime": ("nevera", "Bichito gelatina", 15, ["...bb...", "..bbbb..", ".biibbb.", ".bebbeb.", "bbbbbbbb", "bbbrrbbb"]),
    "espada": ("nevera", "Espada en la piedra", 35, ["...n...", ".nnnnn.", "...D...", "...D...", "..xDx..", ".xSSSx.", "xxxxxxx"]),
    "tumi": ("nevera", "Tumi de oro", 45, [".n.n.n.", "nnhnhnn", ".nInIn.", "..nnn..", "...n...", ".nnnnn.", "nnnnnnn"]),
    "robot": ("nevera", "Robotcito", 25, ["...r...", ".SSSSS.", ".ShShS.", ".SSSSS.", "S.zzz.S", ".SSSSS.", ".j...j."]),
}
# ---------- mundo de cubos, monstruos de bolsillo y hechiceros: salen primero en el ropero ----------
NUEVAS = {
    # hechiceros
    "peloblanco": ("cabeza", "Pelo del más fuerte", 40, ([".i..i..i.", ".ii.ii.ii", "iiiiiiiii", ".iiiiiiii", ".iiSiiSi."], 11, 1)),
    "pelorosa": ("cabeza", "Pelo del recipiente", 30, (["..p..p...", ".pp.pp.p.", ".pppppppp", ".ppppppp.", ".TTpTTpT."], 11, 1)),
    "pelosombra": ("cabeza", "Pelo de las sombras", 30, (["j...j...j", "jj.jj.jj.", ".jjjjjjjj", "jjjjjjjj.", ".jjBjjBj."], 11, 1)),
    "rueda": ("cabeza", "Rueda que se adapta", 55, (["...nnn...", ".nn.n.nn.", ".n..n..n.", "nnnnNnnnn", ".n..n..n.", ".nn.n.nn.", "...nnn..."], 11, -2)),
    "volcan": ("cabeza", "Cabeza de volcán", 35, (["...s.n...", "..n.s....", "..rsnr...", "..zrrz...", ".zzrzzz..", ".zzzzzzz."], 11, 0)),
    "uniforme": ("cuerpo", "Uniforme de hechicero", 30, ["j", "j", "Bj", "jjjjjjjnj", "j", "jjjjjjjnj", "j", "jB", "B"]),
    "maldito": ("cuerpo", "Kimono del rey maldito", 45, ["i", "i", "iiiiijiii", "iiiijjjii", "iiiiijiii", "j", "i", "i", "S"]),
    "dominio": ("cuerpo", "Manto del vacío", 55, ["P", "PiP", "PPqPPDPPP", "qPPPiPPqP", "PDPqPPPPi", "PPPPPDqPP", "iPqPPPPPD", "PPPDPiPqP", "h"]),
    "venda": ("cara", "Venda del más fuerte", 30, (["jjjjjjjjj", "jjzjjjzjj", "jjjjjjjjj"], 12, 5)),
    "marcas": ("cara", "Marcas del rey maldito", 30, (["..j..j...", ".....rr..", ".j.......", ".jj..jj..", "...jj...."], 13, 6)),
    "negras": ("cara", "Lentes del maestro", 20, ([".jjj.jjj", "jjijjjij", ".jjj.jjj"], 13, 5)),
    "csantuario": ("casa", "Santuario maldito", 65, (dict(a="H", A="j", t="w", n="r"), ["jjjj", "HHHH"])),
    "avacio": ("piso", "Vacío infinito", 40, ["PPPPPPPPPPPP", "PiPPqPPDPPPq", "qPPDPPiPPqPP", "PPqPPiPPPDPi", "PPPPPPPPPPPP"]),
    "adominio": ("piso", "Dominio maldito", 40, ["HHHHHHHHHH", "HrHiiiHrHH", "rHHjijHHrH", "HrHiiiHrHH", "HHHiHiHHHH"]),
    "cmaldita": ("cama", "Cama maldita", 35, (["HHHH", "HjrH", "HrjH", "HHHH"], dict(t="j", T="H", a="r"))),
    "dedo": ("nevera", "Dedo maldito", 30, ["...jj...", "..Hjj...", "..HHH...", "..HrH...", "..HHH...", ".iHrHi..", ".iiiiii."]),
    "perro": ("nevera", "Perro de sombra", 35, [".......j.j", "j......jjj", "jj....jrjj", ".jjjjjjjjj", "..jjjjjj..", "..jj..jj..", "..j...j..."]),
    # monstruos de bolsillo
    "entrenador": ("cabeza", "Gorra de entrenador", 25, (["..rrii...", ".rriiii..", ".rriggir.", "...jrrrrr"], 11, 0)),
    "orejas": ("cabeza", "Orejas eléctricas", 30, (["jj.....jj", "nj.....jn", "nn....nn.", ".nn..nn..", ".nnnnnnn."], 11, 1)),
    "llamarada": ("cabeza", "Cuernos de dragón", 35, (["s......s.", "ss....ss.", ".ss..ss..", ".sssssss."], 11, 1)),
    "bulbo": ("cabeza", "Bulbo planta", 25, (["....g....", "...gVg...", "..gVgVg..", ".ggVgVgg.", "..hhhhh.."], 11, 0)),
    "pato": ("cabeza", "Pato confundido", 25, (["..j.j.j..", "...jjj...", "..nnnnn..", ".nnnnnnn."], 11, 0)),
    "fantasma": ("cabeza", "Púas de fantasma", 35, (["q...q...q", "qq.qqq.qq", ".qqqqqqq.", ".PqqPqqP."], 11, 1)),
    "chaqueta": ("cuerpo", "Chaqueta de entrenador", 30, ["i", "iB", "B", "B", "n", "B", "B", "BBi", "i"]),
    "electrico": ("cuerpo", "Pijama de ratón eléctrico", 35, ["n", "TTTn", "n", "n", "TTTTn", "n", "n", "nI", "N"]),
    "dragon": ("cuerpo", "Pijama de dragón", 35, ["s", "ssR", "s", "sRs", "s", "ssI", "sII", "sII", "I"]),
    "mejillas": ("cara", "Mejillas eléctricas", 15, (["rr...", "rr..."], 14, 6)),
    "mcentro": ("mesa", "Centro de curación", 40, (dict(l="r", W="i", a="i", A="r", g="n"), {10: "rrrrrriiirrrrrr", 11: ".iiiiiirriiiii.", 12: ".iiiiirrrriiii.", 13: ".SSSSSSrrSSSSS."})),
    "cbola": ("cama", "Cama de captura", 30, (["rrrrrr", "jjiijj", "iiiiii", "iiiiii"], dict(a="r"))),
    "centro": ("casa", "Centro de monstruos", 50, (dict(a="i", A="S", t="r", n="i"), ["rrrr", "rrrR"])),
    "abolas": ("piso", "Alfombra de captura", 30, ["BBrrrBBB", "BrrrrrBB", "BjjijjBB", "BiiiiiBB", "BBiiiBBB"]),
    "bola": ("nevera", "Bola de captura", 20, ["..rrr..", ".rirrr.", "rrrrrrr", "jjjijjj", "iiiiiii", ".iiiii.", "..iii.."]),
    "raton": ("nevera", "Ratón eléctrico", 40, ["j.....j..n", "n.....n.nn", "nnnnnnn.n.", "nennnen.nn", "rnnennr.n.", ".nnnnn.nn.", ".nnnnnnn.."]),
    "huevo": ("nevera", "Huevo misterioso", 25, ["..ww..", ".wwgw.", "wgwwww", "wwwwgw", "wwgwww", ".wwwg.", "..ww.."]),
    "gato": ("nevera", "Fantasma burlón", 30, ["q.q.q.q", ".qqqqq.", "qiqqqiq", "qriqirq", "qqqqqqq", "qjijijq", ".qqqqq."]),
    # mundo de cubos
    "calabaza": ("cabeza", "Calabaza tallada", 25, (["....V...", "ssRssRss", "sjjssjjs", "ssRssRss", "sjsjsjjs", "ssjjjjss"], 12, 1)),
    "tntcabeza": ("cabeza", "Bloque de TNT", 30, (["....i.n.", "...x....", "rRrrRrrR", "iiiiiiii", "ijiijiji", "rRrrRrrR"], 12, 0)),
    "ender": ("cabeza", "Cabeza del fin", 35, (["jjjjjjjj", "jjjjjjjj", "qfqjjqfq", "jjjjjjjj", "jjjjjjjj"], 12, 0)),
    "cerdito": ("cabeza", "Cabeza de cerdito", 20, (["pppppppp", "pppppppp", "ijppppji", "ppfFFfpp", "ppffffpp"], 12, 0)),
    "abeja": ("cabeza", "Abeja cuadrada", 25, (["..DD.DD..", "...DDD...", ".nnjnnjn.", ".jnjnnjn.", ".nnjnnjn."], 11, 0)),
    "verde": ("cuerpo", "Disfraz explosivo", 35, ["vVvvVv", "vvVvvV", "VvvVvv", "vVvvvV", "vvVvVv", "Vvvvvv", "vvVVvV", "vVvvvv", "Vv"]),
    "netherita": ("cuerpo", "Armadura oscura", 55, ["z", "jzz", "z", "j", "nzz", "zjz", "z", "j", "jz"]),
    "alas": ("cuerpo", "Alas del fin", 45, ["x", "xS", "xSxxq", "SxxqS", "xxSqx", "xSxqS", "SxxSq", "xqxSx", "q."]),
    "mhechizos": ("mesa", "Mesa de encantamientos", 45, (dict(l="j", W="w", w="i", g="q"), {9: "rrDrrrrrrrrrDrr", 10: "jrrrrrrrrrrrrrj", 11: ".jDjjqjjjjqjDj.", 12: ".jjqjjjjjjjjjj.", 13: ".jjjjjqjjqjjjj."})),
    "mhorno": ("mesa", "Mesa horno", 30, (dict(l="x", W="z", w="x", g="s"), {9: "SxSSxSSxSSxSSxS", 10: "xxxxxxxxxxxxxxx", 11: ".xjjjjjxjjjjjx.", 12: ".xjsnsjxjnsnjx.", 13: ".xxxxxxxxxxxxx."})),
    "tierra": ("casa", "Casa de la primera noche", 35, (dict(a="t", A="T", t="d", n="V"), ["gvgg", "gggv", "vggg"])),
    "portal": ("casa", "Portal oscuro", 60, (dict(a="q", A="P", t="j", n="f"), ["jjPj", "PjjP"])),
    "apasto": ("piso", "Bloques de pasto", 20, ["gvggVgvg", "gVgvggVg", "tgttgtgt", "tdttTttt", "ttTtttdt"]),
    "tnt": ("nevera", "TNT", 25, ["...x.n..", "...x....", "rRrrRrrR", "iiiiiiii", "ijijjiji", "iiiiiiii", "rRrrRrrR"]),
    "cubopasto": ("nevera", "Cubo de pasto", 15, ["gvggvgg", "vggvggv", "gtgtgtt", "ttdtttt", "tttttdt", "dtttTtt", "ttTtttt"]),
    "pico": ("nevera", "Pico de diamante", 40, ["..DDDD..", ".....hD.", "....ThDD", "...T..hD", "..T....D", ".T.....h", "T......."]),
    "cofre": ("nevera", "Cofre del tesoro", 30, ["aaaaaaaa", "aAAAAAAa", "TTTSSTTT", "aAASSAAa", "aAAAAAAa", "aAAAAAAa", "TTTTTTTT"]),
    "explosivo": ("nevera", "Verdecito explosivo", 25, ["vVvvVv", "vjvvjv", "vvjjvv", "vjjjjv", "vjvvjv", ".vVvv.", "vv..Vv"]),
}
for _k, _c in NUEVAS.items(): COSAS[_k] = _c
RACHAS = sorted((-p, k) for k, (_, _, p, _) in COSAS.items() if p < 0)      # (dias, clave)

def dibujo(puesto, tipo):
    """Los datos de lo que lleva puesto en ese lugar, o None."""
    c = COSAS.get(puesto.get(tipo))
    return c[3] if c and c[0] == tipo else None

def cambiar(filas, colores):
    return [f.translate(str.maketrans(colores)) for f in filas]

def tejer(filas, letras, tela):
    """Cambia esas letras por el dibujo de la tela, que se repite."""
    return ["".join(tela[y % len(tela)][x % len(tela[y % len(tela)])] if c in letras else c for x, c in enumerate(f)) for y, f in enumerate(filas)]

def encima(g, filas, x, y):
    for j, f in enumerate(filas):
        for i, c in enumerate(f):
            if c != "." and 0 <= y + j < len(g) and 0 <= x + i < len(g[0]): g[y + j][x + i] = c

def vestir(pose, puesto, gorro=True):
    """La pose con ropa, y TECHO filas mas arriba para el sombrero."""
    g = [["."] * len(pose[0]) for _ in range(TECHO)] + [list(f) for f in pose]
    tela = dibujo(puesto, "cuerpo")
    if tela:
        suelta = tela[0].count(".") == 0           # la mochila no cubre el cuerpo: va sin borde
        for y in range(10):
            f = tela[max(0, y - 1)]
            for x in range(CAIDA[y], 13) if suelta else range(3, 12):
                c = f[(x - 3) % len(f)]
                if c != "." and pose[y][x] != ".": g[TECHO + y][x] = c
            if suelta:
                for x in (CAIDA[y] - 1, 13 - (y in (0, 9))):
                    if pose[y][x] != ".": g[TECHO + y][x] = "X"
    for tipo in ("cara", "cabeza") if gorro else ():
        d = dibujo(puesto, tipo)
        if d: encima(g, d[0], d[1], TECHO + d[2] - len(d[0]) + 1)
    return ["".join(f) for f in g]

def alto_gorro(puesto):
    d = dibujo(puesto, "cabeza")
    return max(0, len(d[0]) - d[2] - 1) if d else 0

def mesa(base, puesto):
    d = dibujo(puesto, "mesa")
    if not d: return base
    filas = cambiar(base, d[0])
    for y, f in d[1].items(): filas[y] = f[:len(base[0])]
    return filas

def cama(filas, puesto):
    d = dibujo(puesto, "cama")
    if not d: return filas
    return tejer(cambiar(filas, d[1]), "uUn", d[0])

def casa(base, puesto):
    d = dibujo(puesto, "casa")
    if not d: return None
    colores, techo = d
    return cambiar(tejer(base, "rR", techo) if techo else base, colores) if techo is None else [
        "".join(t if c in "rR" else colores.get(c, c) for c, t in zip(f, g)) for f, g in zip(base, tejer(base, "rR", techo))]

def alfombra(puesto):
    d = dibujo(puesto, "piso")
    return ["w." [y % 2] + "".join(f[x % len(f)] for x in range(36)) + "w."[y % 2] for y, f in enumerate(d)] if d else None
