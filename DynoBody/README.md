# DynoBody

Il gioco parte a schermo intero, adattandosi al monitor senza alterare le proporzioni. `F11` passa alla finestra e viceversa.

Endless runner della serie Dyno controllato **con il corpo** tramite webcam. Solo OpenCV (sottrazione dello sfondo), nessun modello ML: ~1 ms/frame su Raspberry Pi 4.

## Come si gioca
1. `./run.sh` (opzione `--no-camera` per la sola tastiera; `DYNOBODY_CAM=1` per scegliere un'altra webcam).
2. Calibrazione guidata, con anteprima live della webcam:
   - **1/2** countdown di 10 s per uscire dall'inquadratura (sfondo vuoto, webcam ferma);
   - **2/2** mettiti in piedi al centro: un riquadro verde indica la zona giusta e dei messaggi ti dicono cosa correggere (testa/piedi fuori, troppo lontano, sposta a destra/sinistra). Quando sei ben inquadrato e **fermo per 2 s** la barra si riempie e la cattura parte da sola.
   - `L` usa l'ultima calibrazione salvata (`calibration.npz`, valida solo se la webcam non è stata spostata); `C` ricomincia.
3. **Salta** → il dino salta i cactus. **Abbassati** → passa sotto gli uccelli.

Tastiera: SPAZIO/▲ salta, ▼ abbassati, `C` ricalibra, `P` pausa, `F11` schermo intero, `ESC` menu/esci.

## Modalità TEST (setup webcam)
Dal menu premi **T** (oppure `./run.sh --test`): il dino corre **senza ostacoli** e a destra compare la vista della webcam con la sagoma rilevata (verde), il riquadro del corpo (giallo) e le linee **SALTO** (azzurra) / **ABBASSATI** (rossa) rispetto alla tua posizione calibrata. Sotto: stato rilevamento, posa, % di spostamento della testa, fps camera e tempo di analisi, con avvisi se testa o piedi escono dall'inquadratura. `C` ricalibra, `ESC` torna al menu.

## Consigli
- Webcam ferma, sfondo statico, luce stabile e illuminazione frontale; se sposti la webcam premi `C`.
- Il rilevamento segue la posizione della testa: tieni le braccia abbassate.

## Struttura
- `game/body_input.py` — Camera (thread), BodyTracker, PoseClassifier, Calibration
- `game/runner_game.py` — logica pura del gioco
- `game/renderer.py` — disegno (anteprima webcam in basso a destra)
- `utils/` — suoni procedurali, particelle, punteggi, logger (riusati da DynoJump)

## Test
`./run_tests.sh`
