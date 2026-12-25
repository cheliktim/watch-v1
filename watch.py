from pathlib import Path
from datetime import datetime
import json
import sys

BASE = Path(__file__).resolve().parent
REPORT = BASE / "Отчёт.txt"
STATE = BASE / "state.json"

def main(folder):
    path = BASE / folder
    def write(message):
        with REPORT.open("a", encoding="utf-8") as out:
            print(datetime.now().strftime("%d.%m.%Y %H:%M"),
                  f"— папка «{path.name}»", file=out)
            print(message + "\n", file=out)

    try:
        if not path.is_dir():
            write("Папка не найдена. Проверьте её название.")
            return 3
        now = {p.name for p in path.iterdir()
               if p.is_file() and not p.name.startswith(".")}
        if STATE.exists():
            before = set(json.loads(STATE.read_text(encoding="utf-8")))
            rows = []
            for label, names in [("Появились", now-before), ("Исчезли", before-now)]:
                if names:
                    rows.append(label + ": " + ", ".join(sorted(names)))
            write("\n".join(rows) or "Ничего не изменилось.")
        else:
            write(f"Первая проверка. Файлов в папке: {len(now)}.")
        STATE.write_text(json.dumps(sorted(now), ensure_ascii=False), encoding="utf-8")
        return 0
    except (OSError, ValueError, TypeError):
        print("Проверьте доступ к файлам и содержимое state.json.", file=sys.stderr)
        return 1

if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Укажите одну папку.", file=sys.stderr)
        sys.exit(2)
    sys.exit(main(sys.argv[1]))
