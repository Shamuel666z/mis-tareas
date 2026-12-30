# Mis Tareas. Copyright (c) 2026 bod (Shamuel666z). Licencia MIT: conserva este aviso. https://github.com/Shamuel666z/mis-tareas
"""Prueba rapida, sin internet y con listas inventadas: frases, repeticion, copias, lista danada, atajo, libretica, premios y ropero.
Uso:  app\\python\\python.exe -B pruebas\\prueba_lista.py      Sale con 0 si todo va bien."""
import ctypes, datetime, json, os, sys, tempfile, time
D = datetime.date
APP = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "app")
sys.path.insert(0, APP)
import ayudas
from ayudas import interpretar, siguiente

martes = D(2026, 12, 29)
for frase, nombre, cuando, urgente, repite in (
        ("Editar reel de la finca viernes urgente", "Editar reel de la finca", D(2027, 1, 1), True, ""),
        ("Informe cada lunes", "Informe", D(2027, 1, 4), False, "semana:0"),
        ("Pagar arriendo cada mes el 5", "Pagar arriendo", D(2027, 1, 5), False, "mes:1:5"),
        ("Llamar mañana a las 8 de la mañana", "Llamar a las 8 de la mañana", D(2026, 12, 30), False, ""),
        ("Reunión del lunes", "Reunión del lunes", None, False, ""),
        ("Exportar 16/9", "Exportar 16/9", None, False, ""),
        ("Corte cada 5 segundos", "Corte cada 5 segundos", None, False, "")):
    r = interpretar(frase, martes)
    assert (r["nombre"], r["cuando"], r["urgente"], r["repite"]) == (nombre, cuando, urgente, repite), (frase, r)
assert siguiente("mes:1:31", D(2027, 1, 31), D(2027, 1, 31)) == D(2027, 2, 28)
assert siguiente("mes:1:31", D(2027, 2, 28), D(2027, 2, 28)) == D(2027, 3, 31)

T = tempfile.mkdtemp(prefix="mistareas-")
L = os.environ["TAREAS_PRUEBA"] = os.path.join(T, "tareas.json")
json.dump([{"id": "a", "cliente": "Una"}, {"id": "b", "cliente": "Otra", "dificil": True, "repite": "dias:1", "nota": None}], open(L, "w"))
for i in range(1, 11): ayudas.respaldar(L, D(2026, 11, i))
open(os.path.join(T, "respaldos", "tareas.2026-11-10.json"), "w").write("[{")      # la copia mas nueva tambien esta mala
open(L, "wb").write(b"\0" * 300)                                                  # y la lista, danada
F = os.path.join(APP, "recordatorio.pyw")
g = {"__name__": "prueba", "__file__": F}
exec(compile(open(F, encoding="utf-8").read(), F, "exec"), g)
v, fallos = g["v"], []
v.report_callback_exception = lambda *a: fallos.append(repr(a[1]))
assert [t["cliente"] for t in g["tareas"]] == ["Una", "Otra"] and "copia del 9 nov" in g["aviso"].cget("text"), g["aviso"].cget("text")
assert any("dañada" in n for n in os.listdir(T)) and len(ayudas.copias(L)) == 7
hoy = D.today()
g["marcar"]("b")
assert len(g["tareas"]) == 3 and g["tareas"][-1]["fecha"] == (hoy + datetime.timedelta(1)).isoformat()
g["marcar"]("b")
assert len(g["tareas"]) == 2
g["marcar"]("b")
assert g["despensa"]["mazorcas"] == 2, "marcar dos veces no regala comida"
g["despensa"].update(ultimo=(hoy - datetime.timedelta(1)).isoformat(), racha=6, mejor=6)
g["marcar"]("a")
assert g["despensa"]["puesto"] == {"cabeza": "vueltiao", "casa": "casita"} and g["escena"].casa and g["escena"].gorro

import muneco, ropero
tipos = dict(ropero.TIPOS)
for k, (tipo, nombre, precio, _) in ropero.COSAS.items():      # todo lo del ropero se puede dibujar y poner
    assert tipo in tipos and precio, k
    muneco.muestra(k)
    g["escena"].vestir({tipo: k})
    muneco.CuyNota(v, "#ffffff", {tipo: k}).destroy()
g["vestir"]()

def tocar(texto):
    """Toca en el ropero lo que diga ese texto."""
    def busca(w):
        for h in w.winfo_children():
            if h.winfo_class() == "Label" and str(h.cget("text")).startswith(texto): return h
            x = busca(h)
            if x: return x
    w = busca(v)
    assert w, texto
    w.event_generate("<Button-1>")
    v.update()
for lista in ([], g["tareas"]):                    # el saludo, sin nada y con pendientes
    todas, g["tareas"] = g["tareas"], lista
    g["saludar"]()
    v.update()
    g["tareas"] = todas
    assert g["saludo"].winfo_exists()
g["saludo"].destroy()
g["saludo"] = None
g["despensa"]["monedas"] = 20
g["panel_ropero"]()
v.update()
tocar("Chullo rojo")
assert "chullo" not in g["despensa"]["tengo"] and g["escena"].puesto["cabeza"] == "chullo", "probar no es comprar"
tocar("Comprar")
assert g["despensa"]["monedas"] == 5 and g["despensa"]["puesto"]["cabeza"] == "chullo"
tocar("Corona de jefe final")
tocar("Volver")
assert g["escena"].puesto["cabeza"] == "chullo" and not g["editando"], "al salir se quita lo que solo se probo"
# 3 dias sin cumplir: empaca, se va, manda postales y vuelve
d, e = g["despensa"], g["escena"]
g["tareas"].append(g["completar"]({"id": "z", "cliente": "Pendiente"}))
ya = time.time()
d["hecha"] = ya - 71 * 3600
assert not g["paseo"]() and not d["aviso"] and not e.maleta
d["hecha"] = ya - 73 * 3600
assert not g["paseo"]() and d["aviso"] and e.maleta and g["reloj"].winfo_manager() and g["reloj_v"].cget("text").startswith("23:59")
d["aviso"] = ya - 25 * 3600
assert g["paseo"]() and d["fuera"] and e.que == "irse" and len(d["postales"]) == 1
e.acariciar(); e.jugar(); e.dormir()
assert e.que == "irse"
e.irse(True)
d["postal"] = ya - 100 * 3600
assert g["paseo"]() and len(d["postales"]) == 4, "maximo 3 por vez"
for h, i in g["postales"].TODAS:
    assert len(g["postales"].dibujar(f"{h}:{i}", d["puesto"])) == g["postales"].AL
g["ver_postales"](); g["ver_postales"](n=0); v.update()
g["postal_abierta"].destroy(); g["postal_abierta"] = None
ropa = dict(d["puesto"])
g["marcar"]("z")
assert not d["fuera"] and not e.fuera and e.que == "mirar" and d["puesto"] == ropa and not g["reloj"].winfo_manager() and len(d["postales"]) == 4
g["formulario"](g["buscar"]("a"))                  # con un formulario abierto, la libretica no estorba
assert g["atajo"], "no quedo ningun atajo libre"
def anotar():
    w = g["libreta"]
    w.campo.insert("1.0", "Grabar mañana\ncon trípode")
    w.campo.focus_force()
    w.campo.event_generate("<Return>")
v.after(300, lambda: ctypes.windll.user32.PostThreadMessageW(g["hilo_atajo"], 0x312, 1, 0))
v.after(1200, anotar)
v.after(2600, v.quit)
v.mainloop()
u = json.load(open(L, encoding="utf-8"))[-1]
assert (u["cliente"], u["nota"], u["fecha"]) == ("Grabar", "con trípode", (hoy + datetime.timedelta(1)).isoformat()), u
assert g["libreta"] is None and g["editando"] and not fallos, fallos
v.destroy()
print("TODO BIEN")
