# Mis Tareas

Una lista de tareas para Windows, siempre a la vista, con un cuy pixelado que vive de lo que trabajas. Gratis y de código abierto.

<p align="center">
  <a href="https://bodmotion.netlify.app/recursos.html#mis-tareas"><img src="imagenes/promo.gif" alt="Video de Mis Tareas" width="300"></a><br>
  <a href="https://bodmotion.netlify.app/recursos.html#mis-tareas">Ver el video con sonido</a>
</p>

## Descargar

**[Descargar el instalador](https://github.com/Shamuel666z/mis-tareas/releases/latest/download/Instalar-Mis-Tareas.exe)** (unos 845 MB, Windows de 64 bits)

Trae todo adentro: no hay que instalar nada más. No pide permisos de administrador. El instalador no está firmado, así que Windows puede mostrar un aviso azul: toca **Más información** y **Ejecutar de todas formas**.

## Qué hace

- **Entiende lo que escribes.** «Editar reel viernes urgente» saca sola la fecha y la urgencia. «Pagar arriendo cada mes el 5» se repite sola.
- **Anota desde cualquier programa.** `Win + Alt + A` abre una libretica.
- **El cuy come lo que trabajas.** Cada tarea da comida y monedas para el ropero: 141 cosas andinas y gamer.
- **Si no cumples, se va.** A los 3 días empaca la maleta. Si no reaccionas en 24 horas, se va y te manda postales de lo que le pasa. Vuelve cuando cumples una tarea.
- **Cuida tu lista.** Guarda una copia diaria, las últimas 7, y se recupera sola si el archivo se daña.
- **Baja videos** de YouTube, Instagram, TikTok y Facebook, y los transcribe en tu propio PC. Úsalo con videos tuyos o que tengas permiso de bajar.

Tus tareas se guardan en tu PC. No hay cuentas ni se envían a ningún lado.

| El reloj | Una postal | El ropero |
|---|---|---|
| ![](imagenes/reloj.png) | ![](imagenes/postal.png) | ![](imagenes/ropero.png) |

### El ropero

![El ropero del cuy](imagenes/ropero.gif)

## Para programar

Python 3.14 y tkinter, sin paquetes de pip. Todos los dibujos están hechos por código.

| Archivo | Qué es |
|---|---|
| `app/recordatorio.pyw` | Ventana, lista, formularios y paneles |
| `app/ayudas.py` | Copias, frases y tareas que se repiten |
| `app/muneco.py` | El cuy y la cocina |
| `app/ropero.py` | Ropa y muebles: una línea por cosa |
| `app/postales.py` | Historias y dibujos de las postales |
| `app/descargas.py` | Descargas y transcripción |

Para abrirla desde el código, con una lista de prueba:

```bat
set "TAREAS_PRUEBA=%cd%\pruebas\lista de prueba.json"
python app\recordatorio.pyw
```

Los programas pesados no están en el repositorio. Para bajar videos o crear el instalador, instala la app y copia sus carpetas `python` y `herramientas` dentro de `app`. Después:

```bat
app\python\python.exe -B pruebas\prueba_lista.py
instalador\compilar.cmd
```

El primero es la prueba rápida, sin internet. El segundo necesita [Inno Setup 6](https://jrsoftware.org/isdl.php).

## Licencia

Hecho por **bod** · [bodmotion.netlify.app](https://bodmotion.netlify.app). El código es [MIT](LICENSE): úsalo, cámbialo y compártelo, pero conserva el aviso de autor. El instalador incluye FFmpeg, yt-dlp, Node.js, Python y Whisper, cada uno con su licencia: están en [`app/TERCEROS.txt`](app/TERCEROS.txt).

Proyecto de fans, sin relación con las marcas o series a las que les hace guiños.
