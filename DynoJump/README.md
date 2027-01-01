# DynoJump 🦖🕹️

Il gioco parte a schermo intero, adattandosi al monitor senza alterare le proporzioni. `F11` passa alla finestra e viceversa.

**DynoJump** è un platformer educativo a scorrimento laterale in Python/Pygame: corri, salta tra le piattaforme, schiaccia i nemici e raccogli le **lettere della parola in ordine** prima di raggiungere la bandierina. Riutilizza l'infrastruttura tecnica nata per [DynoSchool](../DynoSchool) e condivisa con [FallingDyno](../FallingDyno), [DynoRush](../DynoRush), [DynoArena](../DynoArena), [DinoSnack](../DinoSnack) e [DynoBreak](../DynoBreak) (logging, audio procedurale, sistema particellare, record persistente, supporto joypad con hot-swap).

---

## 🌟 Caratteristiche principali

- **Platformer con le parole**: le lettere di una parola italiana (oltre 60 parole semplici per bambini) sono distribuite nel livello **da sinistra a destra nell'ordine giusto**. Solo la lettera corrente (dorata e pulsante) può essere raccolta: correndo verso la meta si compone naturalmente la parola. Completarla vale un bonus extra.
- **Fisica curata**: salto a altezza variabile (rilascia il tasto per un salto corto), *coyote time* e *jump buffer* per un controllo preciso e indulgente — pensato per i più piccoli.
- **Livelli generati proceduralmente**: terreno con buche, piattaforme fluttuanti (si attraversano dal basso, si atterra dall'alto), nemici che pattugliano, checkpoint e bandierina finale. Ogni livello è più lungo e con nemici più veloci.
- **Nemici schiacciabili**: salta loro sopra per eliminarli (+25 punti e rimbalzo); il contatto laterale costa una vita. Dopo un colpo, 2 secondi di invulnerabilità lampeggiante.
- **Checkpoint**: bandierine intermedie ogni ~900 px; cadere in una buca o essere colpiti fa ripartire dall'ultimo checkpoint attivato.
- **Audio procedurale**: salto (whoosh), atterraggio, schiacciata, lettera, fanfare e musica chiptune che accelera col livello — tutto generato con `numpy`, nessun file esterno.
- **Effetti particellari**: polvere all'atterraggio, scintille dorate su lettere e checkpoint.
- **Record locale persistente** in `highscores.json`, barra di avanzamento verso la meta nell'HUD.
- **Supporto tastiera + joypad** con riconnessione a caldo.

---

## 🚀 Installazione ed esecuzione

### Requisiti
- Python 3.8 o superiore
- Pygame (`pygame>=2.1.0`)
- NumPy

### Avvio rapido
```bash
./run.sh
```

### Avvio manuale
```bash
pip3 install -r requirements.txt
python3 main.py
```

---

## 🎮 Comandi

| Azione | Tastiera | Joypad |
|--------|----------|--------|
| Corri | Frecce `◀` `▶` o `A`/`D` | D-Pad o levetta sinistra |
| Salta (tieni premuto per saltare più in alto) | `SPAZIO` / `W` / `▲` | Pulsante A (0) |
| Inizia / ricomincia | `INVIO` / `SPAZIO` | Pulsante A |
| Pausa | `P` | — |
| Schermo intero | `F11` | — |
| Esci / torna al menu | `ESC` | — |

---

## 🧪 Test

```bash
./run_tests.sh
```

I test coprono la logica pura (`game/platformer_game.py`, senza dipendenze grafiche): fisica (gravità, salto, coyote time, niente doppio salto), collisioni con piattaforme solide e one-way, raccolta lettere solo in ordine, completamento parola, stomp e contatto laterale con i nemici, checkpoint, buche, goal e avanzamento livello, camera, e verifica che lettere e checkpoint non finiscano mai sopra una buca (10 seed diversi).

---

## 📁 Struttura del progetto

```
DynoJump/
├── main.py                  # entry point, state machine, input tastiera/joypad
├── game/
│   ├── platformer_game.py   # logica pura (nessun import pygame → testabile)
│   ├── renderer.py          # cielo, terreno, dino, nemici, lettere, HUD
│   ├── words.py             # database parole italiane
│   └── states/splash.py     # schermata iniziale animata
├── utils/
│   ├── config.py            # costanti fisica/difficoltà, palette
│   ├── logger.py            # logging con rotazione file
│   ├── sound_manager.py     # audio e musica procedurali (numpy)
│   ├── effects.py           # sistema particellare
│   └── scores.py            # record persistente (JSON)
└── tests/                   # test unittest della logica
```
