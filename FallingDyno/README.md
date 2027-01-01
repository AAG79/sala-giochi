# FallingDyno 🦖🧩

Il gioco parte a schermo intero, adattandosi al monitor senza alterare le proporzioni. `F11` passa alla finestra e viceversa.

**FallingDyno** è un puzzle game in stile Tetris, scritto in Python con Pygame, dove ogni blocco che cade porta la sagoma di una specie di dinosauro diversa. Riutilizza l'infrastruttura tecnica nata per [DynoSchool](../DynoSchool) (logging, audio procedurale, sistema particellare, state machine) applicandola a un gameplay arcade classico a singolo giocatore.

---

## 🌟 Caratteristiche principali

- **Gameplay Tetris classico**: 7 tetramini, randomizzatore "7-bag", ghost piece, hold (riserva), next queue con 3 pezzi in anteprima, lock delay, gravità crescente per livello.
- **7 specie di dinosauro**, una per tipo di blocco, ciascuna con una sagoma disegnata proceduralmente (nessun asset grafico esterno):
  - 🟦 **I** → Diplodoco (collo lungo)
  - 🟨 **O** → Triceratopo (tre corna)
  - 🟪 **T** → Tirannosauro (mascella coi denti)
  - 🟩 **S** → Velociraptor (artiglio a falce)
  - 🟥 **Z** → Pterodattilo (ali triangolari)
  - 🟦 **J** → Stegosauro (piastre dorsali)
  - 🟧 **L** → Anchilosauro (corazza e coda a mazza)
- **Audio procedurale**: effetti sonori e musica chiptune generati con `numpy` (nessun file audio esterno), con colonna sonora che accelera al salire del livello.
- **Effetti particellari** alla cancellazione delle righe (riutilizzo diretto del `ParticleSystem` di DynoSchool).
- **Classifica locale**: il record viene salvato in `highscores.json` e mostrato in splash screen e durante il game over.
- **Supporto tastiera + joypad** (singolo controller, D-Pad/levetta + pulsanti per ruotare, hard drop e riserva).
- **Schermata iniziale animata** con dinosauri che cadono in sottofondo e titolo pulsante.

---

## 🚀 Installazione ed esecuzione

### Requisiti
- Python 3.8 o superiore
- Pygame (`pygame>=2.1.0`)
- NumPy

### Avvio rapido

```bash
cd FallingDyno

# Installa le dipendenze
pip3 install -r requirements.txt

# Avvia il gioco
./run.sh
# oppure
python3 main.py
```

---

## 🎮 Comandi

| Azione | Tastiera | Joypad |
|--------|----------|--------|
| Muovi sinistra/destra | `←` `→` (o `A` `D`) | D-Pad / Levetta sinistra |
| Caduta lenta (soft drop) | `↓` (o `S`) | D-Pad giù / Levetta giù |
| Ruota | `↑` `W` `X` | Pulsante 1 (es. B) |
| Ruota (senso opposto) | `Z` | Pulsante 2 (es. X) |
| Caduta rapida (hard drop) | `SPAZIO` | Pulsante 0 (es. A) |
| Riserva (hold) | `C` / `SHIFT` | Pulsante 3 (es. Y) |
| Pausa | `P` | Start/Select |

### Scorciatoie di sistema
- **`F11`**: schermo intero
- **`ESC`**: torna alla schermata iniziale / esci dal gioco
- **`INVIO` / `SPAZIO`**: avvia partita dalla splash screen o ricomincia dopo il game over

---

## 🧪 Test

```bash
python3 -m unittest discover tests
```

La suite copre: forme e rotazioni dei tetramini, randomizzatore 7-bag, collisioni e cancellazione righe della griglia, motore di gioco (movimento, rotazione con kick, hold, hard drop, punteggio, line clear, game over), persistenza del record e stabilità del rendering.

---

## 📂 Struttura del progetto

```
FallingDyno/
├── main.py                  # Entry point, state machine (splash/gioco), input tastiera+joypad
├── run.sh                   # Script di avvio
├── requirements.txt         # Dipendenze
├── STATUS.md                # Architettura e stato dettagliato del progetto
├── utils/
│   ├── config.py            # Costanti: griglia, colori, specie di dinosauro, curva di difficoltà
│   ├── logger.py             # Logging diagnostico su file e console
│   ├── sound_manager.py      # Effetti sonori e musica procedurali (numpy)
│   ├── effects.py            # Sistema particellare (burst alla cancellazione righe)
│   └── scores.py             # Persistenza locale del record (highscores.json)
├── game/
│   ├── pieces.py              # Forme dei 7 tetramini + sagome dei dinosauri
│   ├── board.py                # Griglia di gioco: collisioni, lock, cancellazione righe
│   ├── tetris_game.py          # Motore principale: gravità, input, punteggio, livelli
│   ├── renderer.py             # Disegno della plancia, pezzo corrente, ghost piece
│   ├── ui.py                   # Pannelli laterali: punteggio, next/hold, comandi
│   └── states/
│       └── splash.py           # Schermata iniziale animata
└── tests/                      # Suite di test automatici (unittest)
```

---

## 📄 Licenza

Progetto open-source distribuito con licenza MIT.
