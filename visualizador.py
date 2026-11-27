"""
visualizador.py
===============
Ventana que EJECUTA uno de los ejercicios LINEA POR LINEA y dibuja el grafo
mientras el codigo lo va construyendo.

    python3 visualizador.py                      (eliges el ejercicio en la ventana)
    python3 visualizador.py ejercicio6_bfs.py    (abre directo ese ejercicio)

No hay que cambiar nada en los ejercicios: la ventana "espia" al programa
(con sys.settrace) y en cada linea lee el diccionario self.vertices y las
variables del codigo (visitados, cola, actual, distancia, vengo_de, camino...).

Este archivo NO es parte de los ejercicios: es la herramienta para verlos.
"""

import glob
import math
import os
import queue
import runpy
import sys
import threading
import tkinter as tk

CARPETA = os.path.dirname(os.path.abspath(__file__))
INFINITO = 999999   # el mismo "infinito" que usa el ejercicio 8

COLOR = {
    "fondo": "#fbfaf7", "panel": "#ffffff", "texto": "#2f3640", "suave": "#6b7280",
    "borde": "#2f3640", "arista": "#9aa0a6",
    "nuevo": "#d6e9fb", "nuevo_borde": "#4a90d9",
    "actual": "#f39c12", "espera": "#f7dc6f", "visitado": "#58d68d", "arbol": "#27ae60",
    "camino": "#f5b7b1", "camino_borde": "#e74c3c", "seleccion": "#1f5fa8",
    "distancia": "#c0392b", "linea_actual": "#f7d154", "linea_anterior": "#fdf3c8",
    "linea_error": "#f5b7b1", "error": "#c0392b", "fin": "#27ae60",
}
FUENTE = ("Helvetica", 13)
FUENTE_TITULO = ("Helvetica", 13, "bold")
MONO = ("Courier", 13)
MONO_NEGRITA = ("Courier", 13, "bold")
RADIO = 26

# Posiciones del grafo de ejemplo (igual que el dibujo de los ejercicios)
#        A ----4---- B
#        |         / |
#        C ----8---- D ----3---- E
POSICIONES_EJEMPLO = {"A": (0.18, 0.26), "B": (0.50, 0.26), "C": (0.18, 0.70),
                      "D": (0.50, 0.70), "E": (0.84, 0.70)}


def es_ejercicio(archivo):
    """True si el archivo es codigo de la carpeta (y no este visualizador)."""
    if not archivo.endswith(".py"):
        return False     # por ejemplo "<frozen runpy>", que es interno de Python
    ruta = os.path.abspath(archivo)
    return os.path.dirname(ruta) == CARPETA and os.path.basename(ruta) != "visualizador.py"


# ----------------------------------------------------------------------
# Lo que se "fotografia" del programa en cada linea
# ----------------------------------------------------------------------
def describir_valor(valor):
    if isinstance(getattr(valor, "vertices", None), dict):
        return "Grafo con {} vertices".format(len(valor.vertices))
    if valor == INFINITO and not isinstance(valor, bool):
        return "999999  (infinito)"
    texto = repr(valor).replace(str(INFINITO), "inf")
    return texto if len(texto) <= 90 else texto[:87] + "..."


def describir_llamada(frame):
    codigo = frame.f_code
    if codigo.co_name == "<module>":
        return os.path.basename(codigo.co_filename)
    partes = []
    for nombre in codigo.co_varnames[:codigo.co_argcount]:
        valor = frame.f_locals.get(nombre)
        if nombre == "self" or isinstance(valor, (list, dict, set)):
            continue
        partes.append("g" if isinstance(getattr(valor, "vertices", None), dict) else repr(valor))
    return "{}({})".format(codigo.co_name, ", ".join(partes))


def variables_visibles(variables):
    resultado = []
    for nombre, valor in variables.items():
        if nombre.startswith("_") or nombre == "self":
            continue
        if callable(valor) or isinstance(valor, type(sys)):
            continue   # funciones, clases y modulos no interesan aqui
        resultado.append((nombre, describir_valor(valor)))
    return resultado


def resaltar(pila, vertices):
    """Decide los colores a partir de las variables del codigo del alumno."""
    r = {"actual": None, "espera": [], "visitados": [], "camino": [], "arbol": [],
         "examinando": None, "seleccion": [], "distancias": {}}
    if not pila:
        return r
    loc = pila[-1].f_locals

    def es_v(x):
        try:
            return x in vertices
        except TypeError:
            return False

    if es_v(loc.get("actual")):
        r["actual"] = loc["actual"]
    if isinstance(loc.get("visitados"), list):
        r["visitados"] = [v for v in loc["visitados"] if es_v(v)]
    if isinstance(loc.get("cola"), list):
        r["espera"] = [v for v in loc["cola"] if es_v(v)]

    # DFS recursivo: cada llamada a dfs que sigue abierta esta "en la pila"
    if pila[-1].f_code.co_name == "dfs":
        cadena = [f.f_locals.get("actual") for f in pila
                  if f.f_code.co_name == "dfs" and es_v(f.f_locals.get("actual"))]
        r["espera"] = cadena[:-1]
        r["arbol"] = list(zip(cadena, cadena[1:]))

    # Dijkstra
    distancia = loc.get("distancia")
    if isinstance(distancia, dict):
        for v, d in distancia.items():
            if es_v(v) and isinstance(d, (int, float)):
                r["distancias"][v] = "inf" if d >= INFINITO else str(d)
        pendientes = loc.get("pendientes")
        if isinstance(pendientes, list):
            r["visitados"] = [v for v in vertices if v not in pendientes]
            r["espera"] = [v for v in pendientes if es_v(v) and distancia.get(v, INFINITO) < INFINITO]
        vengo_de = loc.get("vengo_de")
        if isinstance(vengo_de, dict):
            r["arbol"] = [(a, b) for b, a in vengo_de.items() if es_v(a) and es_v(b)]
    if isinstance(loc.get("camino"), list):
        r["camino"] = [v for v in loc["camino"] if es_v(v)]

    if r["actual"] is not None and es_v(loc.get("vecino")):
        r["examinando"] = (r["actual"], loc["vecino"])
    for nombre in ("vertice", "origen", "destino", "inicio"):
        if es_v(loc.get(nombre)):
            r["seleccion"].append(loc[nombre])
    return r


def tomar_foto(frame):
    pila = []
    f = frame
    while f is not None:
        if es_ejercicio(f.f_code.co_filename):
            pila.append(f)
        f = f.f_back
    pila.reverse()

    # El grafo que dibujamos: el "self" o "grafo" mas cercano
    grafo = None
    for f in reversed(pila):
        for nombre in ("self", "grafo"):
            objeto = f.f_locals.get(nombre)
            if isinstance(getattr(objeto, "vertices", None), dict):
                grafo = objeto
                break
        if grafo is not None:
            break
    vertices = None
    if grafo is not None:
        vertices = {v: (dict(vec) if isinstance(vec, dict) else {}) for v, vec in grafo.vertices.items()}

    return {"archivo": frame.f_code.co_filename, "linea": frame.f_lineno,
            "pila": [describir_llamada(f) for f in pila],
            "vertices": vertices,
            "variables": variables_visibles(frame.f_locals),
            "resaltado": resaltar(pila, vertices or {})}


# ----------------------------------------------------------------------
# Ejecuta el ejercicio en otro hilo, deteniendose en cada linea
# ----------------------------------------------------------------------
class _Detener(BaseException):
    """Se usa para cortar el programa al presionar Reiniciar."""


class SalidaEnCola:
    """Reemplaza a sys.stdout: lo que imprime el ejercicio va a la bitacora."""

    def __init__(self, cola, original):
        self.cola = cola
        self.original = original

    def write(self, texto):
        run_id = getattr(threading.current_thread(), "run_id", None)
        if run_id is None:
            self.original.write(texto)
        elif texto:
            self.cola.put(("salida", run_id, texto))

    def flush(self):
        pass


class Ejecutor:
    def __init__(self, archivo, cola, run_id):
        self.archivo = os.path.abspath(archivo)
        self.cola = cola
        self.run_id = run_id
        self.continuar = threading.Event()
        self.detener = False
        self.hilo = threading.Thread(target=self._correr, daemon=True)
        self.hilo.run_id = run_id

    def iniciar(self):
        self.hilo.start()

    def siguiente(self):
        self.continuar.set()

    def parar(self):
        self.detener = True
        self.continuar.set()

    def _es_importacion(self, frame):
        """True si la linea es parte de importar OTRO ejercicio (no la mostramos)."""
        f = frame
        while f is not None:
            archivo = os.path.abspath(f.f_code.co_filename)
            if f.f_code.co_name == "<module>" and es_ejercicio(archivo) and archivo != self.archivo:
                return True
            f = f.f_back
        return False

    def _traza_global(self, frame, evento, arg):
        if es_ejercicio(frame.f_code.co_filename) and not self._es_importacion(frame):
            return self._traza_local
        return None

    def _traza_local(self, frame, evento, arg):
        if evento == "line":
            if self.detener:
                raise _Detener()
            self.cola.put(("paso", self.run_id, tomar_foto(frame)))
            self.continuar.wait()
            self.continuar.clear()
            if self.detener:
                raise _Detener()
        return self._traza_local

    def _correr(self):
        if CARPETA not in sys.path:
            sys.path.insert(0, CARPETA)
        # Olvidamos los ejercicios ya importados, por si el alumno los cambio
        for nombre, modulo in list(sys.modules.items()):
            archivo = getattr(modulo, "__file__", None)
            if archivo and es_ejercicio(archivo):
                del sys.modules[nombre]
        sys.settrace(self._traza_global)
        try:
            runpy.run_path(self.archivo, run_name="__main__")
        except _Detener:
            return
        except BaseException as error:
            sys.settrace(None)
            lugar = None
            tb = error.__traceback__
            while tb is not None:
                if es_ejercicio(tb.tb_frame.f_code.co_filename):
                    lugar = (tb.tb_frame.f_code.co_filename, tb.tb_lineno)
                tb = tb.tb_next
            self.cola.put(("error", self.run_id, (lugar, "{}: {}".format(type(error).__name__, error))))
            return
        finally:
            sys.settrace(None)
        self.cola.put(("fin", self.run_id, None))


# ----------------------------------------------------------------------
# La ventana
# ----------------------------------------------------------------------
class Visualizador:

    def __init__(self, archivo_inicial):
        self.ejercicios = sorted(os.path.basename(p) for p in glob.glob(os.path.join(CARPETA, "ejercicio*.py")))
        self.cola = queue.Queue()
        self.run_id = 0
        self.ejecutor = None
        self.modo = "pausa"          # pausa | reproducir | cambio
        self.esperando = False       # ya pedimos la siguiente linea y no llega
        self.terminado = False
        self.foto = None
        self.vertices_previos = {}
        self.inicio_cambio = None
        self.salida_en_cambio = False
        self.archivo_mostrado = None
        self.linea_anterior = {}
        self.retardo_ms = 400
        self._tarea = None

        self.ventana = tk.Tk()
        self.ventana.title("Visualizador de grafos - Estructura de Datos")
        self.ventana.geometry("1440x880")
        self.ventana.minsize(1150, 720)
        self.ventana.configure(bg=COLOR["fondo"])
        self.ventana.option_add("*Foreground", COLOR["texto"])
        self.ventana.option_add("*Background", COLOR["fondo"])
        self.ventana.protocol("WM_DELETE_WINDOW", self._cerrar)

        sys.stdout = SalidaEnCola(self.cola, sys.stdout)
        self.eleccion = tk.StringVar(value=archivo_inicial)
        self._construir()
        self.reiniciar()
        self.ventana.after(30, self._sondear)

    # ---------------- construccion ----------------
    def _etiqueta(self, padre, texto="", **op):
        op.setdefault("font", FUENTE)
        op.setdefault("fg", COLOR["texto"])
        op.setdefault("bg", COLOR["fondo"])
        return tk.Label(padre, text=texto, **op)

    def _marco(self, padre, titulo):
        return tk.LabelFrame(padre, text=" " + titulo + " ", bg=COLOR["fondo"], fg=COLOR["texto"],
                             font=FUENTE_TITULO, padx=4, pady=4)

    def _texto(self, padre, alto, ajuste=tk.NONE):
        return tk.Text(padre, height=alto, font=MONO, bg=COLOR["panel"], fg=COLOR["texto"],
                       insertbackground=COLOR["texto"], selectbackground="#cfe3fa",
                       selectforeground=COLOR["texto"], relief=tk.FLAT, borderwidth=0,
                       highlightthickness=1, highlightbackground="#d0d0d0",
                       highlightcolor="#d0d0d0", wrap=ajuste)

    def _boton(self, padre, texto, comando, ancho):
        b = tk.Button(padre, text=texto, width=ancho, command=comando,
                      highlightbackground=COLOR["fondo"])
        b.pack(side=tk.LEFT, padx=3)
        return b

    def _construir(self):
        v = self.ventana
        barra = tk.Frame(v, bg=COLOR["fondo"], pady=6, padx=8)
        barra.pack(side=tk.TOP, fill=tk.X)
        self._etiqueta(barra, "Ejercicio:").pack(side=tk.LEFT)
        menu = tk.OptionMenu(barra, self.eleccion, *self.ejercicios, command=lambda _: self.reiniciar())
        menu.configure(bg=COLOR["fondo"], fg=COLOR["texto"], highlightthickness=0, width=26)
        menu["menu"].configure(bg=COLOR["panel"], fg=COLOR["texto"])
        menu.pack(side=tk.LEFT, padx=(4, 12))
        self._boton(barra, "Siguiente línea", self.un_paso, 13)
        self._boton(barra, "Hasta el siguiente cambio", self.hasta_cambio, 21)
        self.boton_play = self._boton(barra, "Reproducir", self.alternar, 10)
        self._boton(barra, "Reiniciar", self.reiniciar, 9)
        self._etiqueta(barra, "  Velocidad:").pack(side=tk.LEFT)
        escala = tk.Scale(barra, from_=1, to=10, orient=tk.HORIZONTAL, length=130, showvalue=False,
                          bg=COLOR["fondo"], fg=COLOR["texto"], troughcolor="#dcdcdc",
                          highlightthickness=0, command=self._velocidad)
        escala.set(6)
        escala.pack(side=tk.LEFT)
        self.etiqueta_info = self._etiqueta(barra)
        self.etiqueta_info.pack(side=tk.RIGHT, padx=8)

        # Abajo: lo que imprime el programa
        marco = self._marco(v, "Salida del programa (lo que imprime con print)")
        marco.pack(side=tk.BOTTOM, fill=tk.X, padx=8, pady=(0, 8))
        self.bitacora = self._texto(marco, 7, tk.WORD)
        desp = tk.Scrollbar(marco, command=self.bitacora.yview)
        self.bitacora.configure(yscrollcommand=desp.set)
        desp.pack(side=tk.RIGHT, fill=tk.Y)
        self.bitacora.pack(fill=tk.BOTH, expand=True)
        self.bitacora.tag_configure("error", foreground=COLOR["error"])
        self.bitacora.tag_configure("fin", foreground=COLOR["fin"])

        cuerpo = tk.Frame(v, bg=COLOR["fondo"])
        cuerpo.pack(side=tk.TOP, fill=tk.BOTH, expand=True)

        # Izquierda: el codigo
        izq = tk.Frame(cuerpo, bg=COLOR["fondo"], width=500)
        izq.pack(side=tk.LEFT, fill=tk.Y, padx=(8, 0))
        izq.pack_propagate(False)
        mc = self._marco(izq, "Código en ejecución")
        mc.pack(fill=tk.BOTH, expand=True)
        self.etiqueta_archivo = self._etiqueta(mc, anchor=tk.W, font=("Helvetica", 12, "bold"))
        self.etiqueta_archivo.pack(fill=tk.X)
        self.etiqueta_pila = self._etiqueta(mc, anchor=tk.W, justify=tk.LEFT, fg=COLOR["suave"],
                                            font=("Courier", 12), wraplength=470)
        self.etiqueta_pila.pack(fill=tk.X, pady=(0, 4))
        self.codigo = self._texto(mc, 10)
        dx = tk.Scrollbar(mc, orient=tk.HORIZONTAL, command=self.codigo.xview)
        self.codigo.configure(xscrollcommand=dx.set)
        dx.pack(side=tk.BOTTOM, fill=tk.X)
        self.codigo.pack(fill=tk.BOTH, expand=True)
        self.codigo.tag_configure("numero", foreground="#9aa0a6")
        self.codigo.tag_configure("anterior", background=COLOR["linea_anterior"])
        self.codigo.tag_configure("actual", background=COLOR["linea_actual"], font=MONO_NEGRITA)
        self.codigo.tag_configure("error", background=COLOR["linea_error"], font=MONO_NEGRITA)

        # Derecha: lista, variables y matriz
        der = tk.Frame(cuerpo, bg=COLOR["fondo"], width=360)
        der.pack(side=tk.RIGHT, fill=tk.Y, padx=(0, 8))
        der.pack_propagate(False)
        self.texto_lista = self._caja(der, "Lista de adyacencia (self.vertices)", 7)
        self.texto_variables = self._caja(der, "Variables en este momento", 9)
        self.texto_matriz = self._caja(der, "Matriz de adyacencia", 7)

        # Centro: el dibujo
        self.lienzo = tk.Canvas(cuerpo, bg="white", highlightthickness=1, highlightbackground="#d0d0d0")
        self.lienzo.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=8, pady=(8, 0))
        self.lienzo.bind("<Configure>", lambda e: self.dibujar())

    def _caja(self, padre, titulo, alto):
        m = self._marco(padre, titulo)
        m.pack(side=tk.TOP, fill=tk.BOTH, expand=True, pady=(0, 6))
        t = self._texto(m, alto)
        t.pack(fill=tk.BOTH, expand=True)
        return t

    # ---------------- control ----------------
    def _velocidad(self, valor):
        # 1 = lento (1.5 s por linea) ... 10 = rapido (0.03 s por linea)
        self.retardo_ms = int(1500 - (int(valor) - 1) * 163)

    def reiniciar(self):
        self._cancelar()
        self.modo = "pausa"
        self.boton_play.configure(text="Reproducir")
        if self.ejecutor is not None:
            self.ejecutor.parar()
            self.ejecutor.hilo.join(timeout=1)
        self.run_id += 1
        self.esperando = True     # esperamos la primera linea
        self.terminado = False
        self.foto = None
        self.vertices_previos = None
        self.archivo_mostrado = None
        self.linea_anterior = {}
        self.bitacora.delete("1.0", tk.END)
        ruta = os.path.join(CARPETA, self.eleccion.get())
        self.ejecutor = Ejecutor(ruta, self.cola, self.run_id)
        self.ejecutor.iniciar()

    def _avanzar(self):
        if self.terminado or self.esperando:
            return
        self.esperando = True
        self.ejecutor.siguiente()

    def un_paso(self):
        self._cancelar()
        self.modo = "pausa"
        self.boton_play.configure(text="Reproducir")
        self._avanzar()

    def hasta_cambio(self):
        self._cancelar()
        self.modo = "cambio"
        self.boton_play.configure(text="Reproducir")
        self.inicio_cambio = self.foto["vertices"] if self.foto else None
        self.salida_en_cambio = False
        self._avanzar()

    def alternar(self):
        if self.modo == "reproducir":
            self._cancelar()
            self.modo = "pausa"
            self.boton_play.configure(text="Reproducir")
        else:
            if self.terminado:
                self.reiniciar()
            self.modo = "reproducir"
            self.boton_play.configure(text="Pausa")
            self._avanzar()

    def _cancelar(self):
        if self._tarea is not None:
            self.ventana.after_cancel(self._tarea)
            self._tarea = None

    def _cerrar(self):
        if self.ejecutor is not None:
            self.ejecutor.parar()
        sys.stdout = sys.__stdout__
        self.ventana.destroy()

    # ---------------- mensajes del programa ----------------
    def _sondear(self):
        try:
            while True:
                tipo, run_id, dato = self.cola.get_nowait()
                if run_id != self.run_id:
                    continue
                if tipo == "salida":
                    self.bitacora.insert(tk.END, dato)
                    self.bitacora.see(tk.END)
                    self.salida_en_cambio = True
                elif tipo == "paso":
                    self._recibir_paso(dato)
                elif tipo == "fin":
                    self._terminar("\n--- Fin del programa ---\n", "fin")
                elif tipo == "error":
                    lugar, mensaje = dato
                    self._terminar("\nERROR: {}\n".format(mensaje), "error", lugar)
        except queue.Empty:
            pass
        self.ventana.after(30, self._sondear)

    def _recibir_paso(self, foto):
        self.esperando = False
        anterior = self.foto
        # El grafo como estaba en la linea anterior (None si todavia no habia grafo)
        self.vertices_previos = anterior["vertices"] if anterior else None
        if anterior is not None:
            self.linea_anterior[anterior["archivo"]] = anterior["linea"]
        self.foto = foto
        self.mostrar_codigo(foto["archivo"], foto["linea"])
        self.dibujar()
        if self.modo == "reproducir":
            self._tarea = self.ventana.after(self.retardo_ms, self._avanzar)
        elif self.modo == "cambio":
            if foto["vertices"] != self.inicio_cambio or self.salida_en_cambio:
                self.modo = "pausa"
            else:
                self._tarea = self.ventana.after(1, self._avanzar)

    def _terminar(self, texto, estilo, lugar=None):
        self.terminado = True
        self.esperando = False
        self._cancelar()
        self.modo = "pausa"
        self.boton_play.configure(text="Reproducir")
        self.bitacora.insert(tk.END, texto, estilo)
        self.bitacora.see(tk.END)
        if lugar is not None:
            self.mostrar_codigo(lugar[0], lugar[1], error=True)
            self.etiqueta_pila.configure(text="El error ocurrió en la línea marcada en rojo")
        else:
            self.codigo.tag_remove("actual", "1.0", tk.END)
            self.etiqueta_pila.configure(text="El programa terminó. Presiona Reiniciar para verlo otra vez.")

    # ---------------- panel de codigo ----------------
    def mostrar_codigo(self, archivo, linea, error=False):
        t = self.codigo
        if archivo != self.archivo_mostrado:
            self.archivo_mostrado = archivo
            t.delete("1.0", tk.END)
            with open(archivo, encoding="utf-8") as f:
                for numero, texto in enumerate(f.read().split("\n"), start=1):
                    t.insert(tk.END, "{:>3} ".format(numero), "numero")
                    t.insert(tk.END, texto + "\n")
        for etiqueta in ("actual", "anterior", "error"):
            t.tag_remove(etiqueta, "1.0", tk.END)
        previa = self.linea_anterior.get(archivo)
        if previa and previa != linea and not error:
            t.tag_add("anterior", "{}.0".format(previa), "{}.0".format(previa + 1))
        t.tag_add("error" if error else "actual", "{}.0".format(linea), "{}.0".format(linea + 1))
        t.see("{}.0".format(max(1, linea - 6)))
        t.see("{}.0".format(linea + 6))
        t.see("{}.0".format(linea))
        nombre = os.path.basename(archivo)
        if error:
            self.etiqueta_archivo.configure(text="{}  ·  línea {}".format(nombre, linea))
        else:
            self.etiqueta_archivo.configure(
                text="{}  ·  línea {} (la que se ejecuta al presionar Siguiente)".format(nombre, linea))
            self.etiqueta_pila.configure(text="Llamadas: " + " -> ".join(self.foto["pila"]))

    # ---------------- dibujo ----------------
    def _posiciones(self, nombres):
        ancho = max(self.lienzo.winfo_width(), 200)
        alto = max(self.lienzo.winfo_height() - 36, 200)
        if nombres and all(n in POSICIONES_EJEMPLO for n in nombres):
            return {n: (POSICIONES_EJEMPLO[n][0] * ancho, POSICIONES_EJEMPLO[n][1] * alto) for n in nombres}
        cx, cy, r = ancho / 2, alto / 2, min(ancho, alto) / 2 - 60
        pos = {}
        for i, n in enumerate(nombres):
            ang = -math.pi / 2 + 2 * math.pi * i / max(len(nombres), 1)
            pos[n] = (cx + r * math.cos(ang), cy + r * math.sin(ang))
        return pos

    def dibujar(self):
        c = self.lienzo
        c.delete("all")
        foto = self.foto
        vertices = foto["vertices"] if foto else None
        self._paneles(foto)
        if vertices is None:
            c.create_text(c.winfo_width() / 2, c.winfo_height() / 2, font=FUENTE, fill=COLOR["suave"],
                          text="Todavía no hay grafo.\nPresiona \"Siguiente línea\" o \"Hasta el siguiente cambio\".",
                          justify=tk.CENTER)
            self._leyenda()
            return
        r = foto["resaltado"]
        nombres = list(vertices)
        pos = self._posiciones(nombres)
        previos = self.vertices_previos

        def par(a, b):
            return frozenset((a, b))
        camino = {par(a, b) for a, b in zip(r["camino"], r["camino"][1:])}
        arbol = {par(a, b) for a, b in r["arbol"]}
        examinando = par(*r["examinando"]) if r["examinando"] else None

        dibujadas = set()
        for a in nombres:
            for b, peso in vertices[a].items():
                if b not in pos or par(a, b) in dibujadas:
                    continue
                dibujadas.add(par(a, b))
                nueva = previos is not None and not (a in previos and b in previos[a])
                clave = par(a, b)
                if clave in camino:
                    color, grosor, guion = COLOR["camino_borde"], 6, ()
                elif clave == examinando:
                    color, grosor, guion = COLOR["actual"], 6, (10, 6)
                elif clave in arbol:
                    color, grosor, guion = COLOR["arbol"], 5, ()
                elif nueva:
                    color, grosor, guion = COLOR["nuevo_borde"], 5, ()
                else:
                    color, grosor, guion = COLOR["arista"], 3, ()
                self._arista(pos[a], pos[b], peso, color, grosor, guion)

        for n in nombres:
            x, y = pos[n]
            relleno, borde, ancho = "#ffffff", COLOR["borde"], 2
            if n in r["camino"]:
                relleno, borde, ancho = COLOR["camino"], COLOR["camino_borde"], 4
            elif n == r["actual"]:
                relleno = COLOR["actual"]
            elif n in r["espera"]:
                relleno = COLOR["espera"]
            elif n in r["visitados"]:
                relleno = COLOR["visitado"]
            elif previos is not None and n not in previos:
                relleno, borde = COLOR["nuevo"], COLOR["nuevo_borde"]
            if n in r["seleccion"]:
                borde, ancho = COLOR["seleccion"], 5
            c.create_oval(x - RADIO, y - RADIO, x + RADIO, y + RADIO, fill=relleno, outline=borde, width=ancho)
            c.create_text(x, y, text=str(n), font=("Helvetica", 15, "bold"), fill=COLOR["texto"])
            if n in r["distancias"]:
                c.create_text(x, y - RADIO - 14, text="d=" + r["distancias"][n],
                              font=("Helvetica", 13, "bold"), fill=COLOR["distancia"])
        self._leyenda()

    def _arista(self, p1, p2, peso, color, grosor, guion):
        c = self.lienzo
        (x1, y1), (x2, y2) = p1, p2
        largo = math.hypot(x2 - x1, y2 - y1) or 1
        ux, uy = (x2 - x1) / largo, (y2 - y1) / largo
        c.create_line(x1 + ux * RADIO, y1 + uy * RADIO, x2 - ux * RADIO, y2 - uy * RADIO,
                      fill=color, width=grosor, dash=guion)
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2
        t = c.create_text(mx, my, text=str(peso), font=("Helvetica", 13, "bold"),
                          fill=COLOR["texto"] if color == COLOR["arista"] else color)
        x0, y0, x3, y3 = c.bbox(t)
        fondo = c.create_rectangle(x0 - 5, y0 - 2, x3 + 5, y3 + 2, fill="white", outline=color)
        c.tag_raise(t, fondo)

    def _leyenda(self):
        c = self.lienzo
        y = max(c.winfo_height(), 200) - 20
        x = 14
        for texto, relleno, borde in (("Nuevo", COLOR["nuevo"], COLOR["nuevo_borde"]),
                                      ("Actual", COLOR["actual"], COLOR["borde"]),
                                      ("En espera", COLOR["espera"], COLOR["borde"]),
                                      ("Visitado", COLOR["visitado"], COLOR["borde"]),
                                      ("Camino", COLOR["camino"], COLOR["camino_borde"]),
                                      ("Seleccionado", "#ffffff", COLOR["seleccion"])):
            c.create_oval(x, y - 8, x + 16, y + 8, fill=relleno, outline=borde, width=3 if texto == "Seleccionado" else 1)
            t = c.create_text(x + 22, y, text=texto, anchor=tk.W, font=("Helvetica", 12), fill=COLOR["texto"])
            x = c.bbox(t)[2] + 16

    def _paneles(self, foto):
        vertices = foto["vertices"] if foto else None
        if vertices is None:
            self.etiqueta_info.configure(text="Sin grafo todavía")
        else:
            aristas = sum(len(v) for v in vertices.values()) // 2
            self.etiqueta_info.configure(text="Vértices = {}    Aristas = {}".format(len(vertices), aristas))

        self.texto_lista.delete("1.0", tk.END)
        if vertices is not None:
            self.texto_lista.insert(tk.END, "\n".join("{} -> {}".format(v, vec) for v, vec in vertices.items())
                                    or "{}  (vacío)")

        self.texto_variables.delete("1.0", tk.END)
        if foto is not None:
            lineas = ["{} = {}".format(n, v) for n, v in foto["variables"]]
            self.texto_variables.insert(tk.END, "\n".join(lineas) or "(sin variables)")

        self.texto_matriz.delete("1.0", tk.END)
        if vertices:
            nombres = list(vertices)
            ancho = max(3, max(len(str(n)) for n in nombres) + 1,
                        max([len(str(p)) for vec in vertices.values() for p in vec.values()] or [1]) + 1)
            filas = [" " * ancho + "".join(str(n).rjust(ancho) for n in nombres)]
            for a in nombres:
                celdas = "".join(str(vertices[a].get(b, ".")).rjust(ancho) for b in nombres)
                filas.append(str(a).rjust(ancho) + celdas)
            self.texto_matriz.insert(tk.END, "\n".join(filas))

    def iniciar(self):
        self.ventana.mainloop()


if __name__ == "__main__":
    inicial = os.path.basename(sys.argv[1]) if len(sys.argv) > 1 else "ejercicio1_vertices.py"
    Visualizador(inicial).iniciar()
