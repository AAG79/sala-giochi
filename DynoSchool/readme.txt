Ruolo: Agisci come un esperto Senior Game Developer e Game Designer specializzato in giochi educativi per bambini e sviluppo su Raspberry Pi.

Obiettivo: Creare il prototipo giocabile (Proof of Concept) di un videogioco 2D, vista dall'alto (top-down zenithale), sviluppato in Python utilizzando la libreria Pygame Zero (ideale per Raspberry Pi per la sua semplicità e prestazioni). Il gioco deve essere ottimizzato per funzionare su un Raspberry Pi 3 o 4 con controller USB/Bluetooth collegati.

1. Specifiche Tecniche e Titolo
Titolo del Gioco: DynoSchool

Linguaggio: Python 3

Libreria Grafica: Pygame Zero (pgzero)

Piattaforma Target: Raspberry Pi OS (Raspbian)

Risoluzione: 1280x720 (HD Ready), finestra adattabile allo schermo.

Input: Supporto nativo per 2 controller USB generici (es. tipo SNES o Xbox) tramite la gestione degli eventi di Pygame.

2. Descrizione del Concetto e Target
"DynoSchool" è un gioco cooperativo (couch co-op) progettato per due giocatori. L'obiettivo è insegnare divertendosi. Il target è costituito da bambini di età inferiore ai 10 anni. La grafica deve essere colorata, stile "cartoon" amichevole, con personaggi grandi e chiari e un'interfaccia utente (UI) molto semplice e priva di testo complesso, basata su icone e simboli.

3. I Protagonisti e Mondo di Gioco
Giocatore 1: Un piccolo dinosauro verde, amichevole, con un cappellino da esploratore.

Giocatore 2: Un piccolo dinosauro blu, con un fiocco o uno zainetto.

Mondo di Gioco: Una scuola elementare preistorica a labirinto. I livelli sono composti da "stanze" (scena singola, no scorrimento). Il pavimento è in assi di legno, le pareti sono decorate con disegni rupestri stilizzati e l'arredamento include banchi scolastici, lavagne, e armadietti.

4. Meccaniche di Gameplay Principali
Movimento: Entrambi i giocatori si muovono contemporaneamente nelle 4 direzioni (Su, Giù, Sinistra, Destra) all'interno della stanza. Il movimento deve essere fluido e non a scatti. I giocatori NON possono attraversare le pareti o gli ostacoli (muri invisibili).

Cooperazione: I due dinosauri devono lavorare insieme per completare la stanza prima che il tempo scada.

5. Struttura dei Livelli e Obiettivi Educativi
Il gioco è diviso in livelli (stanze). Ogni livello ha un obiettivo specifico che cambia dinamicamente. L'architettura del codice deve prevedere un sistema modulare per caricare le definizioni dei livelli.

Tipi di Livello (Modalità di Gioco)
A. Caccia alle Lettere (Ortografia Base):

Obiettivo: Nella stanza sono sparse lettere dell'alfabeto (rappresentate da oggetti 3D stilizzati e colorati, grandi e luminosi) e un'icona che rappresenta un oggetto (es. un disegno di un "SOLE").

Azione: I due giocatori, muovendosi, toccano le lettere per raccoglierle. Le lettere raccolte appaiono in un apposito slot nell'UI in alto. L'obiettivo è raccogliere le lettere giuste nell'ordine corretto per comporre la parola "SOLE". Una volta completata la parola, la porta della stanza si apre.

B. Caccia ai Colori (Associazione):

Obiettivo: Nella stanza sono presenti tre "secchi di vernice magici" (Rosso, Blu, Giallo) e tre oggetti grigi (es. una mela, un'auto, una banana).

Azione: I giocatori devono toccare prima il secchio del colore desiderato (es. Rosso), e poi l'oggetto corrispondente (es. Mela) per colorarlo. L'obiettivo è colorare tutti e tre gli oggetti correttamente.

C. Risoluzione Matematica (Calcolo Semplice):

Obiettivo: Nella stanza appare una lavagna con un'operazione semplice (es. "2 + 3 = ?"). Sparse nella stanza ci sono le possibili risposte numeriche (es. 1, 5, 8).

Azione: I giocatori devono spingere (camminando contro) il blocco con la risposta corretta (il numero "5") sopra un'apposita piattaforma circolare sotto la lavagna. Se la risposta è corretta, si passa al livello successivo.

6. Interfaccia Utente (UI) e Grafica
Stile Grafico: Pixel art 32x32 o 64x64, pulita e colorata. I dinosauri sono grandi circa 2x2 tile.

UI in Alto:

Timer visivo (una barra che si svuota o un orologio digitale grande).

Slot per le lettere raccolte (livello A).

Contatore obiettivi completati (es. "2 / 3 Oggetti Trovati" per il livello C).

Punteggio condiviso dei due giocatori.

Feedbacks:

Effetti sonori "plop" quando si raccolgono oggetti.

Effetti visivi (particelle brillanti) quando si completa un obiettivo.

Musica di sottofondo allegra e loopabile.

7. Requisiti per il Codice Python (Pygame Zero)
Chiedo di strutturare il codice in modo pulito, usando classi e funzioni ben definite:

Gestione Asset: Caricare immagini (Actor in pgzero) e suoni (sound) all'avvio.

Classe Player: Gestisce la posizione, l'animazione (frame di camminata), e il riferimento al joypad specifico (controller_id o pygame.joystick).

Classe Level: Contiene la mappa della stanza (matrice), gli oggetti collezionabili (liste di Actor), e la logica di vittoria della stanza.

Ciclo di Gioco (update):

Leggere l'input dei due joypad (pygame.joystick.get_count(), joystick.get_button(), joystick.get_hat() o get_axis()).

Aggiornare la posizione dei giocatori verificando le collisioni con le pareti (collisione rettangolare semplice) e con gli oggetti.

Gestire la raccolta degli oggetti.

Aggiornare il timer.

Rendering (draw):

Disegnare lo sfondo.

Disegnare i giocatori e gli oggetti.

Disegnare l'UI.