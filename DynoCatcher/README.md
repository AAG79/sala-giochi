# DynoCatcher — prototipo

Un incontro 2D non cruento: Doc Luk distrae un dinosauro fino a calmarlo,
poi lo cattura in sicurezza. La campagna comprende 21 incontri con dinosauri
cartoon diversi e una schermata del campo con le catture
accumulate in gabbie di trasporto. Il catalogo scientifico permanente e il
salvataggio dei progressi non sono ancora presenti.
L'Iguanodonte compare una sola volta; l'Eterodontosauro e' il 21º incontro.

## Avvio

Su Debian 13 / Raspberry Pi 4, nella cartella del gioco:

```bash
sudo apt install python3-pygame
python3 main.py
```

### Doppio clic sul Raspberry

Trasferire in `~/Documents/DynoCatcher` i seguenti file mantenendo la
struttura, dopo aver controllato eventuali conflitti con file gia' presenti:

```text
main.py
game.py
audio.py
dino_art.py
DynoCatcher.desktop
assets/raptor_blender/       (tutti i 16 PNG)
assets/triceratops_blender/  (tutti i 16 PNG)
assets/stegosaurus_blender/  (tutti i 16 PNG)
assets/tyrannosaurus_blender/
assets/spinosaurus_blender/
assets/parasaurolophus_blender/
assets/ankylosaurus_blender/
assets/brachiosaurus_blender/
assets/diplodocus_blender/
assets/pachycephalosaurus_blender/
assets/dilophosaurus_blender/
assets/allosaurus_blender/
assets/carnotaurus_blender/
assets/iguanodon_blender/
assets/deinonychus_blender/
assets/styracosaurus_blender/
assets/kentrosaurus_blender/
assets/amargasaurus_blender/
assets/gallimimus_blender/
assets/ouranosaurus_blender/
assets/heterodontosaurus_blender/
assets/luk_blender/          (tutti i 20 PNG)
```

Ogni cartella di dinosauro contiene 16 PNG: copiarla interamente.

Non trasferire la `.venv` Windows e non sovrascrivere il `TODO` gia' presente
sul Raspberry. Installare `python3-pygame` come sopra: il launcher usa
`python3` di sistema, non l'ambiente virtuale Windows. Il file `.desktop`
richiede terminatori di riga LF: copiarlo senza conversione del testo.
Per installare una copia del collegamento sul desktop, dal terminale del Raspberry:

```bash
desktop_dir="$(xdg-user-dir DESKTOP 2>/dev/null)"
if [ -z "$desktop_dir" ]; then desktop_dir="$HOME/Desktop"; fi
mkdir -p "$desktop_dir"
target="$desktop_dir/DynoCatcher.desktop"
if [ -e "$target" ]; then
    echo "Collegamento gia' presente: controllarlo prima di sostituirlo."
else
    cp "$HOME/Documents/DynoCatcher/DynoCatcher.desktop" "$target" && chmod +x "$target"
fi
```

Aprire `DynoCatcher` con doppio clic dal desktop. A seconda dell'ambiente
grafico potrebbe essere necessario autorizzare il collegamento come
attendibile/eseguibile tramite le sue proprieta' o il menu contestuale. Il
terminale accompagna il gioco; se si chiude subito in caso di errore, avviare
`python3 main.py` dal terminale nella cartella del gioco per leggere l'errore.
Il percorso del gioco e' fisso in `~/Documents/DynoCatcher`.

Per l'avvio manuale si puo' usare un ambiente virtuale e installare
`requirements.txt` con pip. Su Windows:

```powershell
python -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt
.\.venv\Scripts\python main.py
```

Musica e suoni originali sono generati all'avvio senza file audio o NumPy.
Se il dispositivo audio non e' disponibile, il gioco continua silenziosamente
e segnala il problema sul terminale. Il gioco parte a schermo intero: la
grafica logica 960 x 540 viene scalata senza distorsioni, con eventuali bande
nere. Il limite e' 60 fotogrammi al secondo, non una prestazione garantita.

### Prova prestazioni Raspberry Pi 4

La precedente versione a 20 specie, prima dell'aggiunta dell'Eterodontosauro,
e' stata installata con verifica di integrita' e provata interattivamente
sul primo incontro: fullscreen a 1920 x 1080, rendering logico 960 x 540 e
driver video X11.

| Schermata | Durata | FPS medi | Tempo per fotogramma, p95 |
|---|---:|---:|---:|
| Iniziale | 10,79 s | 38,17 | Non riportato |
| Incontro | 30,12 s | 43,26 | 24,56 ms |
| Collezione | 4,10 s | 36,54 | Non riportato |

Il p95 e' il 95º percentile dei tempi per fotogramma. Questa prova non
verifica tutti i 20 livelli, tutte le animazioni o i controller, e non
garantisce 60 FPS. Non costituisce una verifica completa dell'audio. La
versione a 21 specie con la nuova IA e le pozioni non e' ancora stata provata
sul Pi.

#### Prova precedente

La versione precedente, con il solo Velociraptor Blender e senza i nuovi
render di Luk e degli altri due dinosauri o la rete, e' stata provata per
45 secondi con interazione: fullscreen a 1920 x 1080, rendering logico
960 x 540 e driver video X11.

| Schermata | Durata | FPS medi | Tempo per fotogramma, p95 |
|---|---:|---:|---:|
| Iniziale | 8,97 s | 37,45 | Non riportato |
| Incontro | 30,02 s | 43,84 | 24,53 ms |
| Collezione | 6,04 s | 36,62 | Non riportato |

Anche questa prova precedente non verifica tutti i 20 livelli e non garantisce
60 FPS, ne' costituisce una verifica completa di audio o controller fisici.

## Comandi e regole

| Comando | Azione |
|---|---|
| A/D oppure frecce sinistra/destra | Muovi e orienta Doc Luk |
| W oppure freccia su | Salta per evitare l'urto |
| Spazio | Distrai il dinosauro davanti a te |
| C | Cattura quando la barra calma e' piena e sei vicino |
| P | Pausa / riprendi |
| Invio o Spazio | Inizia / continua tra livelli / nuova spedizione |
| R | Inizia / continua tra livelli / nuova spedizione |
| M | Attiva / disattiva musica e suoni |
| Esc | Esci |

E' supportato un joypad alla volta, anche collegato o scollegato durante il
gioco. Sono usati i numeri dei pulsanti Pygame, che possono variare a seconda
del modello; il dispositivo deve avere almeno tre pulsanti e un asse o D-pad.
Se sono collegati piu' dispositivi, viene scelto il primo adatto.

| Joypad | Azione |
|---|---|
| Levetta sinistra orizzontale oppure D-pad | Muovi |
| Pulsante 1 oppure D-pad su | Salta |
| Pulsante 0 | Distrai; inizia, continua o ricomincia |
| Pulsante 2 | Cattura |
| Pulsante 3, se disponibile | Attiva / disattiva musica e suoni |
| Pulsante 7, se disponibile | Pausa / riprendi |
| Pulsante 6, se disponibile | Esci |

Tastiera e joypad rimangono entrambi utilizzabili. La rimappatura e la prova
con controller fisici sul Raspberry restano da fare.

Quattro distrazioni riuscite riempiono la barra. L'attacco ha preparazione,
finestra attiva e recupero; ogni pressione puo' colpire una sola volta.
I carnivori inseguono piu' velocemente e recuperano prima dopo un urto; gli
erbivori si allontanano quando Luk si avvicina, poi si fermano per un breve
intervallo e possono difendersi se sono ancora vicini. Anche al bordo si
fermano, quindi rimangono raggiungibili. Il simbolo `!` avverte prima di un
urto evitabile saltando o allontanandosi. Le due categorie sono scelte di
gioco semplificate, non una classificazione scientifica certa delle diete.

La barra rossa indica la vita di Luk, da 0 a 3; la barra verde indica la
calma del dinosauro. In ogni incontro appare una pozione al centro dell'arena:
passandoci vicino a terra si recupera una vita, fino a un massimo di tre.
La pozione non si consuma con vita piena, non si raccoglie in pausa o durante
la cattura e non e' conservabile per un incontro successivo. Ogni nuovo
incontro ripristina sia la vita sia la pozione.

Per il debug le vite illimitate sono attive: gli urti provocano arretramento,
lampeggio e breve invulnerabilita', ma non riducono la barra. La modalita' e'
indicata nell'interfaccia; normalmente la pozione resta quindi inutilizzata.
Per provare danni e cure, impostare `UNLIMITED_LIVES = False` in `game.py` e
riavviare il gioco: senza cure, tre urti interrompono la spedizione. Non c'e'
sangue ne' danno al dinosauro.

Ogni cattura apre il laboratorio, che mostra contemporaneamente tutti i
dinosauri catturati, fino a 21 gabbie, senza pagine da scorrere. Invio,
Spazio o il pulsante 0 del joypad permettono di continuare. Dopo l'ultimo
incontro appare la schermata finale; riavviare inizia una nuova spedizione e
svuota la raccolta. In modalita' normale ogni
nuovo incontro ripristina le tre energie; una sconfitta termina la spedizione.
In tutti gli incontri la cattura mostra il lancio di una rete per 0,8 secondi
prima della raccolta: i personaggi restano fermi e non subiscono urti. La
pausa funziona anche durante questa sequenza.

## Risorse e sviluppo

Doc Luk e tutte le 21 specie usano render Blender 2D trasparenti con pose di
attesa, movimento e cattura; anche le gabbie usano le rispettive pose.
Luk ha inoltre una posa di distrazione e una di lancio. La rete e' disegnata
in Pygame, non e' un render 3D. Anche l'arena e' provvisoria.

I 356 PNG occupano 12.453.034 byte e comprendono 16 pose per ciascuna specie
e 20 per Luk. Per limitare la memoria, il gioco conserva l'animazione completa
solo del dinosauro corrente e una miniatura per ogni specie gia' visitata. I PNG sono caricati,
ridotti e specchiati al primo accesso a una specie, non a ogni fotogramma;
il cambio incontro puo' quindi comportare un breve caricamento. Blender non
serve sul Raspberry. Sul PC, dopo aver caricato tutte le 21 specie, le
sole superfici della cache sprite occupavano 8.935.040 byte; sono esclusi
display, superfici temporanee e overhead. Non e' una misura della memoria
totale sul Raspberry.

### Doc Luk e nuovi dinosauri Blender

I 20 PNG di Luk in `assets/luk_blender` occupano 962.570 byte e derivano dal
modello locale in sola lettura
`C:\AndreaG\contentCreator\BlenderAI\doc_luk\doc_luk_v3.blend`
(SHA-256 `5e0eb6156a801cbacedf3ea5ba6553e282605f9ecb029e2943177bf1ed706f01`).
La camminata si ispira ai controlli dello script
`BlenderAI\inseguimento_velociraptor\crea_scena.py`; attesa, distrazione e
lancio sono pose procedurali provvisorie, non animazioni preesistenti.
Il rig usa parti rigide e il personaggio conserva il microfono del modello.

I 16 PNG del Triceratopo occupano 634.126 byte e i 16 dello Stegosauro
651.925 byte. Sono render di due nuovi modelli 3D cartoon costruiti
proceduralmente in `tools\render_quadrupeds.py`, con collare e corna per il
primo, placche e spine per il secondo. Non sono ricolorazioni del raptor:
hanno geometrie differenti, arti articolati semplificati e pose provvisorie.
Lo script genera scena e modelli in memoria, non un file `.blend` permanente.
Le altre 18 specie sono modelli 3D procedurali originali generati dallo script
`tools\render_species.py`: condividono basi anatomiche per famiglia ma hanno
geometrie e ornamenti diversi, ad esempio vele, creste, corna, corazze,
placche, mazze caudali e colli di lunghezza differente. Sono interpretazioni
cartoon semplificate, non modelli scientifici o sculture 3D individuali
rifinite; arti e teste sono parti rigide. La pipeline sorgente ispezionata
contiene soltanto un modello di dinosauro adatto, il Velociraptor.

| Specie generate | Tratti geometrici principali |
|---|---|
| Tirannosauro, Allosauro, Carnotauro | Mascella ampia; creste sopra gli occhi e dorso; corna sopra gli occhi |
| Spinosauro, Uranosauro | Vela alta e muso allungato; vela piu' bassa e arrotondata |
| Parasaurolofo, Pachicefalosauro, Dilofosauro | Cresta lunga; cupola cranica; due creste |
| Iguanodonte, Deinonico, Gallimimo | Becco e pollice appuntito; piume; collo e gambe lunghi con becco |
| Eterodontosauro | Muso corto, canini arrotondati e piccole setole dorsali |
| Anchilosauro, Stiracosauro, Kentrosauro | Corazza e mazza caudale; collare spinoso e corno; spine dorsali e caudali |
| Brachiosauro, Diplodoco, Amargasauro | Collo alto; collo e coda lunghi; spine sul collo |

Per riprodurre i nuovi render sul PC, dalla cartella `DynoCatcher`, scegliere
per ogni comando una cartella di output **nuova**:

```powershell
& 'C:\Program Files\Blender Foundation\Blender 5.2\blender.exe' -b 'C:\AndreaG\contentCreator\BlenderAI\doc_luk\doc_luk_v3.blend' --python-exit-code 1 --python '.\tools\render_luk.py' -- --output '.\assets\luk_review'
& 'C:\Program Files\Blender Foundation\Blender 5.2\blender.exe' -b --factory-startup --python-exit-code 1 --python '.\tools\render_quadrupeds.py' -- --species triceratops --output '.\assets\triceratops_review'
& 'C:\Program Files\Blender Foundation\Blender 5.2\blender.exe' -b --factory-startup --python-exit-code 1 --python '.\tools\render_quadrupeds.py' -- --species stegosaurus --output '.\assets\stegosaurus_review'
$species = 'tyrannosaurus','spinosaurus','parasaurolophus','ankylosaurus','brachiosaurus','diplodocus','pachycephalosaurus','dilophosaurus','allosaurus','carnotaurus','iguanodon','deinonychus','styracosaurus','kentrosaurus','amargasaurus','gallimimus','ouranosaurus','heterodontosaurus'
foreach ($name in $species) {
    & 'C:\Program Files\Blender Foundation\Blender 5.2\blender.exe' -b --factory-startup --python-exit-code 1 --python '.\tools\render_species.py' -- --species $name --output ".\assets\${name}_review"
    if ($LASTEXITCODE -ne 0) { throw "Render fallito: $name" }
}
```

I comandi rifiutano destinazioni esistenti. Controllare i risultati prima
di sostituire manualmente gli asset, conservandone una copia. Non e' stata
trovata una licenza esplicita per il modello sorgente di Luk; prima di una
distribuzione verificare i diritti del modello e dei concept di riferimento.

### Raptor Blender: provenienza e riproduzione

I 16 PNG RGBA `assets/raptor_blender` (256 x 256, 683.911 byte complessivi)
derivano dal modello locale
`C:\AndreaG\contentCreator\BlenderAI\velociraptor\velociraptor.blend`,
SHA-256 `148eac9cea762de2231ddfb3dcbde31d0362366d3b2c10f46dad878b1920a242`.
Il README della sorgente descrive il modello come
interpretazione cartoon ispirata a `concept\velociraptor-keyed.png`: non
e' stata trovata una licenza esplicita nella cartella del modello o nella
radice di BlenderAI. Il riuso qui e' limitato al progetto dell'utente; prima
di distribuire gli asset occorre verificare diritti e licenze del modello e
del concept, senza presumere che siano liberamente redistribuibili.

Lo script `tools\render_raptor.py` apre il modello senza salvarlo, nasconde
il pavimento e renderizza in Blender 5.2.2 LTS con EEVEE e trasparenza.
La camminata si ispira ai controlli e ai valori dello script
`BlenderAI\inseguimento_velociraptor\crea_scena.py`; il modello originale
non contiene azioni di animazione. Attesa e cattura sono nuove pose
procedurali provvisorie, non animazioni gia' presenti: il rig usa parti
rigide. La cattura rappresenta un acquietamento, senza rete animata.
Sono quattro pose di attesa, sei di movimento e sei di cattura. Il gioco
usa una cornice comune per evitare salti dovuti al ritaglio, memorizza le
immagini gia' scalate e specchiate e non usa Blender sul Pi.

Per ripetere il render sul PC, dalla cartella `DynoCatcher`, scegliere un
nome di output **nuovo**:

```powershell
& 'C:\Program Files\Blender Foundation\Blender 5.2\blender.exe' -b 'C:\AndreaG\contentCreator\BlenderAI\velociraptor\velociraptor.blend' --python-exit-code 1 --python '.\tools\render_raptor.py' -- --output '.\assets\raptor_blender_review'
```

Il comando si interrompe se la cartella di destinazione esiste; non salva
modifiche al `.blend`. Controllare i PNG prodotti prima di sostituire
manualmente quelli in `assets\raptor_blender`, conservandone una copia.
La resa puo' variare fra versioni Blender e schede grafiche.

DynoArena e DynoRush sono stati esaminati come riferimento: entrambi usano
Pygame; DynoArena implementa tempi di attacco, IA e collisioni, ma il suo
combattimento e' centrato su danni e piu' nemici. Questo prototipo usa regole
autonome e non importa codice dai giochi vicini. L'audio procedurale si ispira
all'approccio dei loro sound manager, ma usa librerie Python standard anziche'
NumPy. Il TODO locale conserva il testo ricevuto dal Raspberry e aggiunge le attivita'
di allineamento. La versione precedente con gli sprite delle 20 specie e'
stata trasferita per la prova; l'allineamento completo come backup rimane da
verificare. La nuova IA e le pozioni non sono state trasferite da questa
sessione.

Per eseguire i test nella cartella del progetto:

```bash
python -m unittest discover -s tests
```
