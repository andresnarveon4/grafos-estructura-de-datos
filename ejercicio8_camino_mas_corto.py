#EJERCICIO 8 de 8: CAMINO MAS CORTO con Dijkstra (como un GPS)

from ejercicio7_dfs import Grafo as GrafoEjercicio7
from ejercicio2_aristas import construir_ejemplo


class Grafo(GrafoEjercicio7):

    #Algoritmo de DIJKSTRA
    def camino_mas_corto(self, inicio, destino):
        #Paso 1: al principio todas las distancias son "infinitas" (no sabemos llegar)
        #         excepto el inicio, que esta a distancia 0
        distancia = {}
        for vertice in self.vertices:
            distancia[vertice] = 999999
        distancia[inicio] = 0
        #Aqui anotamos desde que vertice llegamos a cada uno
        vengo_de = {}

        pendientes = list(self.vertices)
        while len(pendientes) > 0:
            #Paso 2: escogemos el pendiente que este MAS CERCA
            actual = pendientes[0]
            for vertice in pendientes:
                if distancia[vertice] < distancia[actual]:
                    actual = vertice
            pendientes.remove(actual)

            #Paso 3: para cada vecino nos preguntamos:
            #        "llegar pasando por aqui es mas barato que lo que tenia?"
            for vecino in self.vecinos(actual):
                nueva = distancia[actual] + self.vertices[actual][vecino]
                if nueva < distancia[vecino]:
                    distancia[vecino] = nueva
                    vengo_de[vecino] = actual

        if distancia[destino] == 999999:
            print("No hay camino de", inicio, "a", destino)
            return

        #Paso 4: armamos el camino de atras hacia adelante
        camino = [destino]
        while camino[0] != inicio:
            camino.insert(0, vengo_de[camino[0]])
        print("Camino mas corto:", " -> ".join(camino), "| Costo:", distancia[destino])


if __name__ == "__main__":
    grafo = Grafo()
    construir_ejemplo(grafo)

    print("\n--- CAMINO MAS CORTO ---")
    #Ir directo de A a B cuesta 4, pero A -> C -> B cuesta 2 + 1 = 3
    grafo.camino_mas_corto("A", "B")
    grafo.camino_mas_corto("A", "E")

    #Si quitamos la unica linea que llega a E, ya no hay camino
    grafo.eliminar_arista("D", "E")
    grafo.camino_mas_corto("A", "E")


#RETO PARA TI:
#Cambia el peso de C - D a 1 (elimina la arista y vuelvela a agregar) y calcula otra vez de A a E.
