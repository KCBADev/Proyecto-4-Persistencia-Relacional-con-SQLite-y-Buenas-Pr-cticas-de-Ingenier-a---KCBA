"""
grafos.py
---------
Proyecto 4 - Programación III (Unidad 4)
Autor: Kevin Cristopher Bautista Aviña

Clases del grafo ponderado dirigido y algoritmo de Dijkstra.
Este módulo no sabe nada de bases de datos ni de Streamlit:
solo recibe conexiones y calcula rutas óptimas.
"""

import heapq


class Nodo:
    """Representa una ubicación del grafo con sus vecinos y costos."""

    def __init__(self, nombre: str) -> None:
        """Crea un nodo con su nombre y un diccionario vacío de vecinos."""
        self.nombre: str = nombre
        self.vecino: dict[str, float] = {}

    def conectar(self, destino: str, costo: float) -> None:
        """Agrega (o actualiza) una conexión hacia otro nodo."""
        self.vecino[destino] = costo


class Grafo:
    """Grafo ponderado dirigido construido a partir de objetos Nodo."""

    def __init__(self) -> None:
        """Inicializa el grafo sin nodos."""
        self.nodos: dict[str, Nodo] = {}

    def agregar_nodo(self, nombre: str) -> Nodo:
        """Regresa el nodo con ese nombre; si no existe, lo crea."""
        if nombre not in self.nodos:
            self.nodos[nombre] = Nodo(nombre)
        return self.nodos[nombre]

    def conectar(self, origen: str, destino: str, peso: float) -> None:
        """Crea la conexión origen -> destino con su peso."""
        if peso <= 0:
            raise ValueError("El peso debe ser mayor a cero.")
        self.agregar_nodo(origen).conectar(destino, peso)
        self.agregar_nodo(destino)

    def nombres_nodos(self) -> list[str]:
        """Lista ordenada de los nombres de todos los nodos."""
        return sorted(self.nodos)

    def dijkstra(self, origen: str, destino: str) -> tuple[list[str], float]:
        """
        Calcula la ruta más barata de origen a destino.

        Regresa una tupla (camino, costo_total).
        Lanza KeyError si algún nodo no existe y ValueError si no hay ruta.
        """
        if origen not in self.nodos or destino not in self.nodos:
            raise KeyError("El nodo de origen o destino no existe.")

        distancias: dict[str, float] = {n: float("inf") for n in self.nodos}
        anterior: dict[str, str | None] = {n: None for n in self.nodos}
        distancias[origen] = 0
        pendientes: list[tuple[float, str]] = [(0, origen)]

        while pendientes:
            costo_actual, actual = heapq.heappop(pendientes)
            if actual == destino:
                break
            if costo_actual > distancias[actual]:
                continue
            for vecino, peso in self.nodos[actual].vecino.items():
                nuevo_costo = costo_actual + peso
                if nuevo_costo < distancias[vecino]:
                    distancias[vecino] = nuevo_costo
                    anterior[vecino] = actual
                    heapq.heappush(pendientes, (nuevo_costo, vecino))

        if distancias[destino] == float("inf"):
            raise ValueError(f"No existe ruta de {origen} a {destino}.")

        camino: list[str] = []
        paso: str | None = destino
        while paso is not None:
            camino.insert(0, paso)
            paso = anterior[paso]
        return camino, distancias[destino]
