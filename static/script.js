
const filtroEstado = document.getElementById("filtroEstado");
const filtroPrioridad = document.getElementById("filtroPrioridad");

const tarjetasTareas = document.querySelectorAll(
    ".listado-tareas .tarea-item"
);

function filtrarTareas() {
    const estadoSeleccionado = filtroEstado.value;
    const prioridadSeleccionada = filtroPrioridad.value;

    tarjetasTareas.forEach(function (tarea) {
        const estadoTarea = tarea.dataset.estado;

        const elementoPrioridad = tarea.querySelector(".prioridad");

        const prioridadTarea = elementoPrioridad
            ? elementoPrioridad.textContent
                .replace("Prioridad:", "")
                .trim()
                .toLowerCase()
            : "";

        const coincideEstado =
            estadoSeleccionado === "todas" ||
            estadoTarea === estadoSeleccionado;

        const coincidePrioridad =
            prioridadSeleccionada === "todas" ||
            prioridadTarea === prioridadSeleccionada;

        tarea.style.display =
            coincideEstado && coincidePrioridad ? "" : "none";
    });
}

if (filtroEstado && filtroPrioridad) {
    filtroEstado.addEventListener("change", filtrarTareas);
    filtroPrioridad.addEventListener("change", filtrarTareas);
}
