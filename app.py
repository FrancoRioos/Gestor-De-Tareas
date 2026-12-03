
from flask import Flask, render_template, request, redirect
from datetime import date, datetime
from database import conectar, crear_tabla
import sqlite3

app = Flask(__name__)

app.secret_key = "clave_temporal_gestor_tareas"

# Creamos la tabla si todavía no existe
crear_tabla()


# ==========================================
# MIS TAREAS
# ==========================================

@app.route("/")
def inicio():
    conexion = conectar()

    try:
        tareas_pendientes = conexion.execute("""
            SELECT *
            FROM tareas
            WHERE completada = 0
            ORDER BY
                CASE prioridad
                    WHEN 'Alta' THEN 1
                    WHEN 'Media' THEN 2
                    WHEN 'Baja' THEN 3
                    ELSE 4
                END,
                id DESC
        """).fetchall()

        tareas_completadas = conexion.execute("""
            SELECT *
            FROM tareas
            WHERE completada = 1
            ORDER BY id DESC
        """).fetchall()

        total_pendientes = len(tareas_pendientes)
        total_completadas = len(tareas_completadas)

        hoy = date.today().isoformat()

        total_vencidas = sum(
            1
            for tarea in tareas_pendientes
            if tarea["fecha_vencimiento"]
            and tarea["fecha_vencimiento"] < hoy
        )

        return render_template(
            "index.html",
            tareas=tareas_pendientes,
            tareas_completadas=tareas_completadas,
            total_pendientes=total_pendientes,
            total_completadas=total_completadas,
            hoy=hoy,
            total_vencidas=total_vencidas
        )

    finally:
        conexion.close()


# ==========================================
# TAREAS COMPLETADAS
# ==========================================

@app.route("/completadas")
def completadas():
    conexion = conectar()

    try:
        tareas_completadas = conexion.execute("""
            SELECT *
            FROM tareas
            WHERE completada = 1
            ORDER BY id DESC
        """).fetchall()

        return render_template(
            "completadas.html",
            tareas_completadas=tareas_completadas
        )

    finally:
        conexion.close()


# ==========================================
# AGREGAR TAREA
# ==========================================


@app.route("/agregar", methods=["GET", "POST"])
def agregar():

    # Si entramos a la página, mostramos el formulario
    if request.method == "GET":
        return render_template("agregar.html")

    # Si enviamos el formulario, procesamos los datos
    titulo = request.form.get("titulo", "").strip()
    descripcion = request.form.get("descripcion", "").strip()
    fecha_asignacion = request.form.get(
        "fecha_asignacion", ""
    ).strip()
    fecha_vencimiento = request.form.get(
        "fecha", ""
    ).strip()
    prioridad = request.form.get("prioridad", "Media")

    if not titulo or not fecha_asignacion:
        return (
            "El título y la fecha de asignación son obligatorios.",
            400
        )

    try:
        fecha_inicio = datetime.strptime(
            fecha_asignacion, "%Y-%m-%d"
        ).date()

        if fecha_vencimiento:
            fecha_fin = datetime.strptime(
                fecha_vencimiento, "%Y-%m-%d"
            ).date()

            if fecha_fin < fecha_inicio:
                return (
                    "La fecha de vencimiento no puede ser anterior "
                    "a la fecha de asignación.",
                    400
                )

    except ValueError:
        return "Ingresá fechas válidas.", 400

    if prioridad not in ("Alta", "Media", "Baja"):
        return "La prioridad seleccionada no es válida.", 400

    conexion = conectar()

    try:
        conexion.execute("""
            INSERT INTO tareas (
                titulo,
                descripcion,
                fecha_asignacion,
                fecha_vencimiento,
                prioridad
            )
            VALUES (?, ?, ?, ?, ?)
        """, (
            titulo,
            descripcion,
            fecha_asignacion,
            fecha_vencimiento or None,
            prioridad
        ))

        conexion.commit()

    except sqlite3.Error:
        conexion.rollback()
        app.logger.exception("Error al guardar una tarea")
        return (
            "No se pudo guardar la tarea. Intentá nuevamente.",
            500
        )

    finally:
        conexion.close()
        

    return redirect("/")

# ==========================================
# COMPLETAR TAREA
# ==========================================

@app.route("/completar/<int:tarea_id>", methods=["POST"])
def completar(tarea_id):
    conexion = conectar()

    try:
        conexion.execute("""
            UPDATE tareas
            SET completada = 1
            WHERE id = ?
        """, (tarea_id,))

        conexion.commit()

    except sqlite3.Error:
        conexion.rollback()
        app.logger.exception("Error al completar una tarea")
        return (
            "No se pudo completar la tarea. Intentá nuevamente.",
            500
        )

    finally:
        conexion.close()


    return redirect("/")



@app.route("/completar-todas", methods=["POST"])
def completar_todas():
    conexion = conectar()

    try:
        conexion.execute("""
            UPDATE tareas
            SET completada = 1
            WHERE completada = 0
        """)

        conexion.commit()

    except sqlite3.Error:
        conexion.rollback()
        app.logger.exception("Error al completar todas las tareas")
        return (
            "No se pudieron completar las tareas. Intentá nuevamente.",
            500
        )

    finally:
        conexion.close()

    return redirect("/")


@app.route("/eliminar-completadas", methods=["POST"])
def eliminar_completadas():
    conexion = conectar()

    try:
        conexion.execute("""
            DELETE FROM tareas
            WHERE completada = 1
        """)

        conexion.commit()

    except sqlite3.Error:
        conexion.rollback()
        app.logger.exception("Error al eliminar las tareas completadas")
        return (
            "No se pudieron eliminar las tareas completadas. "
            "Intentá nuevamente.",
            500
        )

    finally:
        conexion.close()

    return redirect("/")


# ==========================================
# ELIMINAR TAREA
# ==========================================

@app.route("/eliminar/<int:tarea_id>", methods=["POST"])
def eliminar(tarea_id):
    conexion = conectar()

    try:
        conexion.execute("""
            DELETE FROM tareas
            WHERE id = ?
        """, (tarea_id,))

        conexion.commit()

    except sqlite3.Error:
        conexion.rollback()
        app.logger.exception("Error al eliminar una tarea")
        return (
            "No se pudo eliminar la tarea. Intentá nuevamente.",
            500
        )

    finally:
        conexion.close()

    return redirect("/")


# ==========================================
# EDITAR TAREA
# ==========================================

@app.route("/editar/<int:tarea_id>", methods=["GET", "POST"])
def editar(tarea_id):
    conexion = conectar()

    try:
        tarea = conexion.execute("""
            SELECT *
            FROM tareas
            WHERE id = ?
        """, (tarea_id,)).fetchone()

        if tarea is None:
            return "La tarea no existe.", 404

        if request.method == "POST":
            titulo = request.form.get("titulo", "").strip()
            descripcion = request.form.get(
                "descripcion", ""
            ).strip()
            fecha_asignacion = request.form.get(
                "fecha_asignacion", ""
            ).strip()
            fecha_vencimiento = request.form.get(
                "fecha", ""
            ).strip()
            prioridad = request.form.get("prioridad", "Media")

            if not titulo or not fecha_asignacion:
                return (
                    "El título y la fecha de asignación son obligatorios.",
                    400
                )

            try:
                fecha_inicio = datetime.strptime(
                    fecha_asignacion, "%Y-%m-%d"
                ).date()

                fecha_fin = None

                if fecha_vencimiento:
                    fecha_fin = datetime.strptime(
                        fecha_vencimiento, "%Y-%m-%d"
                    ).date()

                    if fecha_fin < fecha_inicio:
                        return (
                            "La fecha de vencimiento no puede ser "
                            "anterior a la fecha de asignación.",
                            400
                        )

            except ValueError:
                return "Ingresá fechas válidas.", 400

            if prioridad not in ("Alta", "Media", "Baja"):
                return "La prioridad seleccionada no es válida.", 400

            conexion.execute("""
                UPDATE tareas
                SET titulo = ?,
                    descripcion = ?,
                    fecha_asignacion = ?,
                    fecha_vencimiento = ?,
                    prioridad = ?
                WHERE id = ?
            """, (
                titulo,
                descripcion,
                fecha_asignacion,
                fecha_vencimiento or None,
                prioridad,
                tarea_id
            ))

            conexion.commit()
            
            return redirect("/")

        return render_template("editar.html", tarea=tarea)

    except sqlite3.Error:
        conexion.rollback()
        app.logger.exception("Error al editar una tarea")
        return (
            "No se pudo editar la tarea. Intentá nuevamente.",
            500
        )

    finally:
        conexion.close()


if __name__ == "__main__":
    app.run(debug=True)
