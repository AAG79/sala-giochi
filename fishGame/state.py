"""Serializable global state and atomic, explicit-error persistence."""

from dataclasses import dataclass, field, replace
import json
import logging
import os
from pathlib import Path
import tempfile


@dataclass(frozen=True)
class Item:
    key: str
    name: str
    category: str
    price: int
    beauty: int
    limit: int


CATALOG = (
    Item("sunfish", "Pesce Sole", "fish", 60, 5, 4),
    Item("bluefish", "Pesce Zaffiro", "fish", 100, 9, 4),
    Item("pinkfish", "Pesce Corallo", "fish", 150, 15, 4),
    Item("plant", "Alga danzante", "decorations", 45, 4, 3),
    Item("coral", "Corallo ramificato", "decorations", 90, 10, 3),
    Item("castle", "Castello di sabbia", "decorations", 180, 22, 3),
    Item("starfish", "Stella marina", "fish", 80, 7, 4),
    Item("crab", "Granchio", "fish", 120, 11, 4),
    Item("octopus", "Polpo", "fish", 200, 20, 4),
    Item("jellyfish", "Medusa", "fish", 170, 17, 4),
)
ITEMS = {item.key: item for item in CATALOG}


class SaveError(Exception):
    pass


@dataclass
class GameState:
    coins: int = 0
    current_level: int = 1
    owned: dict[str, list[str]] = field(
        default_factory=lambda: {"fish": ["sunfish"], "decorations": []})
    version: int = 1

    @property
    def beauty(self) -> int:
        return sum(ITEMS[key].beauty for keys in self.owned.values() for key in keys)

    def to_dict(self):
        return {
            "version": self.version, "coins": self.coins,
            "current_level": self.current_level,
            "owned": {category: list(keys) for category, keys in self.owned.items()},
        }

    @classmethod
    def from_dict(cls, data):
        if not isinstance(data, dict) or set(data) != {"version", "coins", "current_level", "owned"}:
            raise ValueError("Struttura del salvataggio non riconosciuta")
        if type(data["version"]) is not int or data["version"] != 1:
            raise ValueError("Versione del salvataggio non supportata")
        for key, minimum in (("coins", 0), ("current_level", 1)):
            if type(data[key]) is not int or data[key] < minimum:
                raise ValueError(f"Valore non valido: {key}")
        owned = data["owned"]
        if not isinstance(owned, dict) or set(owned) != {"fish", "decorations"}:
            raise ValueError("Inventario non valido")
        for category, keys in owned.items():
            maximum = sum(item.limit for item in CATALOG if item.category == category)
            if not isinstance(keys, list) or len(keys) > maximum:
                raise ValueError(f"Inventario non valido: {category}")
            for key in keys:
                if not isinstance(key, str) or key not in ITEMS or ITEMS[key].category != category:
                    raise ValueError("Oggetto sconosciuto o categoria errata")
                if keys.count(key) > ITEMS[key].limit:
                    raise ValueError("Troppi oggetti dello stesso tipo")
        return cls(data["coins"], data["current_level"],
                   {category: list(keys) for category, keys in owned.items()})

    def purchase(self, key: str):
        if key not in ITEMS:
            raise ValueError("Oggetto sconosciuto")
        item = ITEMS[key]
        if self.owned[item.category].count(key) >= item.limit:
            raise ValueError("Hai gia' raggiunto il limite per questo oggetto")
        if self.coins < item.price:
            raise ValueError(f"Servono ancora {item.price - self.coins} monete")
        owned = {category: list(keys) for category, keys in self.owned.items()}
        owned[item.category].append(key)
        return replace(self, coins=self.coins - item.price, owned=owned)

    def complete_level(self, number: int, moves_left: int):
        if (type(number) is not int or number != self.current_level
                or type(moves_left) is not int or moves_left < 0):
            raise ValueError("Livello gia' premiato o risultato non valido")
        reward = 80 + number * 10 + moves_left * 2
        return replace(self, coins=self.coins + reward, current_level=number + 1), reward


def load_state(path: Path) -> GameState:
    try:
        with path.open(encoding="utf-8") as source:
            return GameState.from_dict(json.load(source))
    except FileNotFoundError:
        return GameState()
    except (OSError, ValueError) as exc:
        raise SaveError(f"Salvataggio non leggibile: {exc}") from exc


def save_state(state: GameState, path: Path):
    data = state.to_dict()
    GameState.from_dict(data)
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(
                mode="w", encoding="utf-8", dir=path.parent,
                prefix=f".{path.name}.", suffix=".tmp", delete=False) as output:
            temporary = Path(output.name)
            json.dump(data, output, ensure_ascii=True, indent=2)
            output.write("\n")
            output.flush()
            os.fsync(output.fileno())
        os.replace(temporary, path)
    except OSError as exc:
        raise SaveError(f"Salvataggio fallito: {exc}") from exc
    finally:
        if temporary is not None:
            try:
                temporary.unlink(missing_ok=True)
            except OSError as exc:
                logging.getLogger("fishGame").warning(
                    "Impossibile rimuovere il salvataggio temporaneo %s: %s", temporary, exc)
