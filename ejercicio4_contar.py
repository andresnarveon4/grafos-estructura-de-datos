#EJERCICIO 4 de 8: CONTAR vertices y aristas

from ejercicio3_vecinos_y_grado import Grafo as GrafoEjercicio3
from ejercicio2_aristas import construir_ejemplo


class Grafo(GrafoEjercicio3):

    def contar_vertices(self):
        return len(self.vertices)

    def contar_aristas(self):
        total = 0
        for vertice in self.vertices:
            #grado() lo heredamos del ejercicio 3
            total = total + self.grado(vertice)
        #Cada linea la contamos dos veces (A-B y B-A), por eso dividimos entre 2
        return total // 2


if __name__ == "__main__":
    grafo = Grafo()
    construir_ejemplo(grafo)

    print("\n--- METRICAS ---")
    print("Total de vertices:", grafo.contar_vertices())
    print("Total de aristas:", grafo.contar_aristas())

    #Dato curioso: la suma de todos los grados es el DOBLE de las aristas
    suma = 0
    for vertice in ("A", "B", "C", "D", "E"):
        suma = suma + grafo.grado(vertice)
    print("Suma de los grados:", suma, "= 2 x", grafo.contar_aristas())


#RETO PARA TI:
#Agrega una arista nueva y comprueba que el dato curioso se sigue cumpliendo.
