# Acquarium

Fish Eat Fish numerico originale, solo joypad, per Raspberry Pi.
Pesci e ambiente marino sono disegnati proceduralmente: nessun asset
commerciale, servizio online o download durante il gioco.

## Scelte concordate

- **1C:** soltanto joypad, anche nei menu. Nessun movimento da mouse,
  touch o tastiera; la domanda 2 sul touch non si applica.
- **3B:** mondo di 1920 x 1080 con telecamera che segue il giocatore,
  inquadratura di 960 x 420 e minimappa.
- **4A:** partita infinita, con boss e difficolta' crescente.
- **5A:** boss numerati da superare prima di poterli mangiare.
- **6A:** punteggio = somma dei numeri mangiati, compresi i boss.
- **7A:** ritmo per bambini, accelerazione morbida, inseguimenti leggeri.
- **8A:** preavviso di circa un secondo per gli ingressi pericolosi.
- Effetti audio per selezione, boccone, avviso, boss, vittoria sul boss
  e Game Over, disattivabili dal joypad.

## Avvio e comandi

**Sala giochi -> RB -> Acquarium (terzo gioco della seconda pagina) -> A**.
Il selettore gia' aperto deve essere riavviato per caricare il nuovo catalogo.

```sh
# Dalla radice della suite:
cd Acquarium
./run.sh
```

Parte a schermo intero con `FULLSCREEN | SCALED`, a 960 x 540 logici.
Sono disponibili `--windowed` e `--save /percorso/record.json`.
Richiede Python 3.10+, Pygame e NumPy, gia' utilizzati da fishGame.
Su una nuova macchina: `python3 -m pip install -r requirements.txt`.

| Azione | Joypad |
| --- | --- |
| Nuotare | Stick sinistro analogico / croce direzionale |
| Iniziare / Restart / confermare | A (0) |
| Pausa / ripresa / iniziare | START (7) |
| Guida | Y (3) |
| Attivare/disattivare audio | X (2) |
| Chiedere di uscire / annullare / chiudere guida | B (1), SELECT (6) |

Un singolo pesce e' controllabile da entrambi i joypad: il primo con un
input attivo ha precedenza. Hotplug supportato; se tutti i controller
vengono scollegati, il gioco va in pausa e richiede A per riprendere.
Rilasciando lo stick il pesce rallenta, non si ferma istantaneamente.

## Regole e progressione

Il giocatore dorato parte da **5**, il punteggio da **0**.
Numeri **verdi**: pesci con valore strettamente inferiore al tuo.
Numeri **rossi**: valore uguale o superiore, fatale al contatto.
I confronti cambiano immediatamente anche per i pesci gia' presenti.
Mangiare aggiunge il numero a valore e punti, con bolle e testo `+X`.
Per valori molto grandi il testo e' abbreviato: per esempio `1,23M` per
1.234.567, `1,00Md` per un miliardo, poi `1,00Aa`, `1,00Ab` e cosi'
via, senza notazione scientifica. Le cifre mostrate sono troncate, non
arrotondate: due pesci possono avere la stessa etichetta, ma verde e rosso
continuano a indicare il confronto esatto. Somme e record restano interi
esatti. Il raggio cresce con una curva
logaritmica, fino a 48 pixel per mantenere l'arena leggibile.

Le collisioni riguardano il corpo ellittico, non pinne, coda o etichette.
Si considera anche il percorso tra i fotogrammi, evitando di attraversare
un pesce veloce senza collisione. I contatti vengono risolti in ordine
temporale; a parita' esatta di contatto, un pericolo ha precedenza.

Ogni gruppo casuale di cinque spawn regolari contiene tre pesci
mangiabili e due pericolosi, rispetto al valore al momento della nascita.
Non si forza questo rapporto sulla popolazione esistente: crescere rende
mangiabili i pesci gia' incontrati. I piccoli fuggono a corto raggio;
i grandi virano dolcemente verso il giocatore. La velocita' dello stick
e' limitata anche in diagonale.

Il mondo comincia gia' popolato, con una zona iniziale sicura attorno al
giocatore. I nuovi pesci entrano dai bordi del mondo, lontano dal giocatore;
frecce rosse sui bordi dell'inquadratura segnalano i pericoli in arrivo.
Il preavviso precede l'attivazione, non e' uno scudo. Limite: 44 pesci
regolari piu' un boss; i pesci regolari vengono rinnovati dopo 28 secondi.

Il primo boss compare a valore **20** e vale **30**: servono almeno **31**
per mangiarlo. Dopo averlo mangiato, la soglia successiva e' **80**,
poi **320**, **1280**, ecc.; ciascun boss vale 1,5 volte la sua soglia.
La barra mostra prima l'avvicinamento alla comparsa, poi il valore
necessario per mangiare il boss. Corona, freccia e minimappa lo distinguono.
Il boss resta nel mondo finche' non viene mangiato e non scade come gli
altri pesci. Non ci sono vite, scudi, acquisti o potenziamenti.

I pesci comprendono sagome ispirate a pesce pagliaccio, pesce palla e
pesce spada, oltre alle varianti originali; la forma e' solo estetica e
non modifica le collisioni. Dopo ogni boss il fondale cambia gradualmente:
barriera corallina, relitto, grotta luminosa, poi ritorno all'oceano
iniziale. Le transizioni non interrompono la partita e non coprono i pesci.
I fondali sono preparati una volta all'avvio, senza asset o download.
Il tema segue i boss della partita corrente e si azzera al restart, come
gli altri progressi della partita; il record rimane separato.

## Record, errori e riuso

`record.json` salva solo versione e record locale, al Game Over o
all'uscita normale. Restart azzera la partita ma non il record.
La scrittura atomica con file temporaneo, fsync e replace deriva da
fishGame. Un errore viene mostrato: A riprova, X prosegue esplicitamente
senza salvare il risultato; il vecchio record non viene sostituito.
Un JSON corrotto richiede ripristino esplicito, conservando una copia
`.corrupt-<timestamp>.json`. `acquarium.log` contiene la diagnostica.
La chiusura forzata dal selettore puo' perdere il record della partita
in corso: preferire B e confermare con A.

- `model.py`: regole, inerzia, collisioni continue, IA, spawn e boss.
- `controls.py`: hotplug adattato da fishGame, movimento analogico continuo.
- `renderer.py`: pesci, fondale e alghe adattati dall'acquario di fishGame.
- `effects.py`: particelle limitate e temporanee, come in bodyPaint.
- `audio.py`: sintesi procedurale adattata da fishGame/DynoSchool.
- `state.py`: persistenza validata; `main.py`: scene e transazioni.

Il codice necessario e' adattato localmente: nessuna dipendenza dagli
import dei giochi vicini.

## Verifiche

```sh
# Dalla radice della suite:
cd Acquarium
python3 -m unittest discover -s tests -v
```

Test di confronto stretto, collisioni veloci/ordinate, inerzia,
IA, rapporto di spawn, avvisi, boss, limiti del mondo e della memoria,
record atomico, recupero da errori, joypad e riavvio. I test coprono anche
le sigle numeriche, le sagome e le transizioni dei fondali dopo i boss.
Lo smoke fullscreen del selettore include l'entry point reale del gioco.

Verificati 38 test del gioco e 14 del selettore, con 18 giochi nel catalogo.
La prova sul desktop 1920 x 1080 con joystick SDL virtuale ha completato
due boss tramite normali input direzionali, quindi verificato pausa,
guida, audio reale, Game Over, record e Restart. I record delle prove
sono stati scritti solo in cartelle temporanee.
