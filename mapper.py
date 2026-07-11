from __future__ import annotations

import csv
import re
import sys
from datetime import datetime, time
from pathlib import Path

HORA_INICIO = time(8, 0, 0)
HORA_FIN = time(18, 0, 0)
PATRON = re.compile(
    r"^(?P<fecha>\d{4}-\d{2}-\d{2})\s+"
    r"(?P<hora>\d{2}:\d{2}:\d{2})\s+"
    r"usuario:(?P<usuario>[A-Za-zÁÉÍÓÚáéíóúÑñ0-9_.-]+)$"
)


def clasificar_franja(hora: time) -> str:
    return "madrugada" if hora < HORA_INICIO else "noche"


def procesar_archivo(input_file: Path) -> tuple[int, int]:
    output_file = input_file.with_suffix(".out")
    error_file = input_file.with_suffix(".err")
    detectados = 0
    errores = 0

    with input_file.open("r", encoding="utf-8") as source, \
            output_file.open("w", encoding="utf-8", newline="") as output, \
            error_file.open("w", encoding="utf-8") as errors:
        writer = csv.writer(output)

        for numero_linea, raw_line in enumerate(source, start=1):
            line = raw_line.strip()
            if not line:
                continue

            match = PATRON.fullmatch(line)
            if not match:
                errors.write(f"Línea {numero_linea}: formato inválido -> {line}\n")
                errores += 1
                continue

            fecha_str = match.group("fecha")
            hora_str = match.group("hora")
            usuario = match.group("usuario")

            try:
                datetime.strptime(fecha_str, "%Y-%m-%d")
                hora_obj = datetime.strptime(hora_str, "%H:%M:%S").time()
            except ValueError as exc:
                errors.write(f"Línea {numero_linea}: dato inválido ({exc}) -> {line}\n")
                errores += 1
                continue

            # 08:00:00 y 18:00:00 se consideran dentro del horario laboral.
            if hora_obj < HORA_INICIO or hora_obj > HORA_FIN:
                writer.writerow([usuario, fecha_str, hora_str, clasificar_franja(hora_obj)])
                detectados += 1

    print(
        f"{input_file.name}: {detectados} accesos fuera de horario; "
        f"{errores} registros inválidos."
    )
    return detectados, errores


def main() -> None:
    if len(sys.argv) != 2:
        raise SystemExit("Uso: python mapper.py splits/part_00.txt")

    input_file = Path(sys.argv[1])
    if not input_file.exists():
        raise FileNotFoundError(f"No existe {input_file}")

    procesar_archivo(input_file)


if __name__ == "__main__":
    main()
