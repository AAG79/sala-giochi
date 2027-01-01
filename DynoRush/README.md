# DynoRush 🦖🏃

Il gioco parte a schermo intero, adattandosi al monitor senza alterare le proporzioni. `F11` passa alla finestra e viceversa.

**DynoRush** è un endless runner in Python/Pygame ispirato alla struttura del celebre minigioco che compare su Google Chrome quando manca la connessione: corri, salta i cactus, accucciati sotto i pterodattili e cerca di battere il tuo record mentre il mondo accelera e il giorno lascia il posto alla notte. Riutilizza l'infrastruttura tecnica già sviluppata per [DynoSchool](../DynoSchool) e [FallingDyno](../FallingDyno) (logger, audio procedurale, sistema particellare, record persistente, tecnica delle sagome disegnate con coordinate frazionarie).

> Nota: le meccaniche di gioco (corsa automatica, salto/accucciata, punteggio a distanza, velocità crescente, inversione giorno/notte) non sono protette da copyright — solo gli asset grafici specifici lo sono. Per questo **DynoRush** utilizza un personaggio e un'estetica completamente originali (il "Velocirex" e gli ostacoli disegnati a mano con poligoni vettoriali), in stile con il resto della serie Dyno, anziché riprodurre gli sprite del gioco Chrome.

---

## 🌟 Caratteristiche principali

- **Corsa automatica stile "offline dino game"**: il protagonista Velocirex corre sempre in avanti; tu decidi solo quando saltare e quando accucciarti.
- **Avvio facile**: i primi 6 secondi sono senza ostacoli e a velocità molto bassa; poi dinosauro e ostacoli accelerano linearmente con il punteggio.
- **Meteoriti più schivabili**: l'indicatore a terra avvisa dell'impatto con 2,5 secondi di anticipo.
- **Palla di fuoco**: premi `F` o il pulsante 2 del joypad per distruggere il primo ostacolo davanti; l'HUD mostra la ricarica di 5 secondi.
- **Ostacoli variati**: cactus singoli/doppi/a cluster da saltare, e pterodattili su due diverse altezze di volo (uno richiede il salto, l'altro l'accucciata).
- **Difficoltà crescente**: la velocità del mondo aumenta gradualmente col punteggio fino a un tetto massimo; i pterodattili si sbloccano solo dopo una soglia di punti.
- **Ciclo giorno/notte**: ogni tot punti il tema visivo si inverte (cielo stellato con luna di notte), come nel gioco originale.
- **Record locale persistente**: il punteggio migliore viene salvato in `dynorush_highscore.json` e mostrato nell'HUD ("HI").
- **Audio procedurale minimale**: effetti sonori per salto, scatto, palla di fuoco e scontro generati con `numpy`, più un leggero drone di vento ambientale — niente asset esterni.
- **Effetti particellari**: polvere sotto i piedi durante la corsa ed esplosione di detriti allo scontro (riuso diretto del `ParticleSystem`).
- **Supporto tastiera + joypad** (D-Pad/levetta per accucciarsi, pulsanti per saltare, scattare e sparare). La disconnessione e la riconnessione del joypad durante la partita vengono gestite senza riavviare il gioco.

---

## 🚀 Installazione ed esecuzione

### Requisiti
- Python 3.8 o superiore
- Pygame (`pygame>=2.1.0`)
- NumPy

### Avvio rapido

```bash
cd DynoRush
pip3 install -r requirements.txt
./run.sh
# oppure
python3 main.py
```

---

## 🎮 Comandi

| Azione | Tastiera | Joypad |
|--------|----------|--------|
| Salta / Inizia / Ricomincia | `SPAZIO` `↑` `W` | Pulsante 0 / D-Pad su |
| Accucciati | `↓` `S` | D-Pad giù / Levetta giù |
| Scatta | `D` `→` `SHIFT` | Pulsante 1 / D-Pad destra |
| Spara palla di fuoco | `F` | Pulsante 2 |
| Pausa | `P` | — |
| Schermo intero | `F11` | — |
| Esci | `ESC` | — |

---

## 🧪 Test

```bash
python3 -m unittest discover tests
```

La suite copre: fisica del salto/accucciata e gravità del personaggio, generazione e movimento degli ostacoli (cactus/pterodattili), motore di gioco (punteggio, velocità, ciclo giorno/notte, collisioni, game over e riavvio), persistenza del record e stabilità del rendering su lunghe simulazioni.

---

## 📂 Struttura del progetto

```
DynoRush/
├── main.py                  # Entry point: input tastiera+joypad, loop principale
├── run.sh                   # Script di avvio
├── requirements.txt         # Dipendenze
├── STATUS.md                # Architettura e stato dettagliato del progetto
├── utils/
│   ├── config.py             # Costanti: fisica, curva di velocità, palette giorno/notte
│   ├── logger.py              # Logging diagnostico su file e console
│   ├── sound_manager.py       # Effetti sonori procedurali + drone ambientale (numpy)
│   ├── effects.py             # Sistema particellare (polvere, esplosione da scontro)
│   └── scores.py              # Persistenza locale del record (dynorush_highscore.json)
├── game/
│   ├── art_utils.py            # Helper per disegnare sagome con coordinate frazionarie
│   ├── dino_art.py             # Sagoma vettoriale del Velocirex (corsa/salto/accucciata/morte)
│   ├── player.py                 # Fisica del runner: salto, gravità, accucciata, hitbox
│   ├── obstacles.py              # Cactus e pterodattili + generatore di ostacoli
│   ├── world.py                   # Sfondo giorno/notte, nuvole in parallasse, terreno scorrevole
│   ├── dino_runner.py             # Motore principale: punteggio, velocità, collisioni, stati
│   ├── renderer.py                 # Composizione della scena (mondo + ostacoli + giocatore + HUD)
│   └── ui.py                       # HUD punteggio/record e overlay pronto/pausa/game over
└── tests/                          # Suite di test automatici (unittest)
```

---

## 📄 Licenza

Progetto open-source distribuito con licenza MIT.
