# Mis Tareas. Copyright (c) 2026 bod (Shamuel666z). Licencia MIT: conserva este aviso. https://github.com/Shamuel666z/mis-tareas
"""Prueba automatica con una lista inventada: enlaces, tarjetas, panel, descargas reales, cancelar y cerrar.
Uso:  app\\python\\python.exe pruebas\\prueba.py [carpeta de la app]      Necesita internet. Sale con 0 si todo va bien."""
import json, os, subprocess, sys, tempfile, time
sys.dont_write_bytecode = True
APP = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "app"))
T = tempfile.mkdtemp(prefix="mistareas-")
sal, U = os.path.join(T, "bajadas"), "https://www.youtube.com/watch?v=jNQXAC9IVRw"
os.environ["TAREAS_PRUEBA"] = os.path.join(T, "tareas.json")
json.dump([{"cliente": "Tarea con video", "link": U}], open(os.environ["TAREAS_PRUEBA"], "w"))
json.dump({"carpeta": sal, "modo": "max"}, open(os.path.join(T, "tareas.descargas.json"), "w"))
F = os.path.join(APP, "recordatorio.pyw")
g = {"__name__": "prueba", "__file__": F}
exec(compile(open(F, encoding="utf-8").read(), F, "exec"), g)
v, ds, ok, fallos = g["v"], g["descargas"], g["valido"], []
v.report_callback_exception = lambda *a: fallos.append(repr(a[1]))

def corre(seg, hasta=lambda: False):
    f = time.time() + seg
    while time.time() < f and not hasta():
        v.update()
        time.sleep(.02)
fin = lambda: not ds.activas() and not ds.trabajando

assert all(ok(f"https://{d}/video") for d in "www.instagram.com www.facebook.com vm.tiktok.com youtu.be youtube.com".split())
assert not any(map(ok, ["https://youtube.com.example.org/x", "file:///x", 'https://youtube.com/x" --help', "https://a@youtube.com/x", ""]))
g["panel_videos"]()
g["ajustes"]["modo"] = "max,editar,audio,imagenes,texto"      # varias cosas de un solo enlace
g["bajar"](U)
corre(400, fin)
for d in ds.lista: print(d.modo, d.estado, d.detalle)
assert [d.estado for d in ds.lista] == ["lista"] * 5
t = ds.lista[-1].archivo
srt = open(t[:-4] + ".srt", encoding="utf-8-sig").read()
assert "elephant" in open(t, encoding="utf-8-sig").read() and srt.startswith("1\n00:00:") and " --> " in srt, srt
c = ds.lista[-2].archivo                      # video de 19 s, a cinco fotos por segundo
fotos, hojas = os.listdir(os.path.join(c, "fotos")), os.listdir(os.path.join(c, "hojas"))
guia = open(os.path.join(c, "LEER PRIMERO.md"), encoding="utf-8").read()
assert 90 <= len(fotos) <= 100 and len(hojas) == 5 and "00016 - 00m03.00s.jpg" in fotos, (fotos, hojas)
assert not [n for n in os.listdir(sal) if "a medias" in n or n.endswith("para Claude.mp4") or "transcripción" in n and not n.endswith((".txt", ".srt"))], os.listdir(sal)
assert "elephant" in guia and "(hoja 001" in guia, guia
g["ajustes"]["modo"] = "max"
g["bajar"]("https://www.youtube.com/watch?v=aqz-KE-bpKQ")
d = ds.lista[-1]
corre(60, lambda: d.pct > 0 or fin())
g["cerrar_app"]()
assert v.winfo_exists() and d.estado == "bajando", "el primer cierre debe avisar"
g["cerrar_app"]()
assert d.estado == "cancelada" and not fallos, fallos
print("TODO BIEN. Temporales en", T)
