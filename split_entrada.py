from pathlib import Path
import shutil

NUM_MAPPERS = 4
INPUT_FILE = Path("entrada.txt")
OUTPUT_DIR = Path("splits")


def main() -> None:
    if not INPUT_FILE.exists():
        raise FileNotFoundError(f"No existe el archivo {INPUT_FILE}")

    lines = [line for line in INPUT_FILE.read_text(encoding="utf-8").splitlines() if line.strip()]
    if not lines:
        raise ValueError("entrada.txt está vacío")

    shutil.rmtree(OUTPUT_DIR, ignore_errors=True)
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    # Reparto equilibrado por turnos: línea 1 al mapper 1, línea 2 al mapper 2, etc.
    chunks: list[list[str]] = [[] for _ in range(NUM_MAPPERS)]
    for index, line in enumerate(lines):
        chunks[index % NUM_MAPPERS].append(line)

    for index, chunk in enumerate(chunks):
        output_file = OUTPUT_DIR / f"part_{index:02d}.txt"
        output_file.write_text("\n".join(chunk) + "\n", encoding="utf-8")
        print(f"{output_file}: {len(chunk)} registros")

    print(f"Entrada dividida correctamente entre {NUM_MAPPERS} mappers.")


if __name__ == "__main__":
    main()
