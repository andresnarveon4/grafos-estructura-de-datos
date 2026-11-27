#EJERCICIO 2 de 8: Unir los vertices con ARISTAS (las lineas) y su peso

#Traemos el Grafo del ejercicio 1 (con esta_vacio, agregar_vertice y mostrar)
from ejercicio1_vertices import Grafo as GrafoEjercicio1


#HERENCIA: "class Grafo(GrafoEjercicio1)" significa que este Grafo nuevo
#ya tiene TODO lo del ejercicio 1, y aqui solo le agregamos lo nuevo.
class Grafo(GrafoEjercicio1):

    def agregar_arista(self, origen, destino, peso):
        #Los dos vertices deben existir antes de unirlos
        if origen not in self.vertices or destino not in self.vertices:
            print("No se puede unir", origen, "con", destino, "porque falta un vertice")
            return
        #La linea sirve para los dos lados:
        #A conoce a B ...
        self.vertices[origen][destino] = peso
        #... y B conoce a A
        self.vertices[destino][origen] = peso
        print("Se unio", origen, "con", destino, "con peso", peso)


#Arma el grafo de ejemplo:
#        A ----4---- B
#        |         / |
#        2       1   5
#        |     /     |
#        C ----8---- D ----3---- E
#Los siguientes ejercicios tambien lo usan, asi no lo escribimos cada vez.
def construir_ejemplo(grafo):
    for vertice in ("A", "B", "C", "D", "E"):
        grafo.agregar_vertice(vertice)
    grafo.agregar_arista("A", "B", 4)
    grafo.agregar_arista("A", "C", 2)
    grafo.agregar_arista("B", "D", 5)
    grafo.agregar_arista("B", "C", 1)
    grafo.agregar_arista("C", "D", 8)
    grafo.agregar_arista("D", "E", 3)


if __name__ == "__main__":
    grafo = Grafo()
    construir_ejemplo(grafo)

    grafo.agregar_arista("A", "Z", 7)   #Z no existe: no se puede unir

    print("\n--- ASI SE VE EL GRAFO ---")
    #Fijate: si A tiene a B como vecino, B tambien tiene a A
    grafo.mostrar()


#RETO PARA TI:
#Une tus 4 ciudades con los kilometros reales entre ellas.
