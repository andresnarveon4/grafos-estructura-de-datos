# Grafos en Python — Estructura de Datos

## Visualizador

```bash
/opt/homebrew/bin/python3 visualizador.py
```

Abre una ventana que **ejecuta el ejercicio que elijas línea por línea** y dibuja el grafo
mientras el código lo construye. No hay que modificar los ejercicios: la ventana lee
`self.vertices` y las variables del código (`visitados`, `cola`, `actual`, `distancia`,
`vengo_de`, `camino`) en cada línea.

- **Siguiente línea**: avanza una línea (la amarilla es la que se ejecuta al presionar).
- **Hasta el siguiente cambio**: corre hasta que el grafo cambie o el programa imprima algo.
- **Reproducir / Velocidad**: avanza solo.
- Paneles: código, lista de adyacencia, variables en ese momento, matriz y lo que imprime el programa.
- Si el código de un alumno tiene un error, la línea se marca en rojo.

Necesita un Python con tkinter que funcione (en esta Mac, el de Homebrew).

## Ejercicios

8 ejercicios, del más sencillo al menos sencillo. No hay que instalar nada:

```bash
python3 ejercicio1_vertices.py
```

Cada ejercicio **importa el anterior y solo agrega lo nuevo**, usando herencia:

```python
from ejercicio1_vertices import Grafo as GrafoEjercicio1

class Grafo(GrafoEjercicio1):      # trae todo lo del ejercicio 1...
    def agregar_arista(...):        # ...y le agrega esto
```

- La prueba de cada archivo está dentro de `if __name__ == "__main__":`, para que no se ejecute al importarlo.
- El grafo de ejemplo se arma con `construir_ejemplo(grafo)`, definida una sola vez en el ejercicio 2.
- Por eso los 8 archivos deben estar en la misma carpeta.
- Al final de cada archivo hay un **RETO** para el alumno.

| Archivo | Qué se aprende | Métodos nuevos | Reto |
|---|---|---|---|
| `ejercicio1_vertices.py` | Crear el grafo y agregar los puntos | `__init__`, `esta_vacio`, `agregar_vertice`, `mostrar` | Grafo con 4 ciudades |
| `ejercicio2_aristas.py` | Unir puntos con líneas y su peso | `agregar_arista` | Unir las ciudades con sus km |
| `ejercicio3_vecinos_y_grado.py` | Preguntarle cosas al grafo | `son_vecinos`, `vecinos`, `grado` | `vertice_con_mas_vecinos()` |
| `ejercicio4_contar.py` | Contar vértices y aristas | `contar_vertices`, `contar_aristas` | Comprobar: suma de grados = 2 × aristas |
| `ejercicio5_eliminar.py` | Borrar una línea | `eliminar_arista` | `eliminar_vertice(v)` |
| `ejercicio6_bfs.py` | Recorrido en anchura, con una cola | `bfs` | `es_conexo()` |
| `ejercicio7_dfs.py` | Recorrido en profundidad, con recursión | `dfs` | DFS sin recursión, con una pila |
| `ejercicio8_camino_mas_corto.py` | Camino más corto (Dijkstra) | `camino_mas_corto` | Cambiar un peso y recalcular |

Todos usan este grafo:

```
A ----4---- B
|         / |
2       1   5
|     /     |
C ----8---- D ----3---- E
```

Guardado como diccionario (lista de adyacencia):

```python
"A": {"B": 4, "C": 2}    # A está unido con B (peso 4) y con C (peso 2)
```

Resultados que deben salir:

```
BFS (anchura) desde A:     A B C D E
DFS (profundidad) desde A: A B D C E
Camino mas corto: A -> C -> B -> D -> E | Costo: 11
```
