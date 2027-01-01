# DynoRush — Project Status

## Origine del progetto

DynoRush completa la "trilogia Dyno" riutilizzando ancora una volta l'infrastruttura tecnica condivisa (logger diagnostico, audio procedurale `numpy`→`pygame.sndarray`, sistema particellare, persistenza del record in JSON, convenzioni di test con `unittest`) applicata questa volta a un endless runner con la struttura del celebre "gioco del dinosauro offline" di Google Chrome: corsa automatica, salto/accucciata, punteggio a distanza, velocità crescente e ciclo giorno/notte. Il personaggio e gli ostacoli sono disegnati con arte vettoriale originale (coordinate frazionarie, la stessa tecnica usata per le sagome dei blocchi in [FallingDyno](../FallingDyno)), non asset copiati.

## Cosa è stato costruito

### Entry point
- `main.py` — loop di gioco pygame, rilevamento hot-plug del joypad, traduzione input tastiera/joypad in azioni (salta/accucciati/scatta/pausa), overlay di stato.

### `utils/`
| File | Scopo |
|------|-------|
| `config.py` | Costanti: fisica (gravità, velocità di salto), curva di velocità/punteggio, bande di volo dei pterodattili, palette giorno/notte |
| `logger.py` | Logging diagnostico su console e `dynorush.log`, adattato da DynoSchool/FallingDyno |
| `sound_manager.py` | Effetti sonori procedurali essenziali (salto, punto, traguardo, scontro) + un soffio di vento ambientale a basso volume |
| `effects.py` | `Particle` + `ParticleSystem` — riutilizzato invariato per polvere sotto i piedi ed esplosione da scontro |
| `scores.py` | Persistenza locale del record in `dynorush_highscore.json` |

### `game/`
| File | Scopo |
|------|-------|
| `art_utils.py` | Helper condivisi per disegnare forme con coordinate frazionarie (0..1) mappate su un rettangolo — la stessa tecnica di `pieces.py` in FallingDyno |
| `dino_art.py` | Sagoma vettoriale del "Velocirex": pose di corsa (con ciclo zampe), salto, accucciata e game-over (occhi a X) |
| `player.py` | `Runner` — fisica di salto/gravità/accucciata, hitbox ridotta per collisioni più indulgenti, animazione delle zampe |
| `obstacles.py` | `Cactus` (varianti singolo/doppio/cluster), `Pterodactyl` (due bande di volo: una richiede il salto, l'altra l'accucciata) e `ObstacleSpawner` che dosa la difficoltà |
| `world.py` | Sfondo giorno/notte con sfumatura **pre-renderizzata una sola volta** (lezione di performance imparata da FallingDyno), nuvole in parallasse, stelle/luna notturne, terreno scorrevole |
| `dino_runner.py` | `DynoRushGame` — motore principale: stati `ready`/`running`/`game_over`, punteggio a distanza, curva di velocità, inversione giorno/notte, rilevamento collisioni |
| `renderer.py` | Composizione della scena completa (mondo + ostacoli + giocatore + HUD/overlay) |
| `ui.py` | HUD punteggio/record in stile "HI 00000 00000", overlay pronto/pausa/game over |

### `tests/`
| File | Copertura |
|------|-----------|
| `test_player.py` | Fisica di salto/gravità, atterraggio, accucciata (altezza hitbox), caduta più rapida da accucciato, stato "morto" |
| `test_obstacles.py` | Dimensioni/movimento/uscita schermo dei cactus, bande di volo dei pterodattili, generatore (timing, sblocco pterodattili, rimozione fuori schermo) |
| `test_dino_runner.py` | Stati di gioco, avvio da "pronto", punteggio crescente, curva di velocità, inversione giorno/notte, collisioni, salto che evita l'ostacolo, riavvio dopo game over |
| `test_logger_and_stability.py` | Logging su file, persistenza del record, rendering di scena/overlay senza eccezioni, 1800 tick di simulazione continua senza crash |
| `test_joystick.py` | Collegamento, disconnessione e ripristino dello stato del joypad durante la partita |

## Meccaniche di gioco

- Corsa automatica: il personaggio resta fisso in orizzontale, il mondo scorre verso sinistra a velocità crescente con il punteggio (fino a un tetto massimo).
- Avvio facile: velocità iniziale ridotta, primi 6 secondi senza generazione di ostacoli, poi accelerazione lineare legata al punteggio.
- Meteoriti: l'indicatore a terra dà 2,5 secondi di preavviso prima dell'impatto.
- **Salto**: un solo salto per volta (niente doppio salto), fisica a gravità costante.
- **Accucciata**: riduce l'altezza della sagoma/hitbox; se usata in aria aumenta la velocità di caduta (fast-fall), replicando il comportamento del gioco originale.
- **Ostacoli**: cactus a terra (da saltare) e pterodattili su due altezze — banda "salto" vicino al suolo, banda "accucciata" all'altezza del petto — sbloccati solo oltre una soglia di punteggio.
- **Punteggio**: cresce nel tempo proporzionalmente alla velocità corrente (più veloce = più punti al secondo), con un breve suono ogni 100 punti.
- **Ciclo giorno/notte**: si inverte ogni 700 punti, con sfondo, terreno e colori del testo che cambiano tema.
- **Record**: salvato automaticamente al game over se supera il precedente migliore.

## Verifica effettuata

- Suite di test automatici: 33 test, tutti superati (`python3 -m unittest discover -s tests`).
- Benchmark di rendering headless: ~2.25 ms/frame in media (ben entro il budget di 16.6 ms per 60 FPS), grazie alla sfumatura di sfondo pre-renderizzata fin dall'inizio (lezione appresa durante lo sviluppo di FallingDyno).
- Esecuzione reale su display con gamepad collegato: sessione di gioco autentica con punteggio salito progressivamente da 46 a oltre 530 punti (superando la soglia di sblocco dei pterodattili), record aggiornato correttamente ad ogni game over, riavvii multipli e chiusura pulita — nessun errore o crash osservato.

## Possibili sviluppi futuri

- [ ] Power-up occasionali (scudo, rallentamento, doppio salto temporaneo).
- [ ] Modalità a due giocatori in split-screen verticale.
- [ ] Classifica con più punteggi salvati, non solo il record assoluto.
- [ ] Varianti di terreno (es. tratti con meno gravità, piattaforme sopraelevate).
- [ ] Vibrazione del joypad allo scontro (pattern già pronto da DynoSchool `rumble`).

## Esecuzione

```bash
pip3 install -r requirements.txt
./run.sh
# oppure
python3 main.py
```
