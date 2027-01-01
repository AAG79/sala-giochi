# bodyPaint

MVP di pittura corporea in tempo reale: il giocatore si vede nel video
specchiato della webcam e crea colori muovendosi.
Tutto viene elaborato localmente, senza modelli scaricati, connessioni
di rete, fotografie salvate o registrazioni.

## Scelte concordate

| Domanda | Scelta |
| --- | --- |
| 1. Come visualizzare il giocatore? | **1A**: video a specchio, con persona e ambiente reali, piu' effetti. |
| 2. Quale movimento disegna? | **2A**: tutte le zone in movimento, non soltanto le mani. |
| 3. Quanto durano i segni? | **3A**: pochi secondi, poi svaniscono; niente pittura permanente. |
| 4. Quali effetti? | **4A, 4B, 4D**: scie arcobaleno, spruzzi e contorno neon. |
| 5. Come cambiano i colori? | **5A**: colore dalla posizione orizzontale, forza/dimensione dalla velocita'. |
| 6. Come comandare il gioco? | **6A**: joypad e tastiera per le azioni di servizio. |
| 7. Serve calibrare una scena vuota? | **7B**: no; il giocatore puo' essere gia' inquadrato. |
| 8. Cosa viene salvato? | **8D**: nessun salvataggio di immagini o video nel MVP. |

## Avvio

**Sala giochi -> RB -> seconda pagina -> bodyPaint -> A**.

Oppure:

```sh
# Dalla radice della suite:
cd bodyPaint
./run.sh
```

Il gioco parte a schermo intero. La cattura viene aperta in un thread,
cosi' l'interfaccia resta disponibile anche se la webcam non risponde.
Non occorre uscire dall'inquadratura: il rilevamento parte dopo circa
0,6 secondi di assestamento automatico.

Richiede Python 3.10+, Pygame 2.1+, NumPy e OpenCV, gia' usati dagli altri
giochi. Su una nuova installazione:
`python3 -m pip install -r requirements.txt`.

Opzioni:

```sh
./run.sh --camera 0
./run.sh --windowed
./run.sh --no-camera
```

`--no-camera` e' una modalita' di test esplicita: non apre la webcam,
neppure premendo R, e mostra chiaramente che il video e' disattivato.
Non viene mai attivata automaticamente come ripiego.

## Come giocare

1. Tieni la webcam ferma e inquadra la parte del corpo che vuoi usare.
2. Muoviti: gli effetti compaiono nelle zone dell'immagine in movimento.
3. La posizione orizzontale sceglie una tinta lungo l'arcobaleno.
4. Movimenti piu' veloci producono segni piu' grandi e intensi.
5. Se rimani fermo gli effetti precedenti svaniscono da soli.

Sono disponibili undici effetti:

- **Scie arcobaleno:** tracce orientate secondo lo spostamento.
- **Spruzzi di colore:** gocce che si disperdono e ricadono.
- **Contorno neon:** evidenzia i bordi vicini alle zone in movimento.
- **Bolle magiche:** bolle colorate salgono e scoppiano, anche quando
  un nuovo movimento le raggiunge.
- **Polvere di stelle:** scie di stelline rotanti ed esplosioni piu'
  ricche con i gesti energici.
- **Farfalle luminose:** ali animate e piccoli voli ondeggianti.
- **Acqua incantata:** coppie di onde concentriche si allargano dal gesto.
- **Coriandoli:** frammenti e nastrini ruotano, ricadendo per gravita'.
- **Ghiaccio e neve:** cristalli colorati scendono e si dissolvono.
- **Nastri magici:** scie continue seguono i gesti, con riccioli animati.
- **Palloncini:** salgono con il loro filo e scoppiano quando vengono
  raggiunti da un nuovo movimento.

La **modalita' sorpresa**, attivabile con **S**, pulsante joypad **8**
o pulsante sullo schermo, cambia casualmente effetto ogni **30-45 secondi**,
senza ripetere subito quello corrente. Parte disattivata.
Il conto alla rovescia si ferma in pausa, nella guida, nella conferma
di uscita e in assenza del video. Scegliere manualmente un effetto
disattiva la sorpresa; pulire la tela non la disattiva.

Il neon e' un effetto basato sul movimento, **non** una segmentazione
anatomica completa: non traccia una sagoma perfetta di una persona ferma,
ne' distingue mani, viso o vestiti. Il video reale resta comunque visibile.
L'opacita' dei colori e' limitata per non coprire completamente il giocatore.
Video ed effetti condividono la stessa area, adattata senza tagli o
deformazioni alle proporzioni della webcam.

## Comandi

Entrambi i joypad possono controllare i comandi, anche se collegati dopo
l'avvio. Non e' necessario tenere un pulsante per disegnare.

| Azione | Joypad | Tastiera |
| --- | --- | --- |
| Pausa/riprendi gli effetti | A (0) | Spazio / Invio |
| Effetto successivo | X (2), RB (5), croce destra | E / freccia destra |
| Effetto precedente | LB (4), croce sinistra | Freccia sinistra |
| Scegli direttamente l'effetto | — | 1-9, 0, - (effetti 1-11) |
| Attiva/disattiva sorpresa | Pressione stick, pulsante 8 | S |
| Pulisci tutti gli effetti | Y (3) | C |
| Apri/chiudi la guida | START (7) | H |
| Riapri la webcam | Pressione stick, pulsante 9, se disponibile | R |
| Alterna schermo intero/finestra | — | F11 |
| Chiudi la guida / chiedi di uscire | B (1), SELECT (6) | Esc |
| Conferma l'uscita | A | Spazio / Invio |

Il pannello mostra quattro effetti per pagina e segue la selezione.
Si possono cliccare gli effetti visibili, le frecce precedente/successivo
e il pulsante SORPRESA.
La pausa blocca solo la produzione di nuovi segni: **il video resta in
diretta**, mentre le vecchie scie continuano a dissolversi.

## Riuso e architettura

```text
Camera (thread, un solo ultimo fotogramma, specchiato)
  |-> video in diretta -> Renderer
  `-> MotionWorker (thread, solo ultimo fotogramma da analizzare)
  -> Tracker (128 x 96, differenze + flusso ottico)
  -> Effects (160 x 120, undici effetti temporanei)
  -> Renderer (video reale + effetti trasparenti, 960 x 540 logici)

Controls (joypad/tastiera) -> Application
```

- [`camera.py`](./camera.py): adattamento della cattura asincrona di
  DynoBody; solo l'ultimo fotogramma, errori espliciti e rilascio del device.
- [`motion.py`](./motion.py): rilevamento senza sfondo vuoto, compensazione
  di variazioni globali di luminosita', filtro del rumore e stima della
  velocita' tramite flusso ottico a bassa risoluzione.
- [`worker.py`](./worker.py): analisi su un thread separato, con coda
  limitata all'ultimo fotogramma. Non blocca il video quando l'analisi
  richiede piu' tempo; ogni risultato genera effetti una sola volta.
- [`effects.py`](./effects.py): pennelli e livello grafico trasparente,
  riprendendo la separazione pennello/tela di Joypad Painter. La tela e'
  solo temporanea: decadimento basato sul tempo e particelle limitate.
  Sono presenti al massimo 360 particelle e 24 nastri di 20 punti;
  gli effetti piu' elaborati hanno limiti inferiori.
- [`controls.py`](./controls.py): hotplug e mapping joypad adattati da
  Sala giochi/fishGame.
- [`renderer.py`](./renderer.py): conversione BGR/RGB da DynoBody,
  composizione del video con gli effetti, proporzioni preservate e GUI.
- [`main.py`](./main.py): ciclo a 30 fps obiettivo, pausa, pulizia, errori
  webcam, riconnessione e fullscreen `FULLSCREEN | SCALED`.

Le parti necessarie sono adattate localmente: bodyPaint non importa i
moduli dei giochi vicini.

## Limiti del rilevamento senza calibrazione

- Sfondo fermo e buona luce migliorano il risultato.
- Vengono rilevati anche altri oggetti o persone che si muovono:
  il MVP non riconosce l'identita' del giocatore.
- Una webcam spostata puo' muovere tutta la scena: il gioco sospende
  quell'emissione e mostra un avviso, invece di riempire lo schermo.
- Movimenti minimi vengono filtrati insieme al rumore.
- Se la webcam e' occupata o scollegata, compare un errore. Un'immagine
  vecchia di oltre due secondi non viene presentata come video in diretta.
- R riprova la connessione; non apre un secondo lettore se il driver non
  ha ancora rilasciato quello precedente.

La webcam viene richiesta a 640 x 480, 30 fps MJPEG quando supportato.
La GUI mostra il frame rate della cattura e il tempo di analisi.
Il frame rate effettivo dipende da webcam, driver e carico del Raspberry.
Nella verifica della versione iniziale, i tre effetti originali hanno
raggiunto circa 26-28 fps con movimento sintetico e circa 30 fps nella
prova breve con webcam reale, sul desktop 1920 x 1080.
Questi valori non sono una garanzia per ogni scena o effetto.
La prova breve degli undici effetti con webcam reale ha misurato circa
23-27 fps dell'interfaccia e circa 30 fps della cattura, con un altro
gioco contemporaneamente in esecuzione. Nessuna ripresa e' stata salvata.
L'analisi e' separata dal video; OpenCV usa un thread per non sovraccaricare
i core con piccoli lavori paralleli.

## Privacy e verifiche

Fotogrammi ed effetti esistono solo in RAM. Non ci sono funzioni di
salvataggio, gallerie, screenshot o esportazione. `bodypaint.log` contiene
solo diagnostica testuale, mai pixel o contenuti delle riprese.
Chiudendo il gioco viene richiesta la chiusura della webcam.

```sh
# Dalla radice della suite:
cd bodyPaint
python3 -m unittest discover -s tests -v
```

I test usano immagini sintetiche e webcam simulate: nessuna ripresa reale
viene salvata. Coprono assenza di calibrazione, velocita'/colore, undici
effetti, dissolvenza, limiti delle particelle e dei nastri, bolle e
palloncini interattivi, visibilita' del video, selezione paginata,
timer e comandi della sorpresa, joypad, errori della cattura,
riconnessione e rilascio delle risorse.
Anche lo smoke test della Sala giochi usa `--no-camera`.
