from __future__ import annotations

import csv
from collections import Counter, defaultdict
from pathlib import Path

SPLITS_DIR = Path("splits")
RESULT_FILE = Path("resultados_finales.txt")
CSV_FILE = Path("detalle_accesos.csv")
ERROR_FILE = Path("errores.log")


def cargar_resultados() -> tuple[dict[str, list[tuple[str, str, str]]], list[str]]:
    registros: dict[str, list[tuple[str, str, str]]] = defaultdict(list)
    errores: list[str] = []

    for output_file in sorted(SPLITS_DIR.glob("part_*.out")):
        with output_file.open("r", encoding="utf-8", newline="") as source:
            for usuario, fecha, hora, franja in csv.reader(source):
                registros[usuario].append((fecha, hora, franja))

    for error_file in sorted(SPLITS_DIR.glob("part_*.err")):
        contenido = error_file.read_text(encoding="utf-8").strip()
        if contenido:
            errores.append(f"[{error_file.name}]\n{contenido}")

    return registros, errores


def escribir_resultados(registros: dict[str, list[tuple[str, str, str]]]) -> None:
    conteos = {usuario: len(eventos) for usuario, eventos in registros.items()}
    franjas = Counter(
        franja
        for eventos in registros.values()
        for _, _, franja in eventos
    )
    total_global = sum(conteos.values())
    maximo = max(conteos.values(), default=0)
    lideres = sorted(usuario for usuario, total in conteos.items() if total == maximo)

    with RESULT_FILE.open("w", encoding="utf-8") as output:
        output.write("RESULTADOS FINALES - ACCESOS FUERA DEL HORARIO LABORAL\n")
        output.write("Horario permitido: 08:00:00 a 18:00:00\n\n")

        output.write("RESUMEN POR USUARIO\n")
        for usuario in sorted(conteos):
            output.write(f"{usuario} {conteos[usuario]}\n")

        output.write("\nRESUMEN GLOBAL\n")
        output.write(f"Total de accesos fuera de horario: {total_global}\n")
        output.write(f"Accesos de madrugada: {franjas['madrugada']}\n")
        output.write(f"Accesos de noche: {franjas['noche']}\n")
        output.write(
            "Usuario(s) con más accesos: "
            + (", ".join(lideres) + f" ({maximo})" if lideres else "sin datos")
            + "\n"
        )

        output.write("\nDETALLE CRONOLÓGICO\n")
        for usuario in sorted(registros):
            output.write(f"\n{usuario}:\n")
            for fecha, hora, franja in sorted(registros[usuario]):
                output.write(f"- {fecha} {hora} ({franja})\n")

    with CSV_FILE.open("w", encoding="utf-8", newline="") as csvfile:
        writer = csv.writer(csvfile)
        writer.writerow(["usuario", "fecha", "hora", "franja"])
        for usuario in sorted(registros):
            for fecha, hora, franja in sorted(registros[usuario]):
                writer.writerow([usuario, fecha, hora, franja])


def escribir_errores(errores: list[str]) -> None:
    if errores:
        ERROR_FILE.write_text("\n\n".join(errores) + "\n", encoding="utf-8")
    else:
        ERROR_FILE.write_text("No se detectaron registros inválidos.\n", encoding="utf-8")


def main() -> None:
    if not SPLITS_DIR.exists():
        raise FileNotFoundError("No existe la carpeta splits. Ejecute primero el preparador.")

    output_files = list(SPLITS_DIR.glob("part_*.out"))
    if len(output_files) != 4:
        raise RuntimeError(
            f"Se esperaban 4 salidas de mapper y se encontraron {len(output_files)}."
        )

    registros, errores = cargar_resultados()
    escribir_resultados(registros)
    escribir_errores(errores)

    print(RESULT_FILE.read_text(encoding="utf-8"))
    print(f"Archivos generados: {RESULT_FILE}, {CSV_FILE} y {ERROR_FILE}")


if __name__ == "__main__":
    main()
