"""Validated, atomic local record; adapted from fishGame's save transactions."""

import json
import logging
import os
from pathlib import Path
import tempfile
import time


class SaveError(Exception):
    pass


def load_record(path):
    try:
        with Path(path).open(encoding="utf-8") as source:
            data = json.load(source)
        if (not isinstance(data, dict) or set(data) != {"version", "high_score"}
                or type(data["version"]) is not int or data["version"] != 1
                or type(data["high_score"]) is not int or data["high_score"] < 0):
            raise ValueError("Record non valido")
        return data["high_score"]
    except FileNotFoundError:
        return 0
    except (OSError, ValueError) as exc:
        raise SaveError(f"Record non leggibile: {exc}") from exc


def save_record(score, path):
    if type(score) is not int or score < 0:
        raise ValueError("Record non valido")
    path = Path(path)
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=path.parent,
                                         prefix=f".{path.name}.", suffix=".tmp",
                                         delete=False) as output:
            temporary = Path(output.name)
            json.dump({"version": 1, "high_score": score}, output)
            output.write("\n")
            output.flush()
            os.fsync(output.fileno())
        os.replace(temporary, path)
    except OSError as exc:
        raise SaveError(f"Record non salvato: {exc}") from exc
    finally:
        if temporary is not None:
            try:
                temporary.unlink(missing_ok=True)
            except OSError as exc:
                logging.getLogger("Acquarium").warning("Pulizia salvataggio fallita: %s", exc)


def reset_record(path):
    path = Path(path)
    try:
        if path.exists():
            if not path.is_file():
                raise SaveError("Il percorso del record non e' un file. Usa --save con un file JSON.")
            backup = path.with_name(f"{path.stem}.corrupt-{time.time_ns()}.json")
            path.rename(backup)
            logging.getLogger("Acquarium").warning("Record precedente conservato in %s", backup)
        save_record(0, path)
    except OSError as exc:
        raise SaveError(f"Ripristino del record fallito: {exc}") from exc
