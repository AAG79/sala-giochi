# DinoSnack 🦖🍎

Il gioco parte a schermo intero, adattandosi al monitor senza alterare le proporzioni. `F11` passa alla finestra e viceversa.

**DinoSnack** è un gioco educativo in stile Snake, scritto in Python con Pygame, in cui un piccolo dinosauro-serpente mangia le lettere **nell'ordine giusto**: dalla A alla Z oppure per comporre parole italiane. Riutilizza l'infrastruttura tecnica nata per [DynoSchool](../DynoSchool) e condivisa con [FallingDyno](../FallingDyno), [DynoRush](../DynoRush) e [DynoArena](../DynoArena) (logging, audio procedurale, sistema particellare, record persistente, supporto joypad con hot-swap).

---

## 🌟 Caratteristiche principali

- **Due modalità educative** selezionabili dallo splash screen (tasti `1`/`2`):
  - 🔤 **ALFABETO**: mangia le lettere in ordine dalla A alla Z; completato l'alfabeto si ricomincia con un bonus e velocità maggiore.
  - 📖 **PAROLE**: componi una parola italiana lettera per lettera (oltre 60 parole semplici per bambini: animali, natura, scuola, cibo, famiglia); ogni parola completata vale un bonus e ne arriva una nuova.
- **Lettera bersaglio dorata e pulsante**: sul campo c'è sempre **una sola lettera giusta** (dorata) circondata da **distrattori** azzurri. Mangiare un distrattore fa perdere punti e azzera la combo — ma non fa mai perdere una vita: il gioco resta adatto ai più piccoli.
- **Combo**: lettere corrette consecutive aumentano il punteggio (`+10`, `+12`, `+14`...).
- **Vite e respawn gentile**: muri, rocce e il proprio corpo costano una vita (3 in totale); il dinosauro rinasce al centro con 2 secondi di invulnerabilità lampeggiante.
- **Difficoltà crescente**: la velocità aumenta a ogni lettera mangiata; dal livello 2 compaiono **rocce** come ostacoli (sempre lontane dal punto di rinascita).
- **Audio procedurale**: effetti (munch, errore, fanfare) e musica chiptune generati con `numpy` — nessun file audio esterno; la musica accelera col livello.
- **Effetti particellari**: esplosione dorata a ogni lettera corretta (riuso diretto del `ParticleSystem`).
- **Record locale persistente** in `highscores.json`, mostrato in splash screen e HUD.
- **Supporto tastiera + joypad** (D-Pad/levetta per la direzione, pulsanti per scegliere la modalità e ricominciare), con riconnessione a caldo del controller.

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
| Cambia direzione | Frecce o WASD | D-Pad o levetta sinistra |
| Scegli modalità Alfabeto | `1` | Pulsante A (0) |
| Scegli modalità Parole | `2` | Pulsante B (1) |
| Pausa | `P` | — |
| Ricomincia dopo Game Over | `INVIO` / `SPAZIO` | Qualsiasi pulsante |
| Schermo intero | `F11` | — |
| Esci / torna al menu | `ESC` | — |

---

## 🧪 Test

```bash
./run_tests.sh
```

I test coprono la logica di gioco pura (`game/snake_game.py`, senza dipendenze grafiche): movimento, crescita, punteggi, penalità, collisioni con muri/corpo/rocce, vite e respawn, completamento di alfabeto e parole, livelli e spawn sicuro delle lettere.

---

## 📁 Struttura del progetto

```
DinoSnack/
├── main.py               # entry point, state machine, input tastiera/joypad
├── game/
│   ├── snake_game.py     # logica pura (nessun import pygame → testabile)
│   ├── renderer.py       # disegno di campo, dinosauro, lettere, HUD
│   ├── words.py          # database parole italiane
│   └── states/splash.py  # schermata iniziale animata con scelta modalità
├── utils/
│   ├── config.py         # costanti, difficoltà, palette
│   ├── logger.py         # logging con rotazione file
│   ├── sound_manager.py  # audio e musica procedurali (numpy)
│   ├── effects.py        # sistema particellare
│   └── scores.py         # record persistente (JSON)
└── tests/                # test unittest della logica
```
