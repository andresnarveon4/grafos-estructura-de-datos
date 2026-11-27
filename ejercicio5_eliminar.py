#EJERCICIO 5 de 8: ELIMINAR una arista

from ejercicio4_contar import Grafo as GrafoEjercicio4
from ejercicio2_aristas import construir_ejemplo


class Grafo(GrafoEjercicio4):

    def eliminar_arista(self, origen, destino):
        #Verificamos que la linea exista (son_vecinos viene del ejercicio 3)
        if not self.son_vecinos(origen, destino):
            print("No existe la arista", origen, "-", destino)
            return
        #Borramos de los dos lados
        del self.vertices[origen][destino]
        del self.vertices[destino][origen]
        print("Se elimino la arista", origen, "-", destino)


if __name__ == "__main__":
    grafo = Grafo()
    construir_ejemplo(grafo)

    print("\n--- ANTES ---")
    grafo.mostrar()
    print("Total de aristas:", grafo.contar_aristas())

    grafo.eliminar_arista("B", "C")
    grafo.eliminar_arista("B", "C")     #Ya no existe: no se puede borrar dos veces

    print("\n--- DESPUES ---")
    #B ya no tiene a C, y C ya no tiene a B
    grafo.mostrar()
    print("Total de aristas:", grafo.contar_aristas())


#RETO PARA TI:
#Escribe eliminar_vertice(v). Ojo: tambien hay que borrarlo de los vecinos de los demas.
