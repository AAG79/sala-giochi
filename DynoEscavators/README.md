# DynoEscavators

Il gioco parte a schermo intero, adattandosi al monitor senza alterare le proporzioni. `F11` passa alla finestra e viceversa.

Gioco arcade per un giocatore: un dinosauro guida tre mezzi attraverso tre giri
di cantiere, con più consegne e meno tempo a ogni giro. Nessuna webcam richiesta.

## Avvio

Servono Python 3.10+, Pygame e NumPy. Installare le dipendenze con
`python3 -m pip install -r requirements.txt`, quindi avviare con `./run.sh`
oppure `python3 main.py`.

## Comandi

| Azione | Joypad | Tastiera |
|---|---|---|
| Muovi | Levetta sinistra o D-Pad | Frecce o WASD |
| Inizia / azione principale | A (pulsante 0) | Invio / Spazio |
| Azione secondaria | B (pulsante 1) | E |
| Pausa | Start (pulsante 7) | P |
| Menu / esci | Back (pulsante 6) | Esc |
| Test joypad dal menu | B | T |
| Schermo intero | — | F11 |

La numerazione dei pulsanti dipende dal controller. Il gioco rileva il primo
dispositivo compatibile, anche se collegato o scollegato durante la partita;
la tastiera rimane sempre disponibile. Nel test, Back, T o Esc tornano al menu;
anche il pulsante B può quindi essere verificato.

## Prove

1. **Scavo:** A vicino a un cumulo per raccoglierlo; B nella zona verde per
   consegnarlo.
2. **Trasporto:** A nella zona azzurra per caricare il dumper; B nella zona
   verde per consegnare. Negli scavi e nel trasporto gli urti contro le rocce
   costano tre secondi.
3. **Spianamento:** spingi i massi con la lama nel deposito verde. A
   alza/abbassa la lama; B rimette il masso non consegnato più vicino nella
   posizione iniziale, se libera.

Ogni consegna vale 100 punti moltiplicati per il numero del giro. Completare
una prova assegna due punti per ogni secondo rimasto. La partita termina allo
scadere del tempo o dopo le nove prove; il record locale è salvato in
`dynoescavators_highscore.json`.

Il codice riutilizza effetti, audio procedurale, logger e record di DynoBody;
rilevamento joypad e controlli prendono spunto da DynoArena e il movimento
cartesiano dei mezzi da Tractor Sim.

## Test

`python3 -m unittest discover -s tests`
