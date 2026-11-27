#EJERCICIO 6 de 8: Recorrido en ANCHURA (BFS) con una cola

from ejercicio5_eliminar import Grafo as GrafoEjercicio5
from ejercicio2_aristas import construir_ejemplo


class Grafo(GrafoEjercicio5):

    #Recorrido en ANCHURA (BFS)
    #Como una piedra en el agua: primero los vecinos, luego los vecinos de los vecinos
    #Usa una COLA: el primero que entra es el primero que sale
    def bfs(self, inicio):
        visitados = [inicio]
        cola = [inicio]
        while len(cola) > 0:
            #Sacamos al PRIMERO de la fila
            actual = cola.pop(0)
            print(actual, end=" ")
            #Formamos en la fila a sus vecinos que todavia no hemos visto
            for vecino in self.vecinos(actual):
                if vecino not in visitados:
                    visitados.append(vecino)
                    cola.append(vecino)


if __name__ == "__main__":
    grafo = Grafo()
    construir_ejemplo(grafo)

    print("\n--- RECORRIDO BFS ---")
    #Primero A, luego sus vecinos (B y C), luego los vecinos de ellos (D), y al final E
    print("BFS desde A:", end=" ")
    grafo.bfs("A")
    print("\nBFS desde E:", end=" ")
    grafo.bfs("E")
    print()


#RETO PARA TI:
#Escribe es_conexo(): usa la idea de bfs y revisa si se visitaron TODOS los vertices.
