#EJERCICIO 1 de 8: Crear el grafo y agregar VERTICES (los puntos)

#REGLA GRAFOS:
#Un grafo son PUNTOS (vertices) unidos por LINEAS (aristas).
#A diferencia del arbol, aqui NO hay raiz ni hijos:
#cualquier vertice se puede unir con cualquier otro.
#Cada linea tiene un PESO (por ejemplo, los kilometros entre dos ciudades)

#Este es el grafo que vamos a construir en los 8 ejercicios:

#        A ----4---- B
#        |         / |
#        2       1   5
#        |     /     |
#        C ----8---- D ----3---- E

#Como lo guardamos en Python?
#Con un DICCIONARIO: cada vertice guarda a sus vecinos y el peso para llegar
#   "A": {"B": 4, "C": 2}       <--- A esta unido con B (peso 4) y con C (peso 2)
#   "B": {"A": 4, "D": 5, "C": 1}
#   "C": {"A": 2, "B": 1, "D": 8}
#   "D": {"B": 5, "C": 8, "E": 3}
#   "E": {"D": 3}
#En este ejercicio solo agregamos los puntos, todavia sin lineas.


class Grafo:

    #Constructor: se ejecuta cuando creamos un grafo nuevo
    def __init__(self):
        #Al principio el grafo no tiene ningun vertice
        self.vertices = {}

    def esta_vacio(self):
        #Si el diccionario no tiene nada, el grafo esta vacio
        return len(self.vertices) == 0

    def agregar_vertice(self, vertice):
        #No se permiten vertices repetidos
        if vertice in self.vertices:
            print("El vertice", vertice, "ya existe")
            return
        #Un vertice nuevo empieza SIN vecinos: {} vacio
        self.vertices[vertice] = {}
        print("Se agrego el vertice", vertice)

    def mostrar(self):
        #Imprimimos cada vertice con sus vecinos
        for vertice in self.vertices:
            print(vertice, "->", self.vertices[vertice])


#Esto SOLO se ejecuta cuando corres este archivo directamente.
#Cuando otro ejercicio hace "import" de este archivo, esta parte NO se ejecuta.
if __name__ == "__main__":
    grafo = Grafo()
    print("Esta vacio el grafo?", 'Si' if grafo.esta_vacio() else 'No')

    for vertice in ("A", "B", "C", "D", "E"):
        grafo.agregar_vertice(vertice)

    grafo.agregar_vertice("A")          #Ya existe: no se repite

    print("Esta vacio el grafo?", 'Si' if grafo.esta_vacio() else 'No')
    print("\n--- ASI SE VE EL GRAFO ---")
    #Todavia no hay lineas: cada vertice tiene sus vecinos vacios {}
    grafo.mostrar()


#RETO PARA TI:
#Crea un grafo con 4 ciudades de tu estado y muestralo.
