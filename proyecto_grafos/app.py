"""
app.py
------
Proyecto 4 - Programación III (Unidad 4)
Autor: Kevin Cristopher Bautista Aviña

Interfaz gráfica en Streamlit. Aquí no hay sqlite3 ni pandas:
todo el acceso a datos pasa por db_handler.py y la lógica del
grafo vive en grafos.py.

Ejecutar con:  streamlit run app.py
"""

import streamlit as st

import db_handler
from grafos import Grafo


def sincronizar_memoria() -> None:
    """Lee los tramos de la BD (JOIN) y reconstruye el grafo en RAM."""
    try:
        conexiones = db_handler.obtener_conexiones()
        grafo = Grafo()
        for origen, destino, peso in conexiones:
            grafo.conectar(origen, destino, peso)
        st.session_state.grafo = grafo
        st.session_state.tabla = db_handler.tabla_conexiones()
    except db_handler.BaseDatosError as error:
        st.error(f"No se pudo leer la base de datos: {error}")
    except ValueError as error:
        st.warning(f"Se encontró un tramo inválido: {error}")


def iniciar_app() -> None:
    """Crea la BD la primera vez y carga el grafo una sola vez por sesión."""
    if "grafo" in st.session_state:
        return
    try:
        db_handler.inicializar_bd()
    except db_handler.BaseDatosError as error:
        st.error(f"Error al iniciar la base de datos: {error}")
        st.stop()
    except ValueError as error:
        st.warning(f"Datos de prueba inválidos: {error}")
    sincronizar_memoria()


def seccion_registro() -> None:
    """Formulario para registrar un tramo nuevo."""
    st.subheader("Registrar nueva conexión")
    with st.form("form_conexion", clear_on_submit=True):
        col1, col2, col3 = st.columns(3)
        origen = col1.text_input("Origen")
        destino = col2.text_input("Destino")
        peso = col3.number_input(
            "Peso / distancia", min_value=0.1, value=1.0, step=0.5
        )
        enviado = st.form_submit_button("Guardar conexión")

    if not enviado:
        return
    if not origen.strip() or not destino.strip():
        st.warning("Escribe el origen y el destino.")
        return
    try:
        db_handler.agregar_conexion(origen, destino, peso)
        sincronizar_memoria()
        st.success(
            f"Tramo {origen.strip().upper()} -> "
            f"{destino.strip().upper()} guardado."
        )
    except db_handler.ConexionDuplicadaError as error:
        st.warning(str(error))
    except db_handler.BaseDatosError as error:
        st.error(str(error))
    except ValueError as error:
        st.warning(str(error))


def seccion_tabla() -> None:
    """Muestra los tramos guardados en la BD (consulta con JOIN)."""
    st.subheader("Conexiones registradas")
    tabla = st.session_state.get("tabla")
    if tabla is None or tabla.empty:
        st.info("Todavía no hay conexiones registradas.")
        return
    st.dataframe(tabla, hide_index=True, width="stretch")


def seccion_dijkstra() -> None:
    """Selectores dinámicos y cálculo de la ruta óptima."""
    st.subheader("Ruta óptima (Dijkstra)")
    grafo: Grafo = st.session_state.grafo
    nombres = grafo.nombres_nodos()
    if len(nombres) < 2:
        st.info("Se necesitan al menos dos nodos para calcular una ruta.")
        return

    col1, col2 = st.columns(2)
    origen = col1.selectbox("Nodo de origen", nombres)
    destino = col2.selectbox("Nodo de destino", nombres, index=1)

    if not st.button("Calcular ruta"):
        return
    if origen == destino:
        st.warning("Elige un origen y un destino diferentes.")
        return
    try:
        camino, costo = grafo.dijkstra(origen, destino)
        st.success(f"Camino óptimo: {' -> '.join(camino)}")
        st.metric("Costo total", f"{costo:g}")
    except KeyError as error:
        st.error(f"Nodo no encontrado: {error}")
    except ValueError as error:
        st.warning(str(error))


def main() -> None:
    """Punto de entrada de la aplicación."""
    st.set_page_config(page_title="Rutas óptimas", page_icon="🗺️")
    st.title("Sistema de rutas óptimas con SQLite")
    st.caption("Grafo dirigido + Dijkstra + persistencia en nodos.db")
    iniciar_app()

    seccion_registro()
    st.divider()
    seccion_tabla()
    st.divider()
    seccion_dijkstra()


if __name__ == "__main__":
    main()
