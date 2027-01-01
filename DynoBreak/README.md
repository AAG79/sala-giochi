# DynoBreak 🦖🧱

Il gioco parte a schermo intero, adattandosi al monitor senza alterare le proporzioni. `F11` passa alla finestra e viceversa.

**DynoBreak** è un breakout educativo in Python/Pygame: i mattoncini dorati portano le **lettere di una parola italiana** e solo quello con la **lettera giusta** (la prossima della parola) si rompe — gli altri rimbalzano la palla con una piccola penalità. Giocabile **in singolo o in co-op a 2 giocatori**. Riutilizza l'infrastruttura tecnica nata per [DynoSchool](../DynoSchool) e condivisa con [FallingDyno](../FallingDyno), [DynoRush](../DynoRush), [DynoArena](../DynoArena) e [DinoSnack](../DinoSnack) (logging, audio procedurale, sistema particellare, record persistente, supporto joypad multiplo con hot-swap).

---

## 🌟 Caratteristiche principali

- **Breakout con le parole**: ogni livello nasconde le lettere di una parola italiana (oltre 60 parole semplici per bambini) tra i mattoncini. Il mattoncino con la **lettera corrente pulsa in oro**: colpiscilo per avanzare nella parola. Completata la parola, il livello finisce con bonus e si passa a una parola nuova più veloce.
- **Co-op 2 giocatori**: due racchette-dinosauro (verde e blu), ciascuna confinata nella propria metà campo; in singolo la racchetta è più larga e risponde sia a WASD sia alle frecce.
- **Rimbalzo "a mira"**: l'angolo di rimbalzo sulla racchetta dipende da dove colpisci — colpisci coi bordi per angolare il tiro verso la lettera giusta.
- **Power-up** che cadono dai mattoncini distrutti:
  - 🟢 **W — Larga**: racchette allargate per 12 secondi
  - 🟡 **M — Multi**: fino a 3 palle in gioco contemporaneamente
  - 🔵 **S — Lenta**: palla rallentata per 10 secondi
  - 🔴 **+1 — Vita**: una vita extra (raro, max 5)
- **Vite condivise** (3): palla persa = vita persa e rilancio dalla racchetta; con più palle in gioco, perderne una non costa nulla.
- **Difficoltà crescente**: la velocità della palla aumenta a ogni livello; la musica procedurale accelera di pari passo.
- **Audio e grafica procedurali**: nessun asset esterno; effetti particellari su mattoncini rotti, lettere e power-up.
- **Record locale persistente** in `highscores.json`.
- **Supporto tastiera + 2 joypad** con riconnessione a caldo.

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
| P1: muovi racchetta | `A`/`D` (o frecce in singolo) | Joypad 1: levetta o D-Pad |
| P2: muovi racchetta | Frecce `◀` `▶` | Joypad 2: levetta o D-Pad |
| Lancia la palla | `SPAZIO` / `INVIO` | Pulsante A (0) |
| 1/2 giocatori | `1` / `2` | A (1P) / B (2P) |
| Pausa | `P` | — |
| Ricomincia dopo Game Over | `INVIO` / `SPAZIO` | Qualsiasi pulsante |
| Schermo intero | `F11` | — |
| Esci / torna al menu | `ESC` | — |

---

## 🧪 Test

```bash
./run_tests.sh
```

I test coprono la logica pura (`game/breakout_game.py`, senza dipendenze grafiche): movimento e confini delle racchette, lancio e rimbalzi della palla, mattoncini normali/lettera giusta/lettera sbagliata, completamento parola e avanzamento livello, vite e game over, tutti i power-up.

---

## 📁 Struttura del progetto

```
DynoBreak/
├── main.py                # entry point, state machine, input tastiera/joypad
├── game/
│   ├── breakout_game.py   # logica pura (nessun import pygame → testabile)
│   ├── renderer.py        # disegno di mattoncini, racchette-dino, palle, HUD
│   ├── words.py           # database parole italiane
│   └── states/splash.py   # schermata iniziale animata con scelta giocatori
├── utils/
│   ├── config.py          # costanti, difficoltà, palette
│   ├── logger.py          # logging con rotazione file
│   ├── sound_manager.py   # audio e musica procedurali (numpy)
│   ├── effects.py         # sistema particellare
│   └── scores.py          # record persistente (JSON)
└── tests/                 # test unittest della logica
```
