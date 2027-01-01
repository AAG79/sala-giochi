# Sala giochi

Menu a schermo intero per i giochi della suite, inclusi fishGame, bodyPaint e Acquarium.
Dalla radice della suite, eseguire:

```sh
python3 game_launcher/main.py
```

Richiede Python 3 e Pygame 2.1 o successivo, gia' utilizzati dai giochi.
Non installa dipendenze automaticamente e non richiede una connessione Internet.

## Comandi

Entrambi i joypad possono controllare il menu, anche collegandoli dopo l'avvio.

| Azione | Joypad | Tastiera |
| --- | --- | --- |
| Selezionare un gioco | Croce direzionale / stick sinistro | Frecce |
| Cambiare pagina | LB / RB (4 / 5) | PagSu / PagGiu |
| Avviare il gioco | A (pulsante 0) / START (7) | Invio / Spazio |
| Chiedere di uscire / annullare | B (1) / SELECT (6) | Esc |
| Confermare l'uscita | A / START | Invio |

Alla chiusura del gioco, il menu riappare sulla selezione precedente.
Ogni pagina contiene fino a 15 giochi; fishGame, bodyPaint e Acquarium si trovano nella seconda pagina.
Anche le frecce passano automaticamente da una pagina all'altra.
Per tornare al menu senza tastiera, tenere **SELECT + START per 2 secondi**:
pulsanti 6+7, oppure 8+9 per i controller con tale numerazione.
La combinazione deve essere premuta sullo stesso joypad.
Questo comando termina il gioco: i progressi non ancora salvati possono
andare persi; preferire l'uscita normale del gioco quando disponibile.

Il selettore non cambia i comandi interni dei giochi. In particolare,
DynoBody continua a usare webcam o tastiera durante la partita.

## Schermo intero

Tutti i giochi partono a schermo intero anche se avviati direttamente.
DynoCatcher mantiene il proprio display gia' a schermo intero; gli altri usano
`pygame.FULLSCREEN | pygame.SCALED` per mantenere risoluzione logica,
proporzioni e coordinate del mouse. Sui monitor con proporzioni diverse
possono comparire bande nere, senza tagliare il campo di gioco.
Le scorciatoie F11 gia' presenti nei singoli giochi restano disponibili.

## Errori

Se un gioco manca o non si avvia, il menu mostra l'errore.
L'output dell'ultima esecuzione di ogni gioco e' in
[`logs/`](./logs/); gli errori del selettore sono in `launcher.log`.
Ogni gioco viene eseguito con lo stesso interprete Python del selettore,
nella propria cartella, per preservare caricamento delle risorse e salvataggi.

## Test

Dalla radice della suite:

```sh
cd game_launcher
python3 -m unittest discover -s tests -v
```

I test verificano navigazione e ripetizione dei comandi joypad,
riconnessione, avvio/chiusura dei processi, errori visibili e avvio reale
di tutti i giochi del catalogo con display/audio SDL virtuali.
Lo smoke test disattiva le webcam di DynoBody e bodyPaint, senza acquisire immagini.
