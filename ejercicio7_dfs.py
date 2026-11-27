#EJERCICIO 7 de 8: Recorrido en PROFUNDIDAD (DFS) con recursion

from ejercicio6_bfs import Grafo as GrafoEjercicio6
from ejercicio2_aristas import construir_ejemplo


class Grafo(GrafoEjercicio6):

    #Recorrido en PROFUNDIDAD (DFS)
    #Como en un laberinto: sigue un camino hasta el fondo y luego regresa
    #Usa RECURSION, igual que inorden y preorden del arbol
    def dfs(self, actual, visitados=None):
        #La primera vez, la lista de visitados esta vacia
        if visitados is None:
            visitados = []
        visitados.append(actual)
        print(actual, end=" ")
        #Para cada vecino no visitado, llamamos al mismo metodo
        for vecino in self.vecinos(actual):
            if vecino not in visitados:
                self.dfs(vecino, visitados)


if __name__ == "__main__":
    grafo = Grafo()
    construir_ejemplo(grafo)

    print("\n--- BFS contra DFS ---")
    #Los dos visitan a todos, pero en distinto orden
    print("BFS (anchura) desde A:    ", end=" ")
    grafo.bfs("A")
    print("\nDFS (profundidad) desde A:", end=" ")
    #DFS: de A baja a B, de B baja a D (no a C!), de D a C, regresa y llega a E
    grafo.dfs("A")
    print()


#RETO PARA TI:
#Escribe dfs SIN recursion, usando una lista como pila (append y pop()).
