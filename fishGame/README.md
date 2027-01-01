# fishGame

Gioco originale Python/Pygame con due scene: puzzle Match-3 e acquario.
Riprende le meccaniche generali del genere, senza utilizzare codice,
immagini, personaggi, audio o livelli di Fishdom.

## Avvio

Da **Sala giochi**, seconda pagina: **RB**, poi selezionare **fishGame** e premere **A**.
In alternativa:

```sh
# Dalla radice della suite:
cd fishGame
./run.sh
```

Richiede Python 3.10+, Pygame 2.1+ e NumPy, gia' impiegati dagli altri giochi.
Per una nuova installazione: `python3 -m pip install -r requirements.txt`.
Parte a schermo intero con proporzioni preservate; `F11` passa alla finestra.
Opzioni di sviluppo: `./run.sh --windowed --save /percorso/progressi.json`.

## Le due scene

### Match-3

- Griglia **8 x 8**, cinque tipi con forme e colori distinti: conchiglie,
  stelle marine, perle, alghe e gocce.
- Selezionare una tessera, poi una adiacente: lo scambio e' animato.
  Senza match e senza power-up, torna indietro e non consuma mosse.
- Match orizzontali/verticali da tre o piu' tessere; anche incroci T/L.
- Match da **4**: razzo che elimina una riga o colonna, secondo il match.
- Match da **5 o piu'**, compresi gli incroci: perla arcobaleno che,
  scambiata con una tessera, elimina quel colore. Due arcobaleni eliminano
  tutte le tessere. Gli altri power-up colpiti si attivano a catena.
- I power-up si attivano scambiandoli con un vicino, oppure se coinvolti
  in un match/esplosione. Quelli appena creati sopravvivono alla loro ondata.
- Gravita' e rifornimento animati, suddivisi in segmenti dalle casse.
  Le cascate non consumano altre mosse e aumentano il moltiplicatore punti.
- **Sabbia**: strati sotto le tessere, rotti da match/esplosioni sulla cella.
- **Casse**: celle bloccate, danneggiate da match ortogonalmente adiacenti
  o esplosioni dirette. Ogni ostacolo perde al massimo uno strato per ondata.
- Obiettivi: raccogliere i colori indicati e rompere tutti gli strati di
  sabbia/casse entro il numero di mosse. La vittoria sull'ultima mossa
  viene controllata dopo tutte le cascate, prima della sconfitta.
- Griglia iniziale senza match e con mosse valide. Se non restano scambi,
  rimescolamento gratuito che conserva tessere, poteri e ostacoli.
- Sei layout di livello, poi ripetuti con obiettivi e resistenza degli
  ostacoli crescenti, con difficolta' massima limitata.
- Premio vittoria: `80 + livello * 10 + mosse_residue * 2` monete.
  I punti della partita sono separati dalle monete.

### Acquario

Acqua e bolle animate, vegetazione oscillante, pesci che nuotano e cambiano
direzione. Un Pesce Sole iniziale e' gratuito; le monete si vincono giocando.

La bottega vende sette animali marini e tre decorazioni: alga, corallo,
castello. Ogni acquisto compare nell'acquario e aumenta la **Bellezza**.
I limiti di acquisto sono mostrati nello shop. Prezzi e bonus sono definiti
in [`state.py`](./state.py), nella tabella `CATALOG`.

| Nuovo animale | Prezzo | Bellezza | Limite |
| --- | --- | --- | --- |
| Stella marina | 80 monete | +7 | 4 |
| Granchio | 120 monete | +11 | 4 |
| Polpo | 200 monete | +20 | 4 |
| Medusa | 170 monete | +17 | 4 |

Stelle marine e granchi si muovono sul fondale, con rotazione lenta,
zampe e chele animate. Il polpo nuota piu' in basso dei pesci, con otto
tentacoli ondeggianti. La medusa galleggia lentamente, con campana
semitrasparente che pulsa e filamenti animati.
Le animazioni sono procedurali e non richiedono
nuovi file grafici o dipendenze.

Lo shop mostra sei articoli per pagina: i quattro nuovi animali sono nella
seconda. Su/giu' cambia selezione e passa automaticamente tra le pagine;
LB/RB, PagSu/PagGiu' e le frecce cliccabili in basso cambiano pagina.
I salvataggi esistenti restano compatibili, senza azzerare monete,
livello o acquisti. L'inventario supporta fino a 28 animali marini.
Per vedere il nuovo catalogo, chiudere e riaprire fishGame.

#### Restyling cartoon 2D

- Acqua sfumata con profondita', colline marine distanti, sabbia
  granulosa, rocce e vegetazione ambientale sullo sfondo.
- Raggi di luce lenti, bolle con riflessi, riverberi sulla sabbia e
  piccoli riflessi sul vetro; ombre morbide sotto animali e decorazioni.
- Animali ridisegnati con sfumature, bordi levigati, pinne e tentacoli
  animati, battito delle palpebre e virate piu' morbide.
- Pesci lontani leggermente piu' piccoli, disegno ordinato per
  profondita' e piante in primo piano; anche alga, corallo e castello
  acquistati hanno un aspetto piu' dettagliato.

Il paesaggio e le piante ambientali sono scenografia: **non** assegnano
Bellezza e non sostituiscono gli oggetti acquistati. Regole, prezzi gia'
esistenti, premi e salvataggi del Match-3 non cambiano.
Fondale e fotogrammi degli animali sono preparati una sola volta e
riutilizzati da cache limitate; durante il gioco non vengono generati
nuovi asset o eseguite elaborazioni pesanti sulle immagini.
Il primo ingresso prepara queste immagini e puo' richiedere qualche
secondo. Le parti trasparenti inutilizzate degli sprite non vengono
ridisegnate; il compositing SDL2 e il testo in cache riducono il carico.
Nella prova sul desktop 1920 x 1080: circa 45 fps con sette animali e
39 fps con 28 animali e nove decorazioni. Sono misure indicative,
dipendenti anche dagli altri programmi in esecuzione.

## Comandi

Entrambi i joypad possono controllare il gioco, con collegamento a caldo.
Non e' previsto un secondo giocatore indipendente.

| Azione | Joypad | Tastiera / mouse |
| --- | --- | --- |
| Muoversi nella griglia o nello shop | Croce / stick sinistro | Frecce / WASD |
| Selezionare, scambiare, comprare, confermare | A (0) | Invio / Spazio / clic |
| Annullare selezione / tornare all'acquario | B (1), SELECT (6) | Esc |
| Entrare/uscire dal negozio | X (2), oppure destra/sinistra | Tab, oppure destra/sinistra |
| Cambiare pagina del negozio | LB / RB (4 / 5) | PagSu / PagGiu / clic sulle frecce |
| Avviare/riprendere il livello dall'acquario | START (7) | P / clic su Gioca |
| Suggerire uno scambio gratuito | Y (3) | H |
| Attivare/disattivare effetti audio | — | M |
| Alternare fullscreen/finestra | — | F11 |

Dall'acquario, B/Esc chiede conferma prima di uscire.
Durante un livello, B/Esc prima annulla la selezione, poi torna all'acquario:
la partita resta sospesa e riprendibile finche' il programma resta aperto.
Chiudendo il programma si conserva la progressione, non la griglia in corso.

## Architettura

```text
main.Application
  |-- GameState <-> save.json
  |-- AquariumScene -> Fish[]
  |-- MatchScene -> MatchGame -> Board
  |-- Controls / Sounds
  `-- Renderer -> superficie logica 1280 x 720 -> fullscreen
```

| Modulo | Responsabilita' |
| --- | --- |
| [`model.py`](./model.py) | Regole pure, nessuna dipendenza da Pygame o dal disco: tessere, livelli, match, poteri, ostacoli, gravita', stato della partita. |
| [`state.py`](./state.py) | Unico oggetto globale serializzabile, catalogo, acquisti, premi e persistenza atomica. |
| [`scenes.py`](./scenes.py) | Stato temporaneo delle due scene: selezione, hint, pesci, accesso al puzzle. |
| [`renderer.py`](./renderer.py) | Grafica marina originale procedurale, UI, animazioni interpolate e dialoghi. |
| [`aquarium_art.py`](./aquarium_art.py) | Fondale stratificato, luci, sprite sfumati e antialias, decorazioni, ombre e vegetazione in cache. |
| [`controls.py`](./controls.py) | Joypad, hotplug e ripetizione controllata degli spostamenti, adattati dal selettore Sala giochi. |
| [`audio.py`](./audio.py) | Sintesi di brevi effetti, riutilizzando l'approccio `_tone` di DynoEscavators/DynoSchool. |
| [`main.py`](./main.py) | Ciclo applicativo, routing delle scene, gestione errori e conferma delle transazioni su disco. |

Il motore non conosce le scene o il renderer. La macchina di animazione e':

```text
idle -> swap -> clear -> fall -> [clear -> fall ...] -> idle / won / lost
          `-> return -> idle  (scambio non valido, nessuna mossa consumata)
```

Il renderer legge fase e progresso, senza modificare le regole.
Solo `Application` puo' sostituire lo stato globale: prima salva la
copia candidata, poi conferma monete, inventario e livello in memoria.
Gli acquisti e i premi non vengono applicati se il salvataggio fallisce;
un premio non salvato resta riprovabile e non viene assegnato due volte.

### Riuso

Fullscreen `FULLSCREEN | SCALED`, rilevamento/hotplug joypad e temporizzazione
della navigazione seguono la base gia' collaudata nella Sala giochi.
La sintesi audio deriva dai giochi Dyno. Le parti necessarie sono adattate
localmente: fishGame resta eseguibile senza importare cartelle dei giochi
vicini. Modello Match-3, economia e grafica sono specifici del nuovo gioco.

## Stato globale JSON

Il file `save.json`, creato al primo progresso salvato, contiene un solo oggetto:

```json
{
  "version": 1,
  "coins": 0,
  "current_level": 1,
  "owned": {
    "fish": ["sunfish"],
    "decorations": []
  }
}
```

La Bellezza e' calcolata dall'inventario, evitando valori ridondanti.
Acquisti e vittorie vengono salvati immediatamente con file temporaneo,
`flush`/`fsync` e sostituzione atomica del JSON. Lo schema viene validato.
Un file danneggiato non viene sovrascritto automaticamente: il gioco
mostra il problema e propone esplicitamente una nuova partita conservando
il vecchio file come `save.corrupt-<timestamp>.json`.
Gli errori sono visibili nella GUI e registrati in `fishgame.log`.

## Verifiche

```sh
# Dalla radice della suite:
cd fishGame
python3 -m unittest discover -s tests -v
```

Test di match 3/4/5 e incroci, scambi animati/annullati, cascate, ostacoli,
gravita' segmentata, power-up a catena, rimescolamento, ultima mossa,
economia, salvataggi falliti/corrotti, scene e rendering con SDL virtuale.
Inclusi acquisti e animazioni dei nuovi animali, compatibilita' dei
vecchi inventari, salvataggio di 28 animali e shop paginato mouse/joypad,
medusa semitrasparente e cache grafiche limitate anche durante le virate.
La suite comprende 32 test. Acquisto e ricaricamento della medusa sono
stati verificati anche con joystick SDL virtuale e salvataggio temporaneo;
il salvataggio personale non viene usato per le prove.
Lo smoke test della Sala giochi include automaticamente fishGame.
