# DynoArena 🦖⚔️

Il gioco parte a schermo intero, adattandosi al monitor senza alterare le proporzioni. `F11` passa alla finestra e viceversa.

**DynoArena** è un beat 'em up con dinosauri in stile *Golden Axe*, giocabile **in singolo o in co-op a 2 giocatori**, scritto in Python con Pygame. Riutilizza l'infrastruttura tecnica nata per [DynoSchool](../DynoSchool) e condivisa con [FallingDyno](../FallingDyno) e [DynoRush](../DynoRush) (logging, audio procedurale, sistema particellare, persistenza punteggio, supporto doppio joypad con hot-swap).

> **Stato: post-MVP.** L'arena è fissa (nessuno scorrimento a sezioni), ma la campagna conta **20 ondate** con **19 livelli bonus** intermedi, campi di gioco che cambiano (temi, meteo, pericoli), un **boss supremo** finale che evoca rinforzi e una **scena di festeggiamento** a fine impresa. Vedi [STATUS.md](./STATUS.md) per la roadmap completa.

---

## 🌟 Caratteristiche dell'MVP

- **Co-op 2 giocatori o modalità singola** selezionabile dallo splash screen (tasti `1`/`2`): in solo la difficoltà è ribilanciata (meno nemici per ondata, statistiche più morbide, una vita extra) e P1 risponde sia a WASD sia alle frecce. Rilevamento automatico di 1 o 2 joypad e fallback a tastiera (nessun giocatore resta escluso se manca un controller).
- **Campagna da 20 ondate** (`utils/config.py: WAVES`): composizioni miste per specie con **scaling di difficoltà** crescente, il **Tirannosauro Alfa** come guardiano dell'ondata 19 e lo **Spinosauro Supremo** come boss finale — più grande, più resistente, capace di **evocare raptor** in suo aiuto. Sconfiggerlo apre la **scena di festeggiamento**: fuochi d'artificio, coriandoli, pubblico in delirio e fanfara, poi la schermata di vittoria.
- **19 livelli bonus, uno dopo ogni ondata** (`BONUS_AFTER_WAVES`): otto minigiochi diversi — **caccia alle uova dorate**, **labirinto** procedurale, **pioggia di meteoriti**, **bersagli d'allenamento**, **cattura il cucciolo**, **campo di spine**, **staffetta dei checkpoint** e **totem memoria** — e ogni ripetizione dello stesso gioco arriva a un **livello (tier) superiore**: più veloce, più denso, con varianti nuove (uova che fuggono, bersagli mobili, labirinti più grandi, meteoriti doppi...). A fine bonus: cura e potenziamento d'attacco temporaneo (tasto `B` per saltare, rinunciando al potenziamento).
- **Il campo di gioco cambia a ogni ondata**: dieci **temi cromatici** scandiscono un ciclo giorno-notte-inferno (`WAVE_THEMES`), il **meteo** porta pioggia con lampi e tuoni, nebbia, tempeste di sabbia e cenere (`WAVE_WEATHER`), e su alcune ondate compaiono **pericoli ambientali** (`WAVE_HAZARDS`): pozze di **lava** che scottano (mai letali), **fango** che rallenta giocatori e nemici, **rocce** che ostacolano il movimento.
- **Movimento libero 2D** sul piano dell'arena con ordinamento in profondità (chi è più in basso sullo schermo viene disegnato sopra).
- **Combattimento melee**: affondo direzionale con finestra di attivazione (windup → colpo attivo → recupero), knockback, combo a 3 colpi con **finisher che colpisce tutti i nemici nell'area** e schivata con invulnerabilità breve.
- **Quattro specie nemiche + due boss**: il Raptor selvatico (bilanciato), il Raptor esploratore (veloce e fragile), l'Ankylosauro bruto (lento, corazzato, resiste al knockback), il **Tirannosauro Alfa** (boss dell'ondata 19) e lo **Spinosauro Supremo** (boss dell'ondata 20, con vela dorsale, cresta dorata ed evocazione di raptor), con barra salute dedicata e attacchi che colpiscono entrambi i giocatori.
- **Pickup stile Golden Axe**: i nemici sconfitti possono lasciare cibo curativo o bonus punteggio, raccolti al contatto.
- **Vite/salute per giocatore**, invulnerabilità temporanea dopo un colpo, vibrazione del joypad sui danni (pattern ereditato da DynoSchool).
- **Audio e grafica procedurali**, nessun asset esterno; sfondo dell'arena pre-renderizzato in cache.
- **Dinosauri con personalità**: silhouette procedurali per specie (corpo ovale, testa con muso, coda, zampette), camminata animata, squash & stretch sugli attacchi, capriola in schivata, flash bianco sui colpi e **hit-stop + screen shake** su finisher e boss.
- **Arena viva**: cielo a tema per ondata (dall'alba all'inferno), nuvole in parallasse, pterodattili, fumo e bagliore del vulcano, torce fiammeggianti, pioggia di cenere nella battaglia finale, pavimento con ciottoli/crepe/felci e recinto di legno e ossa con teschi.
- **Presentazione da arcade**: numeri di danno e popup punteggio fluttuanti, falce di taglio sugli attacchi, polvere in corsa/schivata, anelli di telegraph dove stanno per apparire i nemici, banner d'ondata, annunci di kill-streak ("DOPPIA UCCISIONE!"), intro cinematografica del boss con ruggito e letterbox, pubblico di dinosauri che reagisce al match, meteo dinamico (pioggia, lampi e tuoni), vignetta rossa pulsante con battito cardiaco a salute bassa, transizioni fade/iris tra gli stati.
- **Musica procedurale adattiva**: loop sintetizzati con NumPy che cambiano con la fase di gioco — calma nei menu e nei bonus, ritmo sostenuto in battaglia, tamburi in minore sul boss, **fanfara** per la celebrazione finale.
- **Tutorial interattivo** (tasto `T` dallo splash screen): i comandi sempre a vista, un'arena libera senza nemici per esercitarsi e un **tester joypad in tempo reale** (posizione levetta, pulsanti che si illuminano, stato D-Pad/assi).
- **Modalità demo (attract mode)**: dopo 25 secondi senza input sulle schermate di menu/risultati, i dinosauri combattono da soli — un'IA cerca i nemici, attacca con combo e finisher, schiva i morsi telegrafati e raccoglie i pickup, con ondate in loop infinito, intro del boss e pubblico reattivo. **Qualsiasi tasto o pulsante** torna al menu (con `SPAZIO`/`INVIO`/pulsante joypad si entra subito in partita); il punteggio della demo non viene salvato.
- **Classifica locale** (`dynoarena_highscore.json`).

---

## 🚀 Installazione ed esecuzione

### Requisiti
- Python 3.8 o superiore
- Pygame (`pygame>=2.1.0`)
- NumPy

### Avvio rapido

```bash
cd DynoArena
pip3 install -r requirements.txt
./run.sh
# oppure
python3 main.py
```

---

## 🎮 Comandi

| Azione | Giocatore 1 | Giocatore 2 | Joypad |
|--------|-------------|-------------|--------|
| Movimento | `WASD` | Frecce direzionali | Levetta sinistra / D-Pad |
| Attacco melee (combo fino a 3 colpi) | `SPAZIO` / `CTRL sinistro` | `INVIO` / `CTRL destro` | Pulsante A (indice 0) |
| Schivata (scatto + invulnerabilità breve) | `SHIFT sinistro` | `SHIFT destro` | Pulsante B (indice 1) |
| Inizia / ricomincia | `SPAZIO` o `INVIO` | `SPAZIO` o `INVIO` | Qualsiasi pulsante |

In modalità singola P1 accetta entrambi i set di tasti (WASD + frecce, `SPAZIO`/`INVIO`).

### Scorciatoie di sistema
- **`1` / `2`**: selezione modalità 1 o 2 giocatori (schermata iniziale)
- **`T`**: tutorial e test joypad (dalla schermata iniziale; `T` o `ESC` per tornare al menu)
- **`B`**: salta il livello bonus in corso (la cura resta, il potenziamento no)
- **`F11`**: schermo intero
- **`F2`**: schermo di debug joypad (assi, pulsanti e hat in tempo reale)
- **`P`**: pausa (durante la partita)
- **Modalità demo**: automatica dopo 25 s di inattività; qualsiasi tasto/pulsante la interrompe
- **`ESC`**: esci dal gioco (dal tutorial o dalla demo torna al menu)

---

## 🧪 Test

```bash
python3 -m unittest discover tests
```

La suite copre: clamp dei movimenti ai bordi dell'arena, stati/attacco/danni/vite del giocatore, IA del nemico (inseguimento, telegraph, stordimento, morte), progressione delle 20 ondate, specie nemiche e scaling di difficoltà, **boss supremo con evocazioni**, separazione tra nemici, cleave del finisher di combo, pickup, livelli bonus (transizioni, timer, skip, ricompense, **tier progressivi**, labirinto connesso e deterministico, meteoriti mai letali, bersagli, cuccioli, spine, checkpoint, totem memoria), **pericoli ambientali** (fango che rallenta, lava mai letale, rocce solide), **temi e meteo per ondata**, **scena di festeggiamento** (ingresso, fuochi d'artificio, skip, transizione alla vittoria), modalità singola (spawner ribilanciato, vite extra), modalità demo (ingresso/uscita, IA che combatte e segna punti, schivata dei telegraph, respawn dei caduti, loop delle ondate, niente bonus) ed effetti di presentazione (floating text, polvere, telegraph di spawn, annunci e kill-streak, intro boss, pubblico, meteo con tuoni, vignetta low-health, transizioni, musica adattiva).

---

## 📂 Struttura del progetto

```
DynoArena/
├── main.py                  # Entry point: doppio joypad+tastiera, loop di gioco
├── run.sh / requirements.txt
├── STATUS.md                 # Architettura dettagliata e roadmap
├── utils/
│   ├── config.py              # Costanti: arena, combattimento, ondate, palette
│   ├── collision.py            # clamp_to_bounds + move_with_collision (ereditato)
│   ├── effects.py               # Sistema particellare (riuso diretto)
│   ├── logger.py                 # Logging diagnostico (riuso diretto)
│   ├── scores.py                  # Persistenza locale del record (riuso diretto)
│   └── sound_manager.py            # Effetti sonori procedurali da combattimento
├── game/
│   ├── player.py                    # Fighter giocabile: movimento, affondo, vite/salute
│   ├── enemy.py                      # Specie nemiche data-driven: IA inseguimento/attacco/morte
│   ├── spawner.py                     # Gestione ondate (composizioni miste + scaling)
│   ├── pickup.py                       # Drop curativi e bonus punteggio
│   ├── arena.py                        # Sfondo procedurale dell'arena
│   ├── hazards.py                        # Pericoli ambientali per ondata (lava/fango/rocce)
│   ├── renderer.py                      # Composizione frame con y-sort
│   ├── ui.py                             # HUD (vite/salute/ondata/punteggio) e overlay
│   └── dino_arena_game.py                 # Stato di gioco: ready/running/bonus/celebration/victory/game_over/demo/tutorial
└── tests/                                  # Suite di test automatici (unittest)
```

---

## 📄 Licenza

Progetto open-source distribuito con licenza MIT.
