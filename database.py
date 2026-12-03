
import sqlite3


def conectar():
    conexion = sqlite3.connect("tareas.db")
    conexion.row_factory = sqlite3.Row
    return conexion


def crear_tabla():
    conexion = conectar()

    conexion.execute("""
        CREATE TABLE IF NOT EXISTS tareas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            titulo TEXT NOT NULL,
            descripcion TEXT,
            fecha_asignacion TEXT NOT NULL,
            fecha_vencimiento TEXT,
            completada INTEGER NOT NULL DEFAULT 0,
            prioridad TEXT NOT NULL DEFAULT 'Media'
        )
    """)

    # Comprobamos si la tabla ya tiene la columna prioridad
    columnas = conexion.execute(
        "PRAGMA table_info(tareas)"
    ).fetchall()

    nombres_columnas = [columna["name"] for columna in columnas]

    # Si la tabla ya existía, agregamos la columna sin borrar datos
    if "prioridad" not in nombres_columnas:
        conexion.execute("""
            ALTER TABLE tareas
            ADD COLUMN prioridad TEXT NOT NULL DEFAULT 'Media'
        """)

    conexion.commit()
    conexion.close()
