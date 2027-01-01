# FallingDyno — Project Status

## Origine del progetto

FallingDyno nasce riutilizzando l'infrastruttura tecnica di **DynoSchool** (logger diagnostico, audio procedurale `numpy`→`pygame.sndarray`, sistema particellare, state machine `splash → game`, convenzioni di test con `unittest`) applicata a un gameplay completamente diverso: un clone di Tetris a giocatore singolo con sagome di dinosauro sui blocchi.

## Cosa è stato costruito

### Entry point
- `main.py` — loop di gioco pygame, state machine (`splash` ↔ `game`), rilevamento joystick, traduzione eventi tastiera/joypad in azioni del motore, overlay di pausa e game over, salvataggio del record.

### `utils/`
| File | Scopo |
|------|-------|
| `config.py` | Costanti: dimensioni griglia (`COLS=10`, `ROWS=20`), palette colori, curva di gravità per livello, tabella punteggi, dati delle 7 specie di dinosauro (`SPECIES`) |
| `logger.py` | `setup_logger()` — logging su console e `fallingdyno.log`, intercettazione crash (adattato 1:1 da DynoSchool) |
| `sound_manager.py` | Effetti sonori procedurali (move, rotate, hard drop, line clear, tetris, level up, game over, ecc.) e 4 "band" musicali che aumentano di tempo col livello |
| `effects.py` | `Particle` + `ParticleSystem` — riutilizzato invariato da DynoSchool per il burst alla cancellazione righe |
| `scores.py` | Persistenza locale del record in `highscores.json` |

### `game/`
| File | Scopo |
|------|-------|
| `pieces.py` | Tabella delle forme/rotazioni dei 7 tetramini (I,O,T,S,Z,J,L), randomizzatore `SevenBag`, `spawn_piece()`, e le funzioni di disegno delle sagome di dinosauro (`draw_dino_block`) |
| `board.py` | `Board` — griglia logica, `is_valid_position`, `lock_piece`, `full_rows`, `clear_rows`, `is_game_over`, `hard_drop_distance` |
| `tetris_game.py` | `TetrisGame` — motore principale: gravità dipendente dal livello, DAS (delayed auto-shift) per il movimento laterale, rotazione con kick semplificati, lock delay, hold, punteggio, avanzamento di livello, animazione di cancellazione righe |
| `renderer.py` | Disegno della plancia: griglia, blocchi bloccati, pezzo corrente, ghost piece, flash di cancellazione riga, anteprime mini-pezzo |
| `ui.py` | Pannelli laterali: punteggio/record/livello/righe, riserva (hold), prossimi pezzi, comandi; sfondo sfumato pre-renderizzato |
| `states/splash.py` | Schermata iniziale animata con dinosauri che cadono, titolo pulsante, record e comandi |

### `tests/`
| File | Copertura |
|------|-----------|
| `test_pieces.py` | Forme/rotazioni dei 7 pezzi, posizionamento di spawn, equità del randomizzatore 7-bag |
| `test_board.py` | Collisioni, blocco dei pezzi, rilevamento/cancellazione righe complete, game over |
| `test_tetris_game.py` | Movimento con DAS, rotazione, ghost piece, hold, hard drop, punteggio, cancellazione righe end-to-end, game over |
| `test_logger_and_stability.py` | Logging su file, persistenza del record, rendering di plancia/UI/splash/sagome senza eccezioni, 600 tick di simulazione senza crash |

## Meccaniche di gioco

- Griglia 10×20 con 2 righe nascoste di buffer sopra il campo visibile per lo spawn dei pezzi.
- Randomizzatore **7-bag**: ogni specie di dinosauro appare esattamente una volta ogni 7 pezzi.
- **Ghost piece**: anteprima trasparente del punto di atterraggio del pezzo corrente.
- **Lock delay** di 0.5s con reset limitato (max 15 reset) per consentire manovre senza spin infinito.
- **Punteggio**: tabella classica (singola/doppia/tripla/tetris = 100/300/500/800 × livello), +1 punto per cella in soft drop, +2 per cella in hard drop.
- **Livello**: aumenta ogni 10 righe cancellate; la gravità accelera e la musica passa a una "band" più intensa (`default` → `brisk` → `intense` → `frenzy`).
- **Record**: salvato in `highscores.json` solo se il punteggio supera il precedente migliore.

## Verifica effettuata

- Suite di test automatici: 29 test, tutti superati (`python3 -m unittest discover tests`).
- Esecuzione reale su display con gamepad collegato: partita completa con cancellazione di più righe, game over, salvataggio del nuovo record e riavvio tramite pulsante del joypad, chiusura pulita — nessun errore o crash osservato.
- Ottimizzazione delle prestazioni di rendering: gli sfondi sfumati e l'overlay di pausa/game over sono ora pre-renderizzati una sola volta e riusati ad ogni frame (in precedenza venivano ridisegnati pixel-per-pixel, con un impatto rilevante sul frame rate).

## Possibili sviluppi futuri

- [ ] Sprite grafici al posto delle sagome vettoriali (cartella `images/` già predisposta).
- [ ] Modalità a due giocatori in split-screen.
- [ ] Classifica con più punteggi salvati (invece del solo record assoluto).
- [ ] Modalità "sfida a tempo" o "sprint 40 righe".
- [ ] Vibrazione del joypad su tetris/game over (il DynoSchool `rumble` pattern è già un riferimento pronto da riusare).

## Esecuzione

```bash
pip3 install -r requirements.txt
./run.sh
# oppure
python3 main.py
```
