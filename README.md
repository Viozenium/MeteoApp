# Meteo App

## Italiano

Questa applicazione Python permette di cercare qualsiasi città del mondo e visualizzarne il meteo corrente, le previsioni orarie e quelle giornaliere, tramite un'interfaccia grafica semplice e personalizzabile.

### Descrizione
L'applicazione utilizza una GUI realizzata con Tkinter per consentire all'utente di:
- Cercare una città qualsiasi tramite il servizio di geocoding gratuito di Open-Meteo, oppure selezionarne una rapidamente tra le città preferite (Roma, Tokyo, New York).
- Visualizzare il meteo corrente (temperatura, percepita, umidità, vento) e le previsioni nelle ore e nei giorni successivi, mostrate in tabelle.
- Cambiare l'aspetto dell'app tra tre temi (Chiaro, Scuro, Colorato) tramite tre pulsanti dedicati.
- Aprire una finestra "Info" con i miei dettagli, il link GitHub e l'attribuzione dei dati a Open-Meteo, che adotta automaticamente i colori del tema attivo.

Il modulo `core/api.py` recupera i dati tramite le API gratuite di Open-Meteo (geocoding + forecast), gestendo cache e retry automatici per migliorare affidabilità e prestazioni.
Le chiamate di rete vengono eseguite in thread separati, così l'interfaccia non si blocca durante il caricamento.

### Funzionalità principali
- Ricerca di qualsiasi città del mondo, senza elenco fisso
- Città preferite come scorciatoie rapide
- Meteo corrente + previsioni orarie e giornaliere in tabelle
- Tre temi grafici selezionabili a runtime
- Finestra "Info" con stile coerente al tema attivo
- Cache delle richieste API per ridurre le chiamate
- Gestione degli errori (dati non disponibili, problemi di rete)
- Codice organizzato secondo il principio di Separazione dei Compiti (vedi sezione "Struttura del progetto")

### Struttura del progetto
```
meteo_app/
├── .env.example                 # esempio di configurazione (facoltativa)
├── pyproject.toml               # metadati, dipendenze e comando meteo-app
├── main.py                      # punto di ingresso
├── core/                        # configurazione e accesso ai servizi esterni
│   ├── config.py                # legge .env, espone le costanti e la versione
│   └── api.py                   # chiamate HTTP a Open-Meteo
├── data/                        # dati statici dell'app
│   ├── themes.py                # palette colori dei 3 temi
│   └── weather_codes.py         # mappatura codici meteo WMO -> testo/icona
├── ui/                          # interfaccia grafica
│   ├── app.py                   # composition root: assembla widget, styling e controller
│   ├── widgets.py               # costruzione dei widget (nessuna logica di business)
│   ├── controller.py            # orchestrazione: collega core.api ai widget
│   ├── styling.py               # applicazione dei temi grafici
│   └── info_window.py           # finestra Info / About
└── tests/                       # test automatici (pytest)
    ├── conftest.py              # stub di widget/thread condivisi dai test
    ├── test_weather_codes.py
    ├── test_api.py
    ├── test_config.py
    └── test_controller.py
```

### Requisiti
1. Python 3.11 o superiore
2. Connessione internet attiva per il recupero dei dati meteo

#### Librerie necessarie
- tkinter (inclusa di default)
- requests
- requests-cache
- retry-requests
- python-dotenv

### Configurazione (file `.env`)
Il file `.env` è facoltativo e non è incluso nel repository: senza, l'app usa i valori predefiniti. Per personalizzarla, copia `.env.example` in `.env` e modifica i valori. Se un numero non è valido viene usato il suo valore predefinito.

- `CACHE_EXPIRATION`               -> durata cache in secondi (default: 3600)
- `RETRY_COUNT`                    -> numero tentativi in caso di errore (default: 3)
- `BACKOFF_FACTOR`                 -> ritardo tra i retry (default: 0.3)
- `DEFAULT_THEME`                  -> tema all'avvio: chiaro / scuro / colorato (default: chiaro). Aggiornato automaticamente in `.env` ogni volta che si cambia tema dai pulsanti, senza bisogno di modificarlo a mano
- `WINDOW_WIDTH`, `WINDOW_HEIGHT`  -> dimensioni iniziali della finestra (default: 1100x750)
- `FORECAST_DAYS`                  -> giorni di previsione richiesti all'API (default: 6)
- `HOURLY_HOURS_SHOWN`             -> ore mostrate nella tabella oraria (default: 8)
- `GEOCODING_RESULTS_LIMIT`        -> numero massimo di risultati nella ricerca città (default: 8)
- `GEOCODING_LANGUAGE`             -> lingua dei risultati di ricerca (default: it)

### Utilizzo
```bash
pip install -e .
python main.py
```
Dopo l'installazione l'app si può avviare anche con il comando `meteo-app`.

### Test
La logica di `core/api.py`, `core/config.py` e `ui/controller.py` è coperta da test automatici (pytest), che girano su stub e non richiedono un display grafico né una connessione di rete:
```bash
pip install -e ".[test]"
python -m pytest
```

### Note
- Le ricerche e i caricamenti meteo girano in thread separati per non bloccare l'interfaccia.
- In caso di errore di rete, i dati già visualizzati non vengono alterati e viene mostrato un messaggio descrittivo.
- Se i dati provengono dalla cache, la barra di stato indica quando sono stati scaricati.

### Motivazione
Questo progetto nasce dall'esigenza di avere un'app meteo semplice ma ben strutturata, capace di cercare qualsiasi città senza dover modificare il codice ogni volta.

---

## English

This Python application lets you search for any city in the world and view its current weather, hourly forecast, and daily forecast, through a simple and customizable graphical interface.

### Description
The application uses a Tkinter-based GUI to let the user:
- Search for any city via Open-Meteo's free geocoding service, or quickly pick one from the favorite cities (Rome, Tokyo, New York).
- View current weather (temperature, feels-like, humidity, wind) and upcoming hourly/daily forecasts, shown in tables.
- Switch the app's appearance between three themes (Light, Dark, Colored) using three dedicated buttons.
- Open an "Info" window with my details, a GitHub link and the Open-Meteo data attribution, automatically styled to match the active theme.

The `core/api.py` module fetches data through Open-Meteo's free APIs (geocoding + forecast), handling caching and automatic retries to improve reliability and performance.
Network calls run on separate threads so the UI never freezes while loading.

### Main features
- Search for any city worldwide, no fixed list
- Favorite cities as quick shortcuts
- Current weather + hourly and daily forecast tables
- Three runtime-switchable themes
- "Info" window styled consistently with the active theme
- Request caching to reduce API calls
- Error handling (unavailable data, network issues)
- Code organized following the Separation of Concerns principle (see "Project structure")

### Requirements
1. Python 3.11 or later
2. Active internet connection to fetch weather data

#### Required libraries
- tkinter (included by default)
- requests
- requests-cache
- retry-requests
- python-dotenv

### Configuration
The `.env` file is optional and not included in the repository: without it, the app uses its default values. To customize it, copy `.env.example` to `.env` and edit the values. Invalid numbers fall back to their default.

### Usage
```bash
pip install -e .
python main.py
```
Once installed, the app can also be started with the `meteo-app` command.

### Tests
`core/api.py`, `core/config.py`, and `ui/controller.py` logic is covered by automated tests (pytest), running against stubs with no display or network connection required:
```bash
pip install -e ".[test]"
python -m pytest
```

### Notes
- Searches and weather lookups run on separate threads to keep the UI responsive.
- On network errors, the data already on screen is left unchanged and a descriptive message is shown.
- When data comes from the cache, the status bar shows when it was downloaded.

### Motivation
This project was born out of the need for a simple but well-structured weather app, able to search any city without ever touching the code again.

---

## FAQ

1) **Si può migliorare?**
   Sì, in molti modi: unità di misura alternative (°F), grafici delle temperature, salvataggio delle ultime ricerche, notifiche meteo.

2) **Perché questa app?**
   L'origine iniziale di questa app deriva da un progetto di Generation Italy: AI Training for Software Developer Graduates v2.

3) **È generata da IA?**
   No, almeno inizialmente, i file `weather_codes.py` e `.env` sono generati da IA.
   Il README invece è scritto parzialmente con l'aiuto dell'IA.

4) **In che senso?**
   Avevo già sviluppato in passato un'app meteo.
   Questo progetto nasce dall'unione di codice proveniente da più progetti, poi riorganizzato, ampliato (ricerca città, temi, finestra Info) e suddiviso in più file.

5) **Che prompt hai usato?**
   Nessun prompt unico, una serie di richieste incrementali, una per ogni miglioramento (configurazione via `.env` e codifica `weather_codes.py`, fix di bug).

6) **Come funziona il codice?**
   L'applicazione va avviata tramite `main.py`, che assembla i pacchetti `core` (configurazione e API), `data` (temi e codici meteo) e `ui` (widget, styling, controller e finestra Info).

7) **Ci sono bug noti?**
   Il problema del processo "fantasma" rimasto attivo in console dopo la chiusura, presente nelle prime versioni, è stato risolto dalla v1.1.0.
   Al momento non ci sono bug noti.

8) **Hai intenzione di sistemare eventuali bug futuri?**
   Sì: a differenza dei primi prototipi, qui il codice è organizzato per responsabilità (SoC), quindi è più semplice da mantenere e correggere.

9) **Perché la UI?**
   Generalmente sviluppo applicazioni pensate per essere distribuite come eseguibili.

---

## Changelog

### v2.2.0
- Aggiunta la barra di scorrimento ai risultati della ricerca, che possono essere più di quelli visibili
- I risultati si aprono anche con Invio, oltre che con il doppio clic; il primo è già selezionato
- La tabella "Prossimi giorni" mostra anche la data (es. "Ven 24/07")
- Aggiunta l'attribuzione dei dati a Open-Meteo nella finestra "Info"

### v2.1.1
- Corretti i messaggi di errore di rete, che non venivano mai mostrati: l'app restava ferma su "Caricamento..." o "Ricerca in corso..."
- Corretta la sovrapposizione di richieste ravvicinate: due ricerche mescolavano i risultati (aprendo la città sbagliata) e, cliccando due città di seguito, poteva restare visibile la prima. Ora conta solo l'ultima richiesta
- Corretto il comando `meteo-app`, che andava in errore all'avvio
- La barra di stato indica quando i dati provengono dalla cache e quando sono stati scaricati, invece di mostrare sempre l'ora attuale
- La cache viene salvata sempre nella cartella dell'app (accanto a `.env`), non più in quella di avvio; se il file non è utilizzabile viene usata la memoria
- Un numero mancante o non valido in `.env` non blocca più l'avvio: viene usato il valore predefinito
- Se il tema non può essere salvato, l'app lo segnala nella barra di stato
- La tabella "Prossime ore" non mostra più ore già passate quando non ce ne sono altre disponibili
- I valori mancanti vengono mostrati come `--` invece di `None`
- Le intestazioni delle tabelle restano leggibili al passaggio del mouse
- L'altezza minima della finestra si adatta al contenuto e la barra di stato resta sempre visibile
- La finestra "Info" si può aprire anche da sola (`python ui/info_window.py`)
- `.env` non è più incluso nel repository, perché l'app lo riscrive a ogni cambio tema: al suo posto c'è `.env.example`
- La versione è ora definita solo in `core/config.py`, da cui la legge anche `pyproject.toml`
- Aggiunti test di regressione per i bug corretti

### v2.1.0
- Aggiunta una suite di test automatici (pytest) per `core/api.py`, `core/config.py` e `ui/controller.py`, basata su stub e senza bisogno di display o rete (cartella `tests/`)
- Il tema scelto viene ora salvato automaticamente in `.env` (`DEFAULT_THEME`) ad ogni cambio, senza doverlo più modificare a mano per renderlo persistente al riavvio
- Rimosso il contorno tratteggiato di focus sui pulsanti dei temi (comportamento di default di ttk, non necessario su pulsanti pensati per il solo click)
- Corretto un bug nella tabella "Prossime ore": le ore da mostrare venivano calcolate confrontando l'orario locale della macchina con l'orario locale della città cercata, causando ore sbagliate o mancanti quando i due fusi orari differivano
- Refactoring strutturale: il codice, prima suddiviso in più file allo stesso livello, è ora organizzato in pacchetti per responsabilità (`core/` per configurazione e API, `data/` per temi e codici meteo, `ui/` per l'interfaccia)
- `ui.py` (che mescolava costruzione dei widget, styling e logica di caricamento dati) è stato scomposto in `ui/widgets.py` (costruzione widget), `ui/styling.py` (applicazione temi) e `ui/controller.py` (orchestrazione ricerca/caricamento meteo), con `ui/app.py` come composition root
- `info.py` rinominato in `ui/info_window.py`; autore e versione ora letti da `core/config.py` invece di essere duplicati

### v2.0.0
- Aggiunti 3 temi grafici (Chiaro, Scuro, Colorato)
- Dimensione di default della finestra aumentata (1100x750, configurabile via `.env`)
- La finestra "Info" ora adotta automaticamente i colori del tema attivo nell'app principale
- Architettura a più file consolidata e documentata (vedi "Struttura del progetto")
- Aggiunta la barra di ricerca città con geocoding gratuito (Open-Meteo Geocoding API), al posto della lista fissa di città
- Aggiunta la visualizzazione di meteo corrente, previsioni orarie e giornaliere in tabelle, al posto del semplice log testuale
- Aggiunta la finestra "Info / About" con autore, versione e link GitHub
- Selettore del tema convertito da menu a tendina a 3 pulsanti rapidi (☀ Chiaro / 🌙 Scuro / 🎨 Colorato), per evitare l'effetto "tendina selezionata"
- Refactoring completo: codice suddiviso in più file seguendo il principio di Separazione dei Compiti (`config.py`, `weather_codes.py`, `themes.py`, `api.py`, `ui.py`, `main.py`)
- Tutte le costanti di configurazione spostate in `config.py`, caricate da `.env`

### v1.1.0
- File `.env` ampliato con nuove variabili (dimensioni finestra, tema di default, durata previsioni, ecc.)
- Risolto il bug del processo "fantasma" rimasto attivo in console dopo la chiusura della finestra in modalità standalone
- Le chiamate di rete ora girano in thread separati per non bloccare la UI
- Rimosse le dipendenze da `pandas` e `openmeteo-requests`; le chiamate API ora usano direttamente `requests`

### v1.0.0
- Prima versione: interfaccia Tkinter minimale con log testuale e 3 città fisse (Roma, Tokyo, New York)
- Recupero dati meteo tramite la libreria `openmeteo-requests`, con cache (`requests-cache`) e retry (`retry-requests`)