"""
db_handler.py
-------------
Proyecto 4 - Programación III (Unidad 4)
Autor: Kevin Cristopher Bautista Aviña

Capa de persistencia. Es el único módulo que usa sqlite3 y pandas.
Maneja el esquema normalizado (nodos y conexiones), las consultas
con JOIN y los marcadores parametrizados (?).

Los errores de sqlite3 se traducen a excepciones propias para que
app.py pueda mostrarlos sin importar sqlite3.
"""

import sqlite3

import pandas as pd

RUTA_BD = "nodos.db"

ESQUEMA = """
CREATE TABLE IF NOT EXISTS nodos (
    id_nodo INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre  TEXT NOT NULL UNIQUE CHECK (TRIM(nombre) <> '')
);

CREATE TABLE IF NOT EXISTS conexiones (
    id_conexion INTEGER PRIMARY KEY AUTOINCREMENT,
    id_origen   INTEGER NOT NULL,
    id_destino  INTEGER NOT NULL,
    peso        REAL    NOT NULL CHECK (peso > 0),
    FOREIGN KEY (id_origen)  REFERENCES nodos (id_nodo),
    FOREIGN KEY (id_destino) REFERENCES nodos (id_nodo),
    UNIQUE (id_origen, id_destino),
    CHECK (id_origen <> id_destino)
);
"""

CONSULTA_JOIN = """
SELECT o.nombre AS origen, d.nombre AS destino, c.peso
FROM conexiones AS c
JOIN nodos AS o ON c.id_origen = o.id_nodo
JOIN nodos AS d ON c.id_destino = d.id_nodo
ORDER BY o.nombre, d.nombre;
"""

DATOS_PRUEBA = [
    ("A", "B", 8),
    ("A", "C", 5),
    ("B", "D", 2),
    ("C", "D", 7),
    ("C", "B", 2),
    ("D", "E", 4),
    ("B", "E", 9),
]


class ConexionDuplicadaError(Exception):
    """Se lanza cuando el tramo ya existe o viola una restricción."""


class BaseDatosError(Exception):
    """Se lanza cuando la base de datos no se puede abrir o consultar."""


def _conectar() -> sqlite3.Connection:
    """Abre la conexión a SQLite con las llaves foráneas activadas."""
    conexion = sqlite3.connect(RUTA_BD)
    conexion.execute("PRAGMA foreign_keys = ON;")
    return conexion


def inicializar_bd() -> None:
    """Crea las tablas si no existen y carga datos de prueba si está vacía."""
    try:
        with _conectar() as conexion:
            conexion.executescript(ESQUEMA)
            total = conexion.execute(
                "SELECT COUNT(*) FROM conexiones;"
            ).fetchone()[0]
        if total == 0:
            for origen, destino, peso in DATOS_PRUEBA:
                agregar_conexion(origen, destino, peso)
    except sqlite3.OperationalError as error:
        raise BaseDatosError(f"No se pudo crear el esquema: {error}")
    except sqlite3.DatabaseError as error:
        raise BaseDatosError(f"Archivo de base de datos dañado: {error}")


def _obtener_id_nodo(conexion: sqlite3.Connection, nombre: str) -> int:
    """Regresa el id del nodo; si no existe lo inserta primero."""
    fila = conexion.execute(
        "SELECT id_nodo FROM nodos WHERE nombre = ?;", (nombre,)
    ).fetchone()
    if fila is not None:
        return int(fila[0])
    cursor = conexion.execute(
        "INSERT INTO nodos (nombre) VALUES (?);", (nombre,)
    )
    return int(cursor.lastrowid)


def agregar_conexion(origen: str, destino: str, peso: float) -> None:
    """
    Valida y guarda un tramo nuevo en la tabla conexiones.

    Lanza ValueError si los datos no son válidos, ConexionDuplicadaError
    si el tramo ya existe y BaseDatosError si falla SQLite.
    """
    origen = origen.strip().upper()
    destino = destino.strip().upper()
    if not origen or not destino:
        raise ValueError("Origen y destino no pueden estar vacíos.")
    if origen == destino:
        raise ValueError("El origen y el destino deben ser distintos.")
    if peso <= 0:
        raise ValueError("El peso debe ser mayor a cero.")

    try:
        with _conectar() as conexion:
            id_origen = _obtener_id_nodo(conexion, origen)
            id_destino = _obtener_id_nodo(conexion, destino)
            conexion.execute(
                "INSERT INTO conexiones (id_origen, id_destino, peso) "
                "VALUES (?, ?, ?);",
                (id_origen, id_destino, peso),
            )
    except sqlite3.IntegrityError:
        raise ConexionDuplicadaError(
            f"El tramo {origen} -> {destino} ya está registrado."
        )
    except sqlite3.OperationalError as error:
        raise BaseDatosError(f"Error al guardar en la BD: {error}")


def obtener_conexiones() -> list[tuple[str, str, float]]:
    """Regresa los tramos (origen, destino, peso) usando JOIN."""
    try:
        with _conectar() as conexion:
            return conexion.execute(CONSULTA_JOIN).fetchall()
    except sqlite3.OperationalError as error:
        raise BaseDatosError(f"Error al consultar conexiones: {error}")
    except sqlite3.DatabaseError as error:
        raise BaseDatosError(f"Base de datos no válida: {error}")


def tabla_conexiones() -> pd.DataFrame:
    """Regresa los tramos con JOIN como DataFrame para mostrar en pantalla."""
    try:
        with _conectar() as conexion:
            return pd.read_sql_query(CONSULTA_JOIN, conexion)
    except sqlite3.OperationalError as error:
        raise BaseDatosError(f"Error al leer la tabla: {error}")
    except pd.errors.DatabaseError as error:
        raise BaseDatosError(f"pandas no pudo leer la consulta: {error}")
