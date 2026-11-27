#EJERCICIO 3 de 8: Preguntarle cosas al grafo: VECINOS y GRADO

#Traemos el Grafo del ejercicio 2 (que ya trae todo lo del ejercicio 1)
from ejercicio2_aristas import Grafo as GrafoEjercicio2
from ejercicio2_aristas import construir_ejemplo


class Grafo(GrafoEjercicio2):

    def son_vecinos(self, origen, destino):
        #Dos vertices son vecinos si los une una linea
        if origen not in self.vertices:
            return False
        return destino in self.vertices[origen]

    def vecinos(self, vertice):
        #Los vecinos son las llaves de su diccionario
        return list(self.vertices[vertice])

    def grado(self, vertice):
        #Grado = cuantos vecinos tiene
        return len(self.vertices[vertice])


if __name__ == "__main__":
    grafo = Grafo()
    construir_ejemplo(grafo)

    print("\n--- PREGUNTAS ---")
    print("Vecinos de D:", grafo.vecinos("D"))
    print("Grado de D:", grafo.grado("D"))
    print("Vecinos de E:", grafo.vecinos("E"))
    print("Grado de E:", grafo.grado("E"))
    print("A y C son vecinos?", grafo.son_vecinos("A", "C"))
    print("A y D son vecinos?", grafo.son_vecinos("A", "D"))


#RETO PARA TI:
#Escribe el metodo vertice_con_mas_vecinos() que regrese el vertice de mayor grado.
