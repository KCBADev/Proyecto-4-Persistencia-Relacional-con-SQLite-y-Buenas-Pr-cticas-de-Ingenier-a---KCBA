# Proyecto 4 – Rutas óptimas con SQLite

**Materia:** Programación III – Unidad 4
**Alumno:** Kevin Cristopher Bautista Aviña

## ¿Qué hace el programa?

Es una página web hecha en Streamlit donde se registran "tramos" entre ubicaciones (por ejemplo, de A a B cuesta 8) y el programa calcula cuál es el camino más barato para ir de un punto a otro usando el algoritmo de Dijkstra.

En las unidades anteriores los datos se guardaban en un archivo `nodos.csv`. En esta versión se cambió por una base de datos SQLite (`nodos.db`), que es más ordenada y no deja guardar datos incorrectos.

## ¿Cómo funciona?

1. Al abrir la app se crea la base de datos (si no existe) con algunos tramos de prueba.
2. Se leen los tramos de la base de datos y se arma el grafo en memoria (`st.session_state`), así no se vuelve a consultar la base en cada clic.
3. En el formulario se puede agregar un tramo nuevo. Se limpian los espacios, se pasa a mayúsculas y se revisa que no esté vacío ni repetido y que el peso sea mayor a cero. Después de guardar, el grafo en memoria se vuelve a sincronizar.
4. La tabla muestra todos los tramos guardados.
5. Se eligen el origen y el destino en listas desplegables (ya no se escriben a mano) y el programa muestra el camino óptimo y su costo total.

## La base de datos

Se separó en dos tablas para no repetir nombres:

- **nodos**: `id_nodo` (llave primaria) y `nombre` (único, no vacío).
- **conexiones**: `id_conexion`, `id_origen` y `id_destino` (llaves foráneas hacia `nodos`), y `peso` con `CHECK (peso > 0)`. Además no se permite repetir el mismo tramo ni conectar un nodo consigo mismo.

Para mostrar los tramos con nombres se usa un `JOIN` entre las dos tablas, y todas las consultas usan marcadores `?` para no meter texto directo en el SQL. La estructura y los registros se revisaron en DBeaver.

## Organización del código

| Archivo | Qué contiene |
|---|---|
| `app.py` | Solo la interfaz en Streamlit. No tiene nada de `sqlite3` ni `pandas`. |
| `db_handler.py` | Todo lo de la base de datos: esquema, inserciones, consulta con JOIN y el DataFrame de pandas. |
| `grafos.py` | Las clases `Nodo` y `Grafo` y el algoritmo de Dijkstra. |
| `nodos.db` | Base de datos con registros de prueba. |
| `requirements.txt` | Librerías usadas con su versión. |

Cada bloque `try` tiene al menos dos `except` específicos. En `db_handler.py` los errores de SQLite (`IntegrityError`, `OperationalError`) se convierten en errores propios (`ConexionDuplicadaError`, `BaseDatosError`) para que `app.py` los muestre con `st.error` o `st.warning` sin tener que importar `sqlite3`. Se quitó el código viejo de consola (`input()` / `print()`) y todo pasa la revisión de `flake8`.

## Herramientas

- Python 3.13
- Streamlit, pandas y flake8 (versiones en `requirements.txt`)
- SQLite (`sqlite3`, incluido en Python)
- DBeaver para revisar la base de datos
- Git y GitHub

## Cómo ejecutarlo

```bash
pip install -r requirements.txt
streamlit run app.py
```

Para revisar el estilo:

```bash
flake8 app.py db_handler.py grafos.py
```

## Conclusión de la materia

<!-- Kevin: ajusta este texto con tus propias palabras antes de entregar -->

En Programación III aprendí a pensar los programas por partes. Empezamos con algo sencillo, nodos que se conectan con un costo, y terminamos con una aplicación web que guarda la información en una base de datos y calcula rutas óptimas. Lo que más me gustó fue ver cómo el mismo proyecto fue creciendo unidad por unidad: primero la programación orientada a objetos con los grafos, luego Dijkstra, después el manejo de excepciones y la interfaz en Streamlit, y al final la base de datos. Así se entiende para qué sirve cada tema y no se queda en ejercicios sueltos.

También me sirvió mucho separar el código en capas. Al principio tenía todo mezclado en un solo archivo y era difícil encontrar los errores; ahora, si falla la base de datos, sé que el problema está en `db_handler.py` y no en la interfaz. Eso lo puedo aplicar directo en los sistemas que uso en mi trabajo.

Lo que menos me gustó fue que algunas entregas se juntaron con otras materias y el tiempo quedó muy justo. Siento que puedo mejorar en escribir pruebas automáticas, en usar Git con más constancia (commits pequeños y frecuentes) y en entender mejor el SQL más avanzado.
