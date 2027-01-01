# Corrente — piano d'azione

> Documento vivo. Ultimo aggiornamento: 6 ottobre 2026.
> Chi lavora al progetto (anche una nuova sessione di Claude) legge questo file **prima** di fare qualsiasi cosa.

## 1. In una frase

**Corrente** è un'integrazione gratuita e open source per Home Assistant che porta **prezzi e tariffe
dell'elettricità di Italia e Svizzera** dentro la casa. Mostra quanto costa l'energia adesso, quando
conviene accendere gli elettrodomestici e quanto si è risparmiato.

## 2. Perché questo prodotto (in breve)

Viene dall'ascolto di mercato del 5–6 ottobre 2026: circa 47.000 post Reddit, il forum ufficiale,
il mercato italiano e svizzero e i venditori a pagamento.

- **Pannelli e dashboard generiche sono un campo saturo.** Da giugno 2026 escono decine di progetti
  quasi identici, molti fatti con l'AI. Lì non avremmo un vantaggio difendibile.
- **Svizzera:** le tariffe dinamiche (EKZ, CKW, BKW, Groupe E) hanno 4–5 integrazioni minuscole
  (0–3 stelle), ognuna per un solo fornitore. Per il **Ticino (AIL, AEM, SES) non esiste niente**.
- **Italia:** per il prezzo PUN esiste un'integrazione buona (pun_sensor, circa 150 stelle). Per il
  contatore **Chain2 / Open Meter** non c'è nessun progetto, e manca una guida italiana completa.
- **Il valore è concreto:** fa risparmiare soldi. Dal 2026 in Svizzera l'energia immessa in rete è
  pagata al prezzo di mercato trimestrale, sceso fino a circa 3 cent/kWh, mentre comprarla costa
  circa 27,7 cent/kWh. Consumare in casa al momento giusto vale molto.
- **Il nostro vantaggio:** lingua italiana, sede in Ticino, conoscenza di tariffe e bollette locali.

**Il compromesso, accettato:** il mercato è più piccolo (centinaia di utenti paganti, non migliaia),
ma possiamo diventare il riferimento nella nicchia.

## 3. Decisioni prese (6 ottobre 2026)

| # | Decisione | Scelta |
|---|---|---|
| 1 | Faccia pubblica | Repo sull'account personale **MichaelPito** (niente organizzazione). Il marchio è il nome del progetto, Corrente. Nessun dato personale oltre al nome utente GitHub. |
| 2 | Nome | **Corrente** (scelto da Claude, approvato dall'owner). Repo `ha-corrente`, dominio integrazione `corrente`. |
| 3 | Lingua | Codice e documentazione principale in **inglese**; interfaccia tradotta in IT/DE/FR/EN; guide anche in italiano. |
| 4 | Trasparenza AI | Si dichiara apertamente che il progetto è sviluppato con Claude. |
| 5 | Altri progetti | Snello, Beasts Off Duty e Jenny **restano attivi** (decisione dell'owner). |
| 6 | Donazioni | Link **Buy Me a Coffee** (`buymeacoffee.com/michaelpito`) su tutto il materiale gratuito, dal primo rilascio. |
| 7 | Suggerimenti | **Modulo per richiedere modifiche e suggerimenti** incluso nel prodotto (vedi §6). |

## 4. Il prodotto

### 4.1 Componenti
1. **Integrazione** (Python, custom component `corrente`, installabile da HACS)
   - Configurazione guidata dall'interfaccia, senza YAML: paese → fornitore/zona → tipo di contratto.
   - Sensori:
     - prezzo attuale;
     - fascia attuale (IT: F1/F2/F3; CH: alta/bassa tariffa o prezzo dinamico);
     - prossima finestra economica;
     - costo di oggi e del mese;
     - risparmio stimato.
   - Eventi e attributi pensati per le automazioni ("adesso conviene").
2. **Card per la dashboard** (Lovelace, JavaScript)
   - Prezzo adesso, linea delle prossime 24 ore, "momento migliore per accendere".
   - Discreta, leggibile anche da chi in casa non è appassionato.
3. **Blueprint di automazione**
   - Avvia lavatrice, lavastoviglie o boiler nella finestra più economica.
   - Usa l'eccedenza del fotovoltaico.
   - Avvisa quando il prezzo sale.
4. **Guide** (EN + IT, poi DE): installazione, scelta del contratto, contatore Chain2 / Open Meter,
   lettura del contatore svizzero.

### 4.2 Fonti di dati (tutte da verificare nella settimana 1)

| Paese | Fonte | Cosa | Stato |
|---|---|---|---|
| IT | GME (Gestore Mercati Energetici) | PUN Index / prezzi zonali orari e al quarto d'ora | Da verificare: termini d'uso, formato, stabilità |
| IT | Calendario | Fasce F1/F2/F3 con festività nazionali | Regole note: F1 lun–ven 8–19; F2 lun–ven 7–8 e 19–23, sab 7–23; F3 il resto, domeniche e festivi |
| IT | Contratto utente | Prezzo fisso, PUN + spread, prezzo per fascia | Inserito dall'utente nella configurazione |
| CH | ElCom (dati aperti) | Tariffe di tutti i gestori, per comune (Ticino incluso) | Da verificare: API/LINDAS, aggiornamento annuale |
| CH | EKZ, CKW, BKW / SmartGridready, Groupe E | Tariffe dinamiche (anche al quarto d'ora) | Da verificare: API pubbliche, chiavi, termini |
| CH | AIL, AEM, SES (Ticino) | Tariffe locali | Probabilmente solo da ElCom o pubblicate: da verificare |

Regola: **nessuna fonte non ufficiale o con termini che vietano il riuso.** Se una fonte manca,
la tariffa si può inserire a mano.

### 4.3 Cosa resta fuori (per ora)
- Lettura diretta dei contatori via hardware: per ora solo guide. Si valuta più avanti.
- Gas, acqua, altri paesi.
- Qualsiasi servizio cloud nostro: tutto gira in locale, in casa dell'utente.

## 5. Modello economico

1. **Gratis e open source:** integrazione, card, blueprint base, guide. Licenza MIT.
2. **Donazioni dal primo giorno:** link **Buy Me a Coffee** in README, pagine della documentazione,
   pulsante "Sponsor" di GitHub e un piccolo link discreto (disattivabile) nelle opzioni della card.
3. **Più avanti, solo se il progetto prende piede (da febbraio 2027):** abbonamento sostenitori
   **"Corrente Pro"** a 4–5 €/mese:
   - ottimizzazione automatica dei carichi;
   - report mensile dei risparmi;
   - temi della card;
   - assistenza prioritaria scritta.
4. **Link affiliati**, dichiarati, per l'hardware consigliato nelle guide (contatori, gateway, Shelly).

## 6. Modulo per richiedere modifiche e suggerimenti

Obiettivo: chiunque deve poter chiedere una modifica in meno di un minuto, anche senza essere
esperto. Le richieste diventano la roadmap pubblica.

1. **Moduli guidati su GitHub** (Issue Forms), già pronti in `.github/ISSUE_TEMPLATE/`:
   - 🐞 *Segnala un problema*: versione, paese, fornitore, cosa succede e cosa ti aspettavi;
   - 💡 *Suggerisci una modifica o un'idea*: cosa vorresti, perché, quanto è importante per te;
   - 🏷️ *Aggiungi il mio fornitore o la mia tariffa*: paese, gestore, comune, link alla tariffa.
2. **Link "Suggerisci una modifica" dentro il prodotto:** nelle opzioni dell'integrazione e nella card.
   Apre il modulo giusto già compilato con versione e paese.
3. **Modulo senza account GitHub** (dal lancio): un modulo web semplice (per esempio Tally) per chi non
   ha GitHub. Ogni risposta viene riportata da Claude come richiesta su GitHub, senza dati personali.
4. **Gestione:** ogni settimana una sessione automatica di Claude legge le richieste nuove, le
   etichetta (bug / idea / fornitore / domanda), risponde e aggiorna la roadmap. L'owner viene
   chiamato solo per decisioni di prodotto.
5. **Roadmap pubblica:** una sezione in `docs/ROADMAP.md`. Le idee più richieste salgono in cima.

## 7. Calendario

| Periodo | Cosa | Chi |
|---|---|---|
| **6–12 ott** | Repo creata; struttura del progetto; controlli automatici (hassfest, validazione HACS); verifica di tutte le fonti dati (§4.2). | Owner: 2 minuti per creare la repo. Claude: tutto il resto. |
| **13–26 ott** | Integrazione v0.1: Italia (PUN + fasce + contratto) e Svizzera (tariffe ElCom per tutti i gestori, Ticino incluso). Test automatici. | Claude |
| **27 ott – 2 nov** | Card v0.1, traduzioni IT/DE/FR/EN, guida di installazione, screenshot e GIF automatici. | Claude |
| **3–9 nov** | Test sulla casa dell'owner (circa 30 min, Home Assistant in macchina virtuale) e correzioni. Modulo senza account. | Owner: circa 30 min. Claude: correzioni. |
| **~17–20 nov** | **Lancio pubblico** v0.1: release su GitHub, richiesta di inserimento nello store HACS, post pronti da copiare (forum HA, r/homeassistant, Telegram inDomus, forum.fibra.click). | Owner: copia e incolla dei post (circa 10 min). Claude: tutto il resto. |
| **Dic – gen** | Una versione ogni 2 settimane. v0.2: tariffe dinamiche svizzere. v0.3: costo per apparecchio + guida Chain2 / Open Meter. v0.4: blueprint fotovoltaico e spostamento carichi. | Claude |
| **Feb 2027** | Se i numeri lo giustificano (§8): Corrente Pro e account pagamenti (Lemon Squeezy). | Owner: circa 45 min di account. Claude: il resto. |
| **Fine mar 2027** | **Punto di decisione**: raddoppiare, correggere o chiudere. | Insieme |

### Stato di avanzamento
- **6 ottobre 2026** (in anticipo sul calendario):
  - ✅ Italia: fasce F1/F2/F3 e contratti a prezzo fisso.
  - ✅ Svizzera v0.1 completa: comune → gestore via ElCom → file tariffe del gestore, fasce, voci nazionali, IVA, ricerca a cascata del file, link manuale, sensori, cambio d'anno automatico. Provata dal vivo su Lugano, Mendrisio, Massagno e Zurigo.
  - 68 test.
  - **Prossimi pezzi, in ordine:**
    1. card per la dashboard (prezzo ora, prossime 24 ore, momento migliore);
    2. sensore "prossima finestra economica" per Italia e Svizzera;
    3. guida di installazione e README completi con screenshot;
    4. PUN Index GME (dopo conferma dell'owner sulle regole d'uso, vedi FONTI-DATI);
    5. modifica delle tariffe svizzere dalle opzioni;
    6. tariffe dinamiche svizzere (v0.2).

- **7 ottobre 2026** (prima sessione automatica):
  - ✅ momento migliore per avviare (2 ore) e andamento del prezzo nelle prossime 36 ore;
  - ✅ card per la dashboard, caricata da sola dall'integrazione, provata in Chromium (screenshot in `docs/images`);
  - ✅ README completo e guida in italiano;
  - ✅ cambio di tariffa svizzera dalle opzioni;
  - ✅ costo di oggi e del mese dal contatore dell'utente;
  - ✅ durata dell'apparecchio scelta dall'utente; blueprint "avvia l'apparecchio al momento migliore";
  - ✅ **correzione**: voci nazionali svizzere verificate per gestore con ElCom (prima EKZ era gonfiato del 13% circa);
  - ✅ kit di lancio (`docs/LANCIO.md`);
  - 90 test.
  - ✅ **PUN** (decisione dell'owner nel pomeriggio: download GME come pun_sensor): contratti "PUN o zona + spread", prezzi al quarto d'ora di oggi e domani, un download al giorno; 102 test.
  - **Prossimi pezzi:**
    1. tariffe dinamiche svizzere (v0.2), con la stessa verifica delle voci nazionali;
    2. icona e logo per l'elenco ufficiale (repo `home-assistant/brands`);
    3. modulo per le richieste senza account GitHub;
    4. versione v0.1.0 e note di rilascio.

- **8 ottobre 2026** (sessione automatica; git sbloccato dall'owner a metà mattina):
  - ✅ **tariffe dinamiche svizzere** (in anticipo: erano previste per dicembre) dalle API dei gestori, formati 2026 e 2027; provate dal vivo con EKZ (media del giorno a 0,1 Rp dal totale ElCom) e Groupe E;
  - ✅ **correzione**: voci nazionali per Groupe E con rete dinamica o a due fasce (prima +2,3 Rp di troppo);
  - ✅ **correzione**: il file BKW (date con l'ora, comuni "#N/A") faceva fallire la lettura di tutte le tariffe BKW;
  - ✅ link "Suggerisci una modifica" nelle opzioni e nella card, con la fonte dei dati in fondo alla card (per il GME è un obbligo); screenshot aggiornati;
  - ✅ icona e logo dentro l'integrazione (cartella `brand/`): da Home Assistant 2026.3 non serve più la richiesta al repo `home-assistant/brands`, quindi una azione in meno per l'owner;
  - 130 test.
  - ✅ modulo per chi non ha GitHub: creato dall'owner con lo script, collegato a README, guida e scelta delle richieste; le risposte si leggono ogni giorno (`docs/MODULO.md`);
  - ✅ **v0.1.0 pubblicata** (release su GitHub con note e `corrente.zip`, avviata da Claude con il pulsante "Run workflow" su richiesta dell'owner: «sì, avviala tu»): versione unica nel codice (test che la confronta con il manifest e il changelog), note di rilascio, release automatica dal tag con lo zip; test anche su Home Assistant 2025.10 (il minimo dichiarato), ora anche su GitHub;
  - 132 test.
  - ✅ **test a casa preparato** (`docs/TEST-A-CASA.md`: VirtualBox, copia di Corrente con Samba, domande, blueprint facoltativo) e **prova generale** di Claude su un Home Assistant vero con interfaccia web e dati reali (Lugano, AIL dinamica, Italia bioraria, PUN). Corretti:
    - la tariffa "dinamica" di AIL rimanda a una pagina web: ora il messaggio dice proprio questo, invece di "riprova più tardi";
    - il prezzo fisso che AIL scrive sulla tariffa dinamica non si somma più a quello dell'API;
    - nomi più corti: "Corrente Lugano" invece della ragione sociale del gestore (`sensor.corrente_lugano_prezzo_attuale`);
  - 134 test.
  - **Prossimi pezzi:**
    1. versione v0.1.1 con queste correzioni, prima del test a casa (in attesa dell'ok dell'owner, chiesto l'8 ottobre);
    2. CKW: tipo `integrated` e file delle tariffe (oggi risponde 403).

- **9 ottobre 2026** (sessione automatica):
  - nessuna richiesta nuova (GitHub e modulo);
  - CKW: il 403 è la verifica anti-bot di Cloudflare; non la aggiriamo (`FONTI-DATI.md`), CKW resta fuori finché non lascia libero il file;
  - ✅ **blueprint "avviso sul prezzo"** (sotto o sopra una soglia, qualsiasi azione), provato in Home Assistant nei test;
  - ✅ **guida "i tuoi consumi in Home Assistant"** (`docs/meter.md`, riassunto nella guida italiana): pinza, Chain 2 / Open Meter, interfaccia cliente svizzera; solo fatti verificati su fonti ufficiali (affermazioni su CKW e Areti tolte perché non verificabili);
  - ✅ card: la riga della fonte ElCom nella lingua di chi guarda (quella del GME resta com'è, la chiedono le sue condizioni);
  - 137 test.
  - ✅ **pagina di stato** per l'owner: <https://claude.ai/artifact/9nKRSNAPchwgitzGPuEMp8> (aggiornata alla fine di ogni sessione);
  - **Prossimi pezzi:**
    1. ✅ v0.1.1 pubblicata il 9 ottobre (ok dell'owner: «sì, pubblica la 0.1.1»);
    2. ✅ blueprint "usa il surplus del fotovoltaico" (12 ottobre, su richiesta dell'owner: «ok, vai avanti con il blueprint del fotovoltaico»);
    3. costo per apparecchio (v0.3).

- **12 ottobre 2026**:
  - ✅ **blueprint "usa il surplus del fotovoltaico"**: acceso quando i pannelli mandano in rete almeno la potenza dell'apparecchio, spento quando la casa torna a comprare; attesa contro le nuvole; sensore in W o kW, con entrambi i segni; facoltativo anche nelle ore a prezzo basso, senza spegnersi per mancanza di sole. Provato in Home Assistant nei test (nuvola passeggera, kW positivi, ore economiche);
  - ✅ **costo per apparecchio** (su richiesta dell'owner: «ok, vai avanti con il costo per apparecchio»): nelle opzioni si scelgono i sensori di energia degli apparecchi con un contatore proprio (prese intelligenti); per ognuno "Costo di oggi — nome" e "Costo del mese — nome", nome preso dalla presa; togliendo l'apparecchio dall'elenco i sensori spariscono. EN/IT/DE/FR;
  - 142 test, anche su Home Assistant 2025.10.
  - **Prossimi pezzi:**
    1. ✅ testi e lista di controllo del lancio aggiornati (`LANCIO.md`): versione 0.2.0, data 17 novembre, post EN/IT con tariffe dinamiche, tre blueprint, costo per apparecchio e modulo;
    2. ✅ v0.2.0 pubblicata il 12 ottobre (ok dell'owner: «sì, pubblica la 0.2.0»);
    3. ✅ screenshot della card in inglese per i post (13 ottobre: `card-ekz-dynamic-en.png`, `card-lugano-en.png`, fatti con la card attuale);
    4. test a casa dell'owner a inizio novembre (`TEST-A-CASA.md`), correzioni come v0.2.x.

- **13 ottobre 2026** (sessione automatica):
  - nessuna richiesta nuova (GitHub e modulo);
  - ✅ screenshot della card in inglese per i post del lancio;
  - ✅ **Home Assistant 2026.10.1** (uscito questo mese, richiede Python 3.14): tutti i test passano, e una prova vera con interfaccia web e dati reali (Lugano, Italia bioraria, PUN) funziona; da oggi GitHub prova ogni modifica su 2026.10 oltre che su 2025.10;
  - ✅ **correzione importante**, trovata nella prova vera: con due o più configurazioni di Corrente (per esempio Svizzera e Italia), dopo un riavvio ne partiva solo una e le altre davano "Impostazione non riuscita". C'era dalla 0.1.0; nessun test lo copriva perché i test aggiungevano una configurazione alla volta. Corretto e coperto da un test nuovo;
  - 143 test, su Home Assistant 2025.10, 2026.2 e 2026.10.
  - **Prossimi pezzi:**
    1. ✅ v0.2.1 pubblicata il 13 ottobre (ok dell'owner: «sì, pubblica la 0.2.1»);
    2. test a casa dell'owner a inizio novembre (`TEST-A-CASA.md`).

- **13 ottobre 2026, pomeriggio** (owner: «ok, vai avanti»):
  - prova di tutte le configurazioni su Home Assistant 2026.10 vero, questa volta con un gestore nuovo: **ewz (Zurigo città e villaggi dei Grigioni)**. Trovati e corretti quattro errori:
    1. Zurigo città: prezzo di circa **3,3 Rp/kWh troppo alto** (+11%): ewz include già le voci nazionali e Corrente le aggiungeva; il controllo con ElCom ora funziona anche con sole tariffe di rete giorno/notte;
    2. la domenica intera (finestra a sé nel file ewz) si sommava alla tariffa notturna;
    3. la tariffa notturna partiva un minuto prima (ewz scrive "06:00–21:59");
    4. i **suggerimenti nella configurazione**: a Zurigo venivano proposti rete e tributi di un villaggio dei Grigioni, a EKZ una rete per aziende (e non la rete dinamica con l'energia dinamica). Ora la proposta usa i dati del file (dinamica, clientela, comune o cantone, tariffa standard) e i tributi del proprio comune;
  - controllato che AIL, AIM, AMB e Groupe E restano come prima (stessi suggerimenti, stessi prezzi);
  - ✅ **prova con i gestori delle città più grandi** (ewz, EKZ, SIG, SiL, ewb, San Gallo, Winterthur, OIKEN, Viteos, Groupe E), confrontando il prezzo con il totale ElCom: ora tutti entro circa ±1,5 Rp. Corretti: San Gallo (rete contata due volte), Losanna (5 tributi su 6 mancanti), suggerimenti controllati con i dati ElCom; i tributi possono essere più d'uno. Limite noto: Losanna tariffa DUO (vedi `FONTI-DATI.md`);
  - ✅ **EKZ**: la tariffa standard per le case ("Erneuerbar", prezzo d'inverno e d'estate) non si poteva scegliere ("mancano le finestre orarie"), dalla 0.1.0: un controllo pensato per un file AMB difettoso la scartava. Corretto;
  - 167 test, su Home Assistant 2025.10, 2026.2 e 2026.10.
  - **Prossimi pezzi:**
    1. versione v0.2.2 con queste correzioni: **serve l'ok dell'owner** (non tocca il test a casa in Ticino, ma Zurigo è il comune più grande);
    2. stessa prova con altri gestori (BKW, Romande Energie, Groupe E per comune, CKW e IWB appena il file è leggibile);
    3. GIF della configurazione per README e post.

- **14 ottobre 2026** (sessione automatica):
  - nessuna richiesta nuova (GitHub e modulo);
  - ✅ **prova estesa**: 31 gestori e comuni in 22 cantoni confrontati voce per voce con ElCom (energia, rete, tributi). Tributi ora entro 0,3 Rp in tutti i 32 casi, rete entro circa 0,5 Rp. Corretti: Thun (voci nazionali due volte), BKW (tributi non trovati), Svitto ed ebs/Mendrisio AIM (voci nazionali mancanti, ~3 Rp), Winterthur (due fasce sommate), Yverdon (tributo in CHF invece che Rp), Obwaldo (tributi cantonali), Losanna DUO (risolto). Dettagli in `FONTI-DATI.md`;
  - 179 test, su Home Assistant 2025.10, 2026.2 e 2026.10.
  - **Prossimi pezzi:**
    1. versione v0.2.2 con tutte le correzioni svizzere del 13 e 14 ottobre: **serve l'ok dell'owner** (chiesto il 13 ottobre);
    2. GIF della configurazione per README e post;
    3. gestori senza file leggibile: ricontrollare a dicembre (file 2027).

- **15 ottobre 2026** (sessione automatica):
  - nessuna richiesta nuova (GitHub e modulo);
  - ✅ **GIF della configurazione** (`docs/images/setup.gif`, 26 s, in inglese): Home Assistant 2026.10 vero, dati reali, Zurigo dall'aggiunta dell'integrazione alla card; nel README e nel kit di lancio;
  - ✅ la configurazione propone già la tariffa d'energia standard del gestore, se il file la indica (ewz.natur); prima la prima in ordine alfabetico;
  - trovato registrando: dopo la prima configurazione la card compare solo **ricaricando la pagina** (il browser carica le card all'apertura). Scritto nel README, nella guida italiana e nella guida del test a casa;
  - 186 test.
  - **Prossimi pezzi:**
    1. ✅ v0.2.2 pubblicata il 15 ottobre (ok dell'owner: «Si», in risposta alla richiesta di pubblicarla);
    2. gestori senza file leggibile: ricontrollare a dicembre (file 2027);
    3. Home Assistant 2026.11 beta (fine ottobre): prova come per la 2026.10.

- **16 ottobre 2026** (sessione automatica):
  - nessuna richiesta nuova (GitHub e modulo);
  - ✅ **Italia verificata**: i prezzi PUN e zonali letti da Corrente (al quarto d'ora) coincidono esattamente con i prezzi orari pubblicati dal GME (96 ore × 3 zone, differenza 0); il cambio d'ora del 25 ottobre è già coperto da test;
  - ✅ **revisione del codice della 0.2.2**: 10 problemi trovati, tutti corretti con un test (9 casi falliscono sul codice di prima). Nessuno visto con i gestori provati finora; il confronto con ElCom resta 32 casi su 32;
  - 200 test, su Home Assistant 2025.10, 2026.2 e 2026.10.
  - **Prossimi pezzi:**
    1. versione v0.2.3 con queste correzioni: serve l'ok dell'owner (non urgente: si può unire alle correzioni del test a casa);
    2. Home Assistant 2026.11 beta (fine ottobre): prova come per la 2026.10;
    3. gestori senza file leggibile: ricontrollare a dicembre (file 2027).

- **19 ottobre 2026** (sessione automatica):
  - nessuna richiesta nuova (GitHub e modulo);
  - ✅ **Home Assistant 2026.10.2** (uscito il 16 ottobre sera): tutti i test passano; da oggi GitHub prova ogni modifica su questa versione;
  - ✅ **cambio d'ora svizzero** (25 ottobre e 28 marzo): le fasce giorno/notte restano all'ora giusta e durano le ore vere (Zurigo: notte del sabato fino a lunedì 06:00 = 33 ore). Funzionava già; ora è coperto da due test;
  - 16 ottobre: guida del test a casa adattata al laptop dell'owner (sua scelta: test sul laptop);
  - 202 test, su Home Assistant 2025.10 e 2026.10.
  - **Prossimi pezzi:**
    1. versione v0.2.3: serve l'ok dell'owner (non urgente: si può unire alle correzioni del test a casa);
    2. Home Assistant 2026.11 beta (fine ottobre): prova come per la 2026.10;
    3. gestori senza file leggibile: ricontrollare a dicembre (file 2027).

- **19 ottobre 2026, dopo la sessione automatica** (owner: «ok, vai avanti»):
  - ✅ **prova sul 2027**: dal 1° gennaio tutti passano ai file 2027. Stessi 32 comuni confrontati voce per voce con ElCom 2027: tornano come nel 2026. Corretti due errori che sarebbero comparsi a gennaio: **Romande Energie** (Vaud: un prezzo di rete scritto in CHF invece che in centesimi, la rete sarebbe costata circa 5,4 CHF/kWh) e **ebs** (Svitto: voci nazionali mancanti, 3,5 Rp);
  - ✅ **avviso in Riparazioni** quando il file del gestore non ha prezzi in vigore (inizio anno, file nuovo non ancora pubblicato): prima i sensori risultavano solo "non disponibili". Oggi è il caso di Winterthur e AGE (Chiasso), che non hanno ancora pubblicato il 2027;
  - 206 test.
  - **Prossimi pezzi:**
    1. versione v0.2.3 (revisione + 2027 + avviso): serve l'ok dell'owner; ora ha un motivo in più, perché Romande Energie e ebs sbaglierebbero da gennaio. Da pubblicare comunque entro dicembre;
    2. Home Assistant 2026.11 beta (fine ottobre): prova come per la 2026.10;
    3. dicembre: ricontrollare Winterthur, AGE e i gestori senza file leggibile.

- **20 ottobre 2026** (sessione automatica):
  - nessuna richiesta nuova (GitHub e modulo); Home Assistant 2026.11 beta non ancora uscita;
  - ✅ **costi fissi**: la quota mensile di un tributo comunale o cantonale ora si conta (OIKEN, Sion: 0,84 CHF al mese). Fra i 32 gestori provati è l'unico che la usa;
  - 207 test.
  - **Prossimi pezzi:**
    1. ✅ v0.2.3 pubblicata il 20 ottobre (ok dell'owner: «sì, pubblica la 0.2.3»);
    2. Home Assistant 2026.11 beta (fine ottobre): prova come per la 2026.10;
    3. dicembre: ricontrollare Winterthur, AGE e i gestori senza file leggibile.

- **20 ottobre 2026, dopo la v0.2.3** (owner: «ok, vai avanti»):
  - ✅ **prova su tutti i gestori svizzeri** (non solo 32): 535 gestori per il 2027 e 550 per il 2026, uno per gestore, confrontati con ElCom. Corretti: il controllo delle voci nazionali (ora con il prezzo di rete al kWh di ElCom, senza quote fisse: circa 30 gestori l'anno avevano il prezzo sbagliato di 2,3–2,85 Rp), 13 gestori con tariffe che prima venivano rifiutate, la rete suggerita lontana da ElCom. Dettagli in `FONTI-DATI.md`;
  - rete entro 0,6 Rp da ElCom: 95% dei gestori nel 2027 (prima 85%), 90% nel 2026 (prima 81%);
  - 215 test. Versione 0.2.4 pronta, non pubblicata.
  - **Prossimi pezzi:**
    1. ✅ v0.2.4 pubblicata il 20 ottobre (ok dell'owner: «sì, pubblica la 0.2.4»);
    2. Home Assistant 2026.11 beta (fine ottobre): prova come per la 2026.10;
    3. gestori senza file leggibile (circa 200): vedere quanti hanno un file da un'altra parte; dicembre: ricontrollare Winterthur e AGE.

- **20 ottobre 2026, dopo la v0.2.4** (owner: «ok, vai avanti»):
  - ✅ **file non leggibili**: Corrente ora segue la pagina web registrata presso ElCom fino ai file `.json`, legge file zip, UTF-16 e doppi (IWB Basilea), e riprova una volta se il server è occupato. 30 gestori in più, fra cui **Basilea**;
  - ✅ **tributi mancanti**: 83 gestori su 343 non hanno tributi nel file ma ElCom sì (fino a 4 Rp, Basilea 7 Rp): ora si aggiungono da ElCom;
  - 222 test. Versione 0.2.5 pronta, non pubblicata.
  - **Prossimi pezzi:**
    1. ✅ v0.2.5 pubblicata il 20 ottobre (owner: «Si pubblica. Hai sempre l'autorizzazione a pubblicare upgrade»);
    2. Home Assistant 2026.11 beta (fine ottobre): prova come per la 2026.10;
    3. i 7 gestori con tributi nel file più alti di ElCom (Blumenstein, Fällanden...).

- **21 ottobre 2026** (sessione automatica):
  - nessuna richiesta nuova (GitHub e modulo); Home Assistant 2026.11 beta non ancora uscita;
  - ✅ **tributi**: 4 gestori mettono le voci federali dentro i tributi (contate due volte, 2,3–2,85 Rp in più): ora si tolgono; il suggerimento dei tributi conta le quote mensili. Tributi entro 0,3 Rp da ElCom: 340 gestori su 343 (prima 250);
  - ✅ v0.2.6 pubblicata (autorizzazione dell'owner del 20 ottobre);
  - 224 test.
  - **Prossimi pezzi:**
    1. Home Assistant 2026.11 beta (fine ottobre): prova come per la 2026.10;
    2. ✅ kit di lancio, README e guida italiana aggiornati il 22 ottobre (verifica con ElCom su tutti i gestori, tributi da ElCom);
    3. dicembre: ricontrollare Winterthur, AGE e i gestori senza file leggibile.

- **22 ottobre 2026** (sessione automatica):
  - nessuna richiesta nuova (GitHub e modulo); Home Assistant 2026.11 beta non ancora uscita (si aspetta per il 28 ottobre);
  - ✅ kit di lancio, README e guida italiana aggiornati: confronto con ElCom su circa 340 gestori, tributi mancanti presi da ElCom, pagine web dei gestori seguite fino al file;
  - nessuna modifica al codice: nessuna versione nuova.
  - **Prossimi pezzi:**
    1. Home Assistant 2026.11 beta (fine ottobre): prova come per la 2026.10;
    2. test a casa dell'owner (inizio novembre) e correzioni;
    3. dicembre: ricontrollare Winterthur, AGE e i gestori senza file leggibile.

- **23 ottobre 2026** (sessione automatica):
  - nessuna richiesta nuova (GitHub e modulo); Home Assistant 2026.11 beta non ancora uscita;
  - ✅ **prova vera della 0.2.6** su Home Assistant 2026.10 con dati reali: **Basilea** (file doppio di IWB, 6,8 Rp di tributi presi da ElCom, media del prezzo coerente con il totale ElCom) e **Törbel** (link ElCom a una pagina web: Corrente trova il file e propone le tariffe). Nessun errore nel registro;
  - nota: IWB pubblica la "Förderabgabe" di Basilea come tariffa di rete separata; il prezzo torna lo stesso perché la differenza con ElCom si aggiunge come tributo;
  - nessuna modifica al codice: nessuna versione nuova.
  - **Prossimi pezzi:**
    1. Home Assistant 2026.11 beta (attesa per il 28 ottobre): prova come per la 2026.10;
    2. test a casa dell'owner (inizio novembre) e correzioni;
    3. dicembre: ricontrollare Winterthur, AGE e i gestori senza file leggibile.

- **23 ottobre 2026, pomeriggio** (owner: «ok, vai avanti»):
  - ✅ **diagnostica scaricabile** (Impostazioni → Dispositivi e servizi → Corrente → ⋮ → Scarica diagnostica): tariffe lette e loro fasce, voci nazionali e tributi controllati con ElCom, prezzo ora e nelle prossime 24 ore. Il modulo delle segnalazioni su GitHub chiede di allegarla. Serve per rispondere alle richieste dopo il lancio senza chiedere dettagli;
  - ✅ v0.2.7 pubblicata; 226 test.
  - **Prossimi pezzi:**
    1. Home Assistant 2026.11 beta (attesa per il 28 ottobre): prova come per la 2026.10;
    2. test a casa dell'owner (inizio novembre) e correzioni;
    3. dicembre: ricontrollare Winterthur, AGE e i gestori senza file leggibile.

- **23 ottobre 2026, sera** (owner: «ok, vai avanti»):
  - ✅ **ricerca del comune** indipendente da accenti, punti, "ue" per "ü" e nomi nelle altre lingue: prima "Zurich", "Neuchatel", "St Gallen" non trovavano niente e "Geneve" trovava Les Genevez. Provato dal vivo con ElCom;
  - ✅ v0.2.8 pubblicata; 235 test.
  - **Prossimi pezzi:** come sopra (beta 2026.11, test a casa, dicembre).

- **23 ottobre 2026, sera** (owner: «1, vai con i campi da compilare»):
  - ✅ **Italia, costi oltre l'energia**: due campi facoltativi nel contratto e nelle opzioni («altri costi per kWh», «costi fissi al mese»); prezzo, momento migliore e costi li includono; sensore dei costi fissi per l'Italia. Senza valori, tutto come prima;
  - ✅ v0.3.0 pubblicata; 241 test.
  - **Prossimi pezzi:** beta 2026.11 (28 ottobre), test a casa dell'owner, dicembre.

- **23 ottobre 2026, notte** (owner: «ok, vai avanti»):
  - ✅ **quota fissa annua scritta come mensile** (Spreitenbach 66 CHF, Quarten 144): ElCom pubblica la quota fissa annua di rete (`fixcosts`); se la quota mensile del file è uguale, Corrente la legge come annua e la divide per 12. Prima il sensore dei costi fissi e il costo del mese erano 12 volte troppo alti per questi gestori;
  - ✅ Home Assistant 2026.11: letti gli avvisi per gli sviluppatori (DeviceInfo, valori di ritorno, RestoreSensor): niente da cambiare. La beta si prova comunque quando esce;
  - ✅ v0.3.1; 242 test.
  - **Prossimi pezzi:** beta 2026.11 (28 ottobre), test a casa dell'owner, dicembre.

- **23 ottobre 2026, notte** (owner: «ok, vai avanti»; nessuna richiesta nuova su GitHub e nel modulo):
  - ✅ **misurazione nei costi fissi svizzeri**: 305 file su 314 mettono il contatore in una tariffa a parte, che Corrente non contava (circa 6 CHF al mese in meno nel sensore dei costi fissi). Ora si prende da ElCom, che dà proprio la quota della casa; si salta se il file la include già (2 gestori su 314). Dettagli in `FONTI-DATI.md`;
  - ✅ v0.3.2; 245 test.
  - ✅ regola provata anche sui file 2026 (in uso fino al 31 dicembre): misurazione aggiunta per 274 gestori, mediana 6 CHF al mese; e su Home Assistant vero con dati di oggi: Zurigo 7,46 CHF al mese (= 6,90 di ewz + IVA), Losanna 8,11, Lugano 15,54 (di cui 5,40 contatore), Basilea 4,86, Ittigen (BKW) 19,28;
  - limite noto annotato in `FONTI-DATI.md`: circa 8 gestori su 314 non hanno nel file la quota fissa di rete che ElCom conta;
  - ✅ sezione «Il prezzo non torna con la bolletta?» nel README e nella guida italiana (IVA, quote fisse a parte, prodotto di energia, altri costi in Italia, diagnostica);
  - ✅ kit di lancio aggiornato alla 0.3.x (costi della bolletta per l'Italia, costi fissi con contatore, diagnostica);
  - energia svizzera confrontata con ElCom: entro 1 Rp per 294 gestori su 318; le differenze più grandi vengono da prodotti non standard scelti dallo script di prova, non da Corrente;
  - AEM Massagno: il link 2027 presso ElCom risponde ancora 404 (il 2026 funziona): da ricontrollare la settimana del 9 novembre, prima del lancio;
  - ✅ **tariffe dinamiche 2027**: scansione di tutti i file 2027. Nuove: Primeo (ora letta, v0.3.3: la sua API manda l'energia solo insieme alla rete), EW Höfe ed Energie Thun (portale Innostrom con token personale del cliente: fuori programma), AEW (pagina web), BKW (a gennaio). 247 test;
  - **Prossimi pezzi:** beta 2026.11 (28 ottobre), test a casa dell'owner, dicembre (Winterthur, AGE, gestori senza file; tariffa dinamica BKW a gennaio).

- **26 ottobre 2026** (sessione automatica):
  - nessuna richiesta nuova (GitHub e modulo); Home Assistant 2026.11 beta non ancora uscita;
  - ✅ Home Assistant 2026.10.4 uscita: 247 test verdi; i controlli su GitHub ora provano la 2026.10.4 (oltre alla 2025.10);
  - nessuna modifica al codice: nessuna versione nuova.
  - **Prossimi pezzi:** beta 2026.11 (attesa per il 28 ottobre), test a casa dell'owner, settimana del 9 novembre: AEM 2027 e controllo prima del lancio; dicembre: Winterthur, AGE, gestori senza file; gennaio: tariffa dinamica BKW.

- **26 ottobre 2026, dopo la sessione** (owner: «ok, vai avanti»):
  - ✅ **Primeo NetzDynamisch già nel 2026** (prima solo dal 2027): il file 2026 non dà il link dell'API, Corrente lo conosce. Provato su Home Assistant vero con dati di oggi (Aesch BL): la prova ha trovato due errori, corretti: le voci federali sono già nei prezzi di rete dinamici di Primeo (si aggiungevano due volte, 3,03 Rp) e l'API risponde solo fino a 36 ore avanti (la configurazione falliva);
  - ✅ suggerimento della rete: prima la tariffa con lo stesso nome dell'energia (cambia 6 suggerimenti su 3486, tutti in meglio); "Aesch BL" trova "Aesch (BL)";
  - ✅ v0.3.4; 253 test.
  - **Prossimi pezzi:** come sopra; gennaio anche: ricontrollare le voci federali nei prezzi dinamici di Primeo 2027.

- **28 ottobre 2026** (sessione automatica e owner: «ok, vai avanti»):
  - nessuna richiesta nuova (GitHub e modulo); Home Assistant 2026.11 beta non ancora uscita al mattino (controllo programmato per la sera);
  - ✅ prova completa su Home Assistant vero con dati di oggi: tutte le 8 configurazioni caricate senza errori (Lugano, Zurigo, Losanna, Basilea, Ittigen, Aesch/Primeo dinamica, Italia a fasce e PUN). Il PUN alto di oggi (circa 230 €/MWh di giorno, oltre 400 la sera) è quello vero: controllato sul file originale del GME;
  - ✅ controllo di regressione sui file salvati: rete entro 0,6 Rp da ElCom per 293 gestori su 309 nel 2027 (95%, come prima) e 234 su 262 nel 2026; festivi italiani 2027 e cambi d'ora già coperti dai test;
  - nessuna modifica al codice: resta la 0.3.4.

- **28 ottobre 2026, pomeriggio** (owner: «Fondamentale disegnare anche un processo di onboarding contestuale…», vedi DECISIONI):
  - ✅ **guida dentro Home Assistant** (`docs/ONBOARDING.md`): voce **Corrente** nella barra laterale; 16 argomenti da scegliere o la guida completa passo passo; segna fatto/da fare dalla configurazione e propone «Per te» cosa manca; pulsanti verso il punto giusto di Home Assistant; novità di ogni versione e avviso dopo l'installazione e dopo ogni aggiornamento; link dalle opzioni, da Riparazioni e dalla card; EN/IT/DE/FR;
  - ✅ **regola a ogni rilascio**: contenuto in `guide.json`; `tests/test_guide.py` blocca il rilascio se mancano le novità della versione, un testo in una lingua o un argomento per una funzione (sensori, passi, opzioni, blueprint, card, diagnostica). Regola anche in CLAUDE.md e nella sessione quotidiana;
  - provata su Home Assistant vero nel browser (computer e telefono): nessun errore;
  - test a casa: aggiunta una domanda sulla guida;
  - ✅ v0.3.5.
  - ✅ guida provata anche in tedesco e francese; niente pulsanti verso le impostazioni per chi non è amministratore; nuovo argomento **dashboard energia** (il prezzo di Corrente come prezzo della rete): segnato fatto quando la dashboard lo usa già, proposto quando prezza la rete in altro modo. Provato su Home Assistant 2026.10 vero (il formato delle impostazioni energia è cambiato rispetto alla 2025.10: Corrente li legge entrambi); v0.3.6.
  - **Prossimi pezzi:** beta 2026.11 (controllo stasera), test a casa dell'owner, settimana del 9 novembre: AEM 2027 e controllo prima del lancio; dicembre: Winterthur, AGE, gestori senza file; gennaio: BKW e voci federali nei prezzi dinamici di Primeo 2027.

- **28 ottobre 2026, sera** (controllo programmato):
  - ✅ **Home Assistant 2026.11.0b0** (uscita oggi) provata su un Home Assistant vero con dati reali: tutte le 8 configurazioni caricate (Lugano, Zurigo, Losanna, Basilea, Ittigen, Aesch/Primeo dinamica, Italia a fasce e PUN), valori uguali alla 2026.10.4; card e guida nel browser senza errori. Il primo avvio di un'installazione nuova impiega circa un minuto prima di caricare le integrazioni: normale;
  - letti gli avvisi per gli sviluppatori di ottobre (step_id obbligatorio dal 2027.5, DeviceInfo dataclass, RestoreStateData.last_states rimosso, categorie delle integrazioni): Corrente è già a posto (tutti i form e il menu hanno lo step_id; DeviceInfo costruito con argomenti; i valori ripristinati passano da RestoreSensor);
  - i test automatici non girano ancora sulla beta: il pacchetto di test per le integrazioni personalizzate (pytest-homeassistant-custom-component 0.13.375) è fatto per la 2026.10.4 e non si avvia con la beta (cambio di libreria httpx → httpx2). Si rifanno appena esce la versione per la 2026.11;
  - nessuna modifica al codice.
  - **Prossimi pezzi:** test automatici sulla 2026.11 appena esce il pacchetto di test; test a casa dell'owner; settimana del 9 novembre: AEM 2027 e controllo prima del lancio; dicembre: Winterthur, AGE, gestori senza file; gennaio: BKW e voci federali nei prezzi dinamici di Primeo 2027.

- **29 ottobre 2026** (sessione automatica e owner: «ok, vai avanti»):
  - nessuna richiesta nuova; il pacchetto di test per la 2026.11 non è ancora uscito;
  - ✅ **revisione del codice della guida e della card**: 10 segnalazioni, 8 corrette e provate nel browser su Home Assistant vero (posizione della guida completa salvata male o persa, «mostra entrambi i paesi» senza effetto, pagina vuota se la guida non si carica, link che non aprivano la pagina giusta a guida aperta, card con «NaN» a prezzo non disponibile e ridisegnata a ogni cambiamento della casa, prezzo di immissione contato come prezzo della rete, impostazioni energia illeggibili che bloccavano la guida); le altre 2 sono pulizia del codice, rimandate;
  - ✅ v0.3.7; 275 test.

- **30 ottobre 2026** (sessione automatica):
  - nessuna richiesta nuova; uscita la beta 1 della 2026.11: provata su Home Assistant vero, 7 configurazioni su 8 caricate; l'ottava (Losanna) no perché il sito del Comune di Losanna non risponde (connessione interrotta, poi 503) — non è la beta. Il primo avvio della beta è stato lento per un blocco nella cache dei pacchetti lasciato da un avvio interrotto: problema dell'ambiente di prova;
  - ✅ **copia di riserva del file delle tariffe**: prima, se il sito del gestore non rispondeva alla rilettura (ogni 12 ore) o dopo un riavvio, i sensori diventavano non disponibili anche se il file letto prima era ancora valido. Ora Corrente tiene l'ultima copia (anche su disco, tolta con la configurazione) e la usa finché ha i prezzi di oggi, riprovando a ogni aggiornamento; attributo `tariff_file_offline_copy`. A inizio anno la copia vecchia non ha prezzi del nuovo anno: Riparazioni lo spiega come prima;
  - ✅ v0.3.8; 278 test.

- **1 novembre 2026** (owner: «ok, vai avanti»):
  - pacchetto di test per la 2026.11 non ancora uscito (la 2026.11 esce il 4 novembre);
  - ✅ **stessa protezione per le altre fonti**: se ElCom non risponde, si usa l'ultimo controllo delle voci federali e dei tributi per le stesse tariffe (prima si aggiungevano tutte le voci federali: 2,85 Rp in più dove la rete le comprende già, come EKZ); per i contratti PUN, i prezzi del GME scaricati prima di un riavvio restano su disco e si usano se il GME non risponde. Tutto tolto con la configurazione;
  - ✅ v0.3.9; 280 test.
  - **Prossimi pezzi:** test automatici sulla 2026.11 quando esce il pacchetto (4–5 novembre); test a casa dell'owner; settimana del 9 novembre: AEM 2027 e controllo prima del lancio; dicembre: Winterthur, AGE, gestori senza file; gennaio: BKW e voci federali nei prezzi dinamici di Primeo 2027.

- **2 novembre 2026** (owner: «ok, vai avanti»):
  - 📌 **Home Assistant 2026.11 (4 novembre) integra HACS come «Marketplace»** (Impostazioni → Marketplace): stesso catalogo (`hacs/default`) e stesso `hacs.json`; sulla 2026.11 HACS non si può più installare, sulle versioni precedenti resta HACS. Il piano di lancio non cambia (la richiesta a `hacs/default` resta la strada), cambiano le parole: README, guida italiana e post dicono «Marketplace / HACS». Fonti: hacs.xyz/docs/marketplace, contributors.home-assistant.io/marketplace;
  - ✅ preparato per il catalogo: `categories: ["energy.energy_prices"]` nel manifest (il controllo HACS lo chiede), badge «configura Corrente» nel README, controllo HACS senza più `brands` tra le eccezioni (l'icona è in `brand/`); prima della richiesta al catalogo va tolto anche `ignore: description topics`, dopo che l'owner ha messo descrizione e topic;
  - il test a casa non cambia: copia Corrente a mano, funziona anche sulla 2026.11.

- **3 novembre 2026** (sessione automatica e owner: «ok, vai avanti»):
  - nessuna richiesta nuova; ✅ v0.3.10 (pronto per il Marketplace);
  - ✅ **prova da utente nuovo** su un Home Assistant 2026.11 beta 3 appena installato, senza niente configurato: dopo la prima configurazione (Italia biorario) la voce **Corrente** compare da sola nella barra laterale senza ricaricare; arriva l'avviso di benvenuto in italiano con il link alla guida completa; la guida mostra solo gli argomenti dell'Italia (con «mostra entrambi i paesi») e propone «altri costi della bolletta» e «quanto spendi». Nessun errore nel browser.

## 8. Numeri di controllo

Le installazioni si misurano con le statistiche pubbliche di Home Assistant (analytics.home-assistant.io,
solo utenti che le condividono, quindi sono una stima per difetto) e con le stelle e i download su GitHub.

| Quando | Obiettivo | Se non ci arriviamo |
|---|---|---|
| 8 settimane dopo il lancio (metà gennaio) | Almeno 50 stelle **e** almeno 100 installazioni rilevate | Sotto le 25 stelle: si rivede il prodotto o si chiude |
| Fine febbraio | Almeno 150 stelle **o** almeno 400 installazioni | Niente Corrente Pro, si rivaluta |
| 2 mesi dopo Corrente Pro | Almeno il 3% degli utenti attivi paga | Sotto l'1%: si rivede l'offerta |
| Sempre | Le donazioni sono un segnale, non un obiettivo | — |

## 9. Ruoli

### Cosa fa Claude (tutto il resto)
- Codice, test, rilasci, compatibilità con ogni nuova versione di Home Assistant (beta testata prima
  dell'uscita).
- Documentazione, guide, traduzioni, screenshot e GIF.
- Richieste su GitHub: lettura, etichette, risposte (firmate come generate da Claude Code).
- Richiesta di inserimento nello store HACS.
- Testi pronti per ogni post nelle community.
- Questo piano e il registro delle decisioni (`docs/DECISIONI.md`), sempre aggiornati nella repo.

### Quando serve l'owner (elenco completo)

| Quando | Cosa | Tempo |
|---|---|---|
| Ora | Creare la repo `ha-corrente` sul proprio account GitHub e dare accesso all'app Claude | 2 min |
| Inizio novembre | Test a casa (Home Assistant in macchina virtuale) | 30 min |
| Lancio + ogni rilascio importante | Copiare e incollare i post preparati nelle community | 2 min a post, 3–5 post in tutto |
| Febbraio 2027 (se si va avanti) | Account pagamenti per Corrente Pro | 30–60 min |
| Una volta l'anno | Dichiarare i redditi in Svizzera | — |
| Quando Claude chiede | Decisioni di prodotto non ovvie | — |

## 10. Come lavora Claude (continuità)

- **La repo è la memoria.** Ogni sessione parte leggendo `CLAUDE.md`, questo piano e `docs/DECISIONI.md`.
  Niente resta solo nella chat.
- **Sessioni automatiche programmate** (con l'ok dell'owner):
  - **ogni lunedì:** controllo delle richieste nuove, risposte, aggiornamento della roadmap;
  - **una settimana prima di ogni versione mensile di Home Assistant:** test sulla beta;
  - all'owner arriva un messaggio **solo** se serve una sua decisione.
- **Ogni modifica** passa da un ramo dedicato, test e ruff verdi in locale, poi `main`. I controlli di GitHub
  si lanciano a mano prima di ogni rilascio (owner, 11 novembre: budget di GitHub Actions). I rilasci pubblici
  hanno numero di versione e note.
- **Pubblicare nuove versioni non richiede l'ok dell'owner** (owner, 20 ottobre: «Hai sempre l'autorizzazione
  a pubblicare upgrade»). L'ok serve **solo per cancellare** qualcosa (file, rami, versioni, dati).

## 11. Rischi e risposte

| Rischio | Risposta |
|---|---|
| Diffidenza della community verso i progetti fatti con l'AI | Trasparenza dichiarata, test automatici seri, risposte rapide alle richieste. |
| Fonti dati che cambiano o chiudono | Più fonti dove possibile, inserimento manuale come riserva, controlli automatici giornalieri sui formati. |
| Nicchia troppo piccola | Numeri di controllo e punto di decisione a fine marzo; poi si possono aggiungere altri paesi (Germania, Austria) con la stessa architettura. |
| Home Assistant migliora la sua parte energia | Puntiamo su ciò che il progetto ufficiale non fa: tariffe locali italiane e svizzere, fasce, contratti. |
| Concorrenza di pun_sensor in Italia | Non lo copiamo: Corrente può anche usarlo come fonte e aggiunge fasce, contratti, costi e Svizzera. Se ha senso, si collabora. |

- **4 novembre 2026** (owner: «ok, vai avanti»):
  - ✅ **Home Assistant di prova per l'owner**, aperto nell'anteprima dell'app: 2026.10.4 appena installato, con Lugano (AIL), Aesch (Primeo NetzDynamisch), Italia biorario con altri costi, Italia PUN e una dashboard «Prezzi luce» con le quattro card. È temporaneo: sparisce quando la sessione si spegne;
  - 🐞 trovato provandolo: la guida non segnava mai come *fatto* il contratto PUN (cercava il tipo `indexed`, la configurazione salva `pun`; il test usava lo stesso valore sbagliato) → ✅ v0.3.11;
  - ✅ un secondo contratto italiano non si chiama più «Corrente» come il primo (sensori con `_2`): prende il nome del tipo, per esempio «Corrente PUN»; chi ha un solo contratto non vede differenze → v0.3.12, 281 test;
  - pulizia rimasta dalla revisione: la guida divide le configurazioni per paese in un punto solo.
  - sera: ✅ **uscita Home Assistant 2026.11.0**, provata da installazione nuova: le quattro configurazioni (Italia biorario, Italia PUN, Lugano, Aesch Primeo dinamico) si caricano, sensori con valori, card e guida funzionano, nessun avviso di Corrente nel log; il secondo contratto si chiama «Corrente PUN» con sensori `sensor.corrente_pun_*`. Il pacchetto dei test automatici per la 2026.11 non è ancora uscito: si aspetta quello;
  - 📌 **Marketplace della 2026.11 visto dal vero:** si trova in Impostazioni → Marketplace; al primo accesso chiede di accettare un avviso sui rischi; il catalogo si sfoglia e si installa senza account. Per aggiungere un link (prima che Corrente sia nel catalogo) c'è **Aggiungi dal collegamento**, che chiede di collegare un account GitHub e legge solo repository pubbliche; non si sceglie il tipo. README e guida italiana corretti di conseguenza;
  - la categoria del manifest `energy.energy_prices` esiste nel catalogo vero, con 8 integrazioni (Tibber, PVPC Spagna, Estonia, Finlandia, ...): nessuna per l'Italia o la Svizzera.

- **5 novembre 2026** (sessione automatica):
  - nessuna richiesta nuova; il pacchetto dei test automatici per la 2026.11 (pytest-homeassistant-custom-component) non è ancora uscito: ultimo 0.13.375 (2026.10.4). Su Home Assistant 2026.11.0 vero Corrente funziona già (ieri sera);
  - **AEM Massagno**, controllo anticipato: il link 2027 presso ElCom risponde ancora 404; il link 2026 registrato presso ElCom ora punta a un SharePoint privato (401). Corrente funziona lo stesso: prova anche il link 2027 con l'anno cambiato, e `Tariffe_AEM_2026.json` risponde (200). Da ricontrollare per il 2027 prima di Capodanno;
  - **CKW**: file delle tariffe 2026 e 2027 ancora dietro la verifica anti-bot (403): resta come deciso il 9 ottobre (non la aggiriamo);
  - **Prossimi pezzi:** test automatici sulla 2026.11 appena esce il pacchetto; test a casa dell'owner; settimana del 9 novembre: controllo prima del lancio; dicembre: AEM 2027, Winterthur, AGE, gestori senza file; gennaio: BKW e voci federali nei prezzi dinamici di Primeo 2027.

- **6 novembre 2026** (sessione automatica):
  - nessuna richiesta nuova; il pacchetto dei test automatici per la 2026.11 non è ancora uscito (ultimo 0.13.375);
  - ✅ **kit di lancio aggiornato** (`docs/LANCIO.md`, parte del controllo prima del lancio): versione 0.3.12; i post dicono come installare dal Marketplace o da HACS, anche se il giorno dei post Corrente non fosse ancora nel catalogo (il link con «Aggiungi dal collegamento»); il post in italiano cita la guida nella barra laterale; nuovo punto 6b: togliere il passo del link da README e guida quando Corrente entra nel catalogo;
  - **Prossimi pezzi:** test automatici sulla 2026.11 appena esce il pacchetto; test a casa dell'owner; settimana del 9 novembre: resto del controllo prima del lancio (README, guida italiana, screenshot); dicembre: AEM 2027, Winterthur, AGE, gestori senza file; gennaio: BKW e voci federali nei prezzi dinamici di Primeo 2027.
  - pomeriggio (owner: «ok, vai avanti»), **controllo prima del lancio, parte 2**:
    - README e guida italiana: Primeo *NetzDynamisch* funziona già nel 2026 (c'era scritto «dal 2027», anche nei post del kit di lancio); guida italiana: costo con gli altri costi per kWh, link «Guida» della card e `guide: false`, sezione della card riordinata;
    - 🐞 card: i link «Guida · Suggerisci una modifica» andavano a capo a metà; ora restano insieme e, se manca spazio, vanno su una riga loro → ✅ v0.3.13;
    - screenshot nuovi, fatti su Home Assistant 2026.11.0: card di Lugano giorno-notte e PUN (italiano), EKZ dinamica (tedesco e inglese), Lugano (inglese), guida, dashboard della prova a casa. ✅ GIF della configurazione rifatta lo stesso giorno (`setup.gif`, 36 s, 1,4 MB, in inglese): Home Assistant 2026.11.0 appena installato, Zurigo dall'aggiunta dell'integrazione alla card nuova; tolta l'attesa della ricerca ElCom. Restano nella cartella due immagini non più usate (`card-italia-it.png`, `card-lugano-de-dark.png`): si possono togliere solo con l'ok dell'owner, non è urgente.

- **8 novembre 2026** (owner: «ok, vai avanti»):
  - in `main` la nuova regola dell'owner (altra sessione, stesso giorno): i passi nel browser dell'owner li fa Claude in Chrome con un prompt pronto;
  - ✅ **prompt per il giorno del lancio** in `docs/LANCIO-PROMPT.md`: A descrizione e topic della repo, B repo pubblica (l'owner conferma l'ultimo passo), C richiesta al catalogo `hacs/default` (dopo i controlli verdi senza `ignore` e la nuova versione), D i post nelle community uno alla volta, con «sì» dell'owner prima di pubblicare; i testi dei post restano solo in `LANCIO.md`. La lista di controllo del lancio rimanda ai prompt;
  - il pacchetto dei test automatici per la 2026.11 non è ancora uscito (ultimo 0.13.375).

- **9 novembre 2026** (sessione automatica):
  - nessuna richiesta nuova;
  - 📌 **il pacchetto dei test che aspettavamo non uscirà più**: `pytest-homeassistant-custom-component` si è fermato alla 2026.10.4; il 3 novembre il suo README dice di passare a **`pytest-homeassistant`**, il pacchetto ufficiale di Home Assistant (versioni uguali a quelle di Home Assistant, la 2026.11.0 è uscita il 5 novembre);
  - ✅ **test su Home Assistant 2026.11.0**: requisiti dei test con `pytest-homeassistant==2026.11.0`, import nei test cambiati, impostazioni di pytest chieste dal suo README; per la versione minima (2025.10, ancora con il vecchio pacchetto) `tests/conftest.py` fa rispondere il vecchio pacchetto al nome nuovo, da togliere quando si alza il minimo. Controlli GitHub: 281 test verdi sulla 2026.11.0 e sulla 2025.10. Nel contenitore di Claude l'installazione del pacchetto nuovo è stata bloccata dal controllo automatico (dipendenza esterna nuova): la verifica è fatta nei controlli di GitHub, come per ogni aggiornamento dei requisiti;
  - README: «tested on 2025.10 and 2026.11.0»;
  - **Prossimi pezzi:** test a casa dell'owner; ultimi controlli prima del lancio; 17 novembre lancio con i prompt di `docs/LANCIO-PROMPT.md`; dicembre: AEM 2027, Winterthur, AGE, gestori senza file; gennaio: BKW e voci federali nei prezzi dinamici di Primeo 2027.
  - ✅ controlli GitHub su `actions/checkout`, `setup-python` e `setup-node` **v7** (Node 24): GitHub avvisava che le versioni v4/v5 usano Node 20, deprecato;
  - ✅ `docs/TEST-A-CASA.md`: **versione rapida** del test a casa (circa 10 minuti) sul Home Assistant di prova nell'anteprima, con il comune e la tariffa dell'owner e le domande 2–8; la versione completa sul laptop resta (decisione dell'owner del 16 ottobre).

- **10 novembre 2026** (sessione automatica):
  - nessuna richiesta nuova (GitHub e modulo);
  - ✅ uscite Home Assistant 2026.11.1 e `pytest-homeassistant` 2026.11.1: test spostati sulla 2026.11.1, 281 verdi; README «tested on 2025.10 and 2026.11.1»;
  - **Prossimi pezzi:** test a casa dell'owner (anche in versione rapida); ultimi controlli prima del lancio; 17 novembre lancio con i prompt di `docs/LANCIO-PROMPT.md`; dicembre: AEM 2027, Winterthur, AGE, gestori senza file; gennaio: BKW e voci federali nei prezzi dinamici di Primeo 2027.
  - ✅ **confronto con ElCom ripetuto prima del lancio**, ora con uno strumento nella repo (`tools/elcom_sweep.py`, usa le stesse funzioni della configurazione): 2027, 536 gestori nei dati ElCom; file leggibile e confrontato per 312 (altri 5 senza rete calcolabile, 173 senza file leggibile, 46 senza link); **rete entro 0,6 Rp da ElCom: 300 su 312 (96%)**. Il numero dei file leggibili cambia di qualche decina da un giorno all'altro (siti che non rispondono): README, guida italiana e post ora dicono «oltre 300» invece di «circa 340». I più lontani: EW Höfe 2,9 Rp (prezzi con token per cliente, già noto), Uznach 2,8, Schüpbach 2,2: da guardare a dicembre con i gestori senza file.
  - 🐞 guardando i gestori più lontani da ElCom: **Uznach**, la rete d'inverno contava due volte (un prezzo di tutto il giorno valido solo in alcuni mesi veniva sommato come un supplemento) → corretto; **Schüpbach**, il link 2027 presso ElCom è il file di Schangnau → aggiunto il suo file. Confronto ripetuto: 305 su 316 entro 0,6 Rp (97%), nessun gestore peggiorato → ✅ v0.3.14, 283 test.
  - 🐞 continuando con i gestori lontani da ElCom: **Groupe E** proponeva la rete a doppia tariffa anche con l'energia a prezzo unico → corretto (la rete «standard» cede il posto solo a una rete della stessa forma più vicina a ElCom; 25 proposte su 1787 cambiano, tutte in meglio, BKW invariato); nel confronto 2026: **Rothrist** e **Vilters-Wangs** hanno scritto la rete 2026 per le case dieci volte troppo alta → corretta con una tabella curata; **Oberbuchsiten** 2026 ha solo la tariffa per cantieri (resta). Confronto 2026 prima delle correzioni: 286 su 299 entro 0,6 Rp (96%) → ✅ v0.3.15, 285 test.

- **11 novembre 2026** (sessione automatica):
  - nessuna richiesta nuova (GitHub e modulo);
  - gestori lontani da ElCom, seguito: **Stabio** non è un errore (l'energia 7S05 va con la rete 7S05; ElCom calcola sulla 7D05); **Rapperswil-Jona** 2026 e **Zofingen** 2027: alle case veniva proposta la rete per cantieri o temporanea → corretto (le tariffe per cantieri solo tra loro, riconosciute dal nome). Provato con `tools/elcom_sweep.py --cache --each` su tutti i file 2026 e 2027 → ✅ v0.3.16, 286 test;
  - **Prossimi pezzi:** test a casa dell'owner (anche in versione rapida); ultimi controlli prima del lancio; 17 novembre lancio con i prompt di `docs/LANCIO-PROMPT.md`; dicembre: AEM 2027, Winterthur, AGE, gestori senza file, gli ultimi gestori lontani da ElCom (Vorderthal, RTB, Arosa, Saas-Balen); gennaio: BKW e voci federali nei prezzi dinamici di Primeo 2027.

- **12 novembre 2026** (sessione automatica):
  - nessuna richiesta nuova (GitHub e modulo);
  - 📌 in `main` la decisione dell'owner dell'11 novembre (altra sessione): i controlli di GitHub non partono più da soli, si lanciano a mano prima di un rilascio (budget di GitHub Actions). Da oggi Claude prova ogni modifica in locale (pytest e ruff) e lancia i controlli di GitHub solo prima di pubblicare una versione; aggiornati `CLAUDE.md` e §10;
  - gestori lontani da ElCom, seguito: **Vorderthal** (1,1 Rp) e **Arosa** (0,8) hanno la rete giusta per la tariffa scelta (casa con casa): la differenza viene dai dati del gestore, non dalla scelta di Corrente. Restano da guardare a dicembre insieme ai file 2027 nuovi;
  - **Prossimi pezzi:** test a casa dell'owner (anche in versione rapida); 17 novembre lancio con i prompt di `docs/LANCIO-PROMPT.md` (prima: controlli di GitHub a mano e una versione con `ignore` tolto dal controllo HACS); dicembre: AEM 2027, Winterthur, AGE, gestori senza file; gennaio: BKW e voci federali nei prezzi dinamici di Primeo 2027.

- **13 novembre 2026** (sessione automatica):
  - nessuna richiesta nuova (GitHub e modulo); Home Assistant ancora 2026.11.1;
  - ✅ preparato per il lancio il ramo `claude/launch-hacs-strict` (controllo HACS senza `ignore`, da unire dopo che la repo è pubblica) e l'**ordine del giorno del lancio** in `docs/LANCIO.md` (chi fa cosa e in che ordine, controlli di GitHub a mano prima del rilascio);
  - **Prossimi pezzi:** test a casa dell'owner (anche in versione rapida); 17 novembre lancio; dicembre: AEM 2027, Winterthur, AGE, gestori senza file, Vorderthal e Arosa con i file nuovi; gennaio: BKW e voci federali nei prezzi dinamici di Primeo 2027.

- **16–17 novembre 2026** (sessioni automatiche; quella di lunedì è arrivata martedì):
  - nessuna richiesta nuova (GitHub e modulo); uscita Home Assistant 2026.11.2 → test spostati sulla 2026.11.2 (si provano con i controlli di GitHub a mano prima del rilascio di lancio);
  - 📌 **la repo è già pubblica**, almeno dal 6 novembre (il controllo HACS, che salta se la repo è privata, è partito ogni volta): il passo B del lancio è fatto. Mancano **descrizione e topic** (prompt A): senza, il controllo HACS completo (senza `ignore`), che il catalogo chiede, non passa. Corretti `TEST-A-CASA.md` e la lista del lancio;
  - lancio: in attesa del prompt A dell'owner; poi Claude unisce `claude/launch-hacs-strict`, lancia i controlli di GitHub, pubblica la versione e manda il prompt C.

- **18–20 novembre 2026** (sessioni automatiche):
  - nessuna richiesta nuova (GitHub e modulo); Home Assistant ancora 2026.11.2;
  - 📌 **lancio rinviato**: la finestra del 17–20 novembre è passata senza descrizione e topic della repo (prompt A dell'owner). Tutto il resto è pronto (`docs/LANCIO.md`, ordine del giorno; ramo `claude/launch-hacs-strict`). Il lancio riparte il giorno in cui l'owner fa il prompt A: nuova data da fissare con lui;
  - **Prossimi pezzi:** lancio appena l'owner fa il prompt A; test a casa dell'owner (anche in versione rapida); dicembre: AEM 2027, Winterthur, AGE, gestori senza file, Vorderthal e Arosa con i file nuovi; gennaio: BKW e voci federali nei prezzi dinamici di Primeo 2027.

- **23–26 novembre 2026** (sessioni automatiche):
  - nessuna richiesta nuova (GitHub e modulo); il lancio aspetta il prompt A dell'owner; Massagno (AEM) 2027 ancora 404 (23 novembre); test spostati su Home Assistant 2026.11.3 (24 novembre);
  - ✅ **beta di Home Assistant 2026.12 (b0)** provata da installazione nuova (26 novembre): cinque configurazioni (Italia biorario, Italia PUN, Lugano, Aesch Primeo dinamico, Dietikon EKZ dinamico) caricate, 31 sensori con valori, nessun errore di Corrente nel registro, card e guida a posto.

- **27–30 novembre 2026** (sessioni automatiche):
  - nessuna richiesta nuova (GitHub e modulo); il lancio aspetta il prompt A dell'owner; beta 2026.12 arrivata a b2 (si riprova sulla versione finale di inizio dicembre);
  - 📌 nelle sessioni cloud GitHub si raggiunge ora solo con `gh api` (REST). Per Claude, nel giorno del lancio: controlli a mano con `gh api -X POST repos/MichaelPito/ha-corrente/actions/workflows/tests.yml/dispatches -f ref=main` (idem `validate.yml`), esiti con `gh api "repos/MichaelPito/ha-corrente/actions/runs?branch=main&per_page=5"`, rilascio con `.../workflows/release.yml/dispatches -f ref=main`, ultima release con `gh api repos/MichaelPito/ha-corrente/releases/latest`.

- **1 dicembre 2026** (sessione automatica):
  - nessuna richiesta nuova (GitHub e modulo); il lancio aspetta il prompt A dell'owner; beta 2026.12 a b3;
  - ✅ **controllo di dicembre dei file 2027** (confronto ElCom da zero): 309 su 316 entro 0,6 Rp (98%); 23 gestori in più si leggono (fra cui AEW e Yverdon); Horgen ha tolto il file (404); Massagno, Winterthur e AGE ancora senza file 2027. Dettagli in `docs/FONTI-DATI.md`. Nessuna correzione necessaria nel codice.
  - sera del 2 dicembre: ✅ **Home Assistant 2026.12.0** uscita; Corrente provato da installazione nuova (cinque configurazioni, 31 sensori con valori, nessun errore nel registro, card con i prezzi di domani e guida a posto); test spostati su `pytest-homeassistant==2026.12.0` (si provano con i controlli di GitHub prima del prossimo rilascio); README «tested on 2025.10 and 2026.12.0».

- **8–14 dicembre 2026** (sessioni automatiche):
  - nessuna richiesta nuova (GitHub e modulo); il lancio aspetta il prompt A dell'owner (descrizione e topic della repo ancora vuoti);
  - test spostati su Home Assistant 2026.12.1 (8 dicembre) e 2026.12.2 (11 dicembre); 286 test e ruff verdi in locale;
  - 14 dicembre, ricontrollo dei gestori di dicembre: AEM Massagno e Werke Horgen ancora 404, Winterthur e AGE ancora solo 2026; Vorderthal e Arosa chiusi (differenza dai dati del gestore, scelta della rete giusta). Dettagli in `docs/FONTI-DATI.md`.
  - **Prossimi pezzi:** lancio appena l'owner fa il prompt A; test a casa dell'owner (anche in versione rapida); fine dicembre: ultimo controllo di AEM, Horgen, Winterthur e AGE prima del 1° gennaio; gennaio: BKW e voci federali nei prezzi dinamici di Primeo 2027.

- **15 dicembre 2026**:
  - l'owner scrive «ok, vai avanti». Prova di impostare io descrizione e topic con `gh api`: il proxy delle sessioni cloud rifiuta le modifiche alle impostazioni della repo («Repository settings writes are not permitted through this proxy»), quindi il prompt A in Claude in Chrome resta necessario;
  - ✅ **versione di lancio pronta** sul ramo `claude/launch-0.3.17`: controllo HACS senza `ignore`, versione 0.3.17 (provata su Home Assistant 2026.12, controllo HACS completo, dati di dicembre), changelog e novità nella guida in EN/IT/DE/FR; 286 test e ruff verdi in locale. Entra in `main` subito dopo il prompt A.
  - **Prossimi pezzi:** prompt A (owner) → merge di `claude/launch-0.3.17`, controlli GitHub a mano, rilascio → prompt C e D (owner); fine dicembre: ultimo controllo di AEM, Horgen, Winterthur e AGE; gennaio: BKW e voci federali nei prezzi dinamici di Primeo 2027.

- **21–22 dicembre 2026**:
  - test spostati su Home Assistant 2026.12.3 (21 dicembre), in `main` e nel ramo `claude/launch-0.3.17`; 286 test e ruff verdi in locale;
  - **test a casa partito** (21 dicembre): la sessione cloud non raggiunge il laptop (le cartelle di Remote Control, «Smarthome» compresa, risultano non disponibili alle sessioni cloud), quindi l'owner ha lanciato il prompt di `docs/TEST-A-CASA-PROMPT.md` in una sessione Claude Code sul laptop (cartella Smarthome): VirtualBox, Home Assistant OS in rete bridged, Corrente dal Marketplace con «Aggiungi da link». Si aspetta il resoconto;
  - nessuna richiesta nuova (GitHub e modulo); il lancio aspetta il prompt A.
  - **Prossimi pezzi:** resoconto del test a casa → correzioni nella 0.3.17 o dopo; prompt A (owner) → merge di `claude/launch-0.3.17`, controlli GitHub a mano, rilascio → prompt C e D; fine dicembre: ultimo controllo di AEM, Horgen, Winterthur e AGE; gennaio: BKW e voci federali nei prezzi dinamici di Primeo 2027.

- **23 dicembre 2026** (sessione automatica):
  - ✅ **Corrente provato davvero su Home Assistant 2026.12.3**, da installazione nuova: Italia biorario, Italia PUN, Lugano, Aesch (Primeo NetzDynamisch) e Dietikon (EKZ Energie Dynamisch) configurati e caricati, prezzi presenti, nessun errore di Corrente nel registro. Card e guida non riguardate in questa prova (ultima volta: 2026.12.0);
  - 📌 dall'8 al 21 dicembre il README diceva «tested on» 2026.12.1, .2 e .3 quando era cambiato solo il numero del pacchetto: i 286 test in locale girano su Home Assistant 2026.10.4, e i controlli di GitHub partono solo al rilascio. **Regola:** il «tested on» del README si cambia solo dopo una prova su quella versione (installazione nuova o controlli di GitHub);
  - ultimo controllo dei gestori senza file 2027: nessuna novità (dettagli in `docs/FONTI-DATI.md`); nessuna richiesta nuova; si aspettano il resoconto del test a casa e il prompt A.
  - **Prossimi pezzi:** resoconto del test a casa → correzioni; prompt A (owner) → merge di `claude/launch-0.3.17`, controlli GitHub a mano, rilascio → prompt C e D; inizio gennaio: AEM, Horgen, Winterthur e AGE, avviso in Riparazioni per chi li usa, BKW e voci federali nei prezzi dinamici di Primeo 2027.
- **24 dicembre 2026 — cambio d'anno delle tariffe svizzere (0.3.17):**
  - ✅ confrontati i file 2026 e 2027 di 270 gestori, per la tariffa più vicina alla cifra domestica di ElCom: 232 passano da soli al 2027; in 37 la tariffa scelta non c'è più con quel nome. Finora Corrente prendeva in silenzio il nome più simile, a volte sbagliato (la rete «Standart» diventava media tensione);
  - ✅ ora segue da solo solo i nomi in cui cambia l'anno; negli altri casi usa la tariffa più vicina per lo stesso uso, la rete che le corrisponde secondo ElCom, e **Riparazioni** chiede di controllare. In sei gestori la rete scelta prima era lontana da ElCom di 1-5,8 cent./kWh, ora coincide;
  - ⚠️ gestore ElCom 262: nel file 2027 la tariffa «H_GL (E)» ha orari sovrapposti e non si può calcolare; da ricontrollare a gennaio;
  - la versione di lancio diventa **0.3.18**, sul ramo `claude/launch-0.3.18` (il ramo `claude/launch-0.3.17` è superato);
  - **Prossimi pezzi:** resoconto del test a casa → correzioni; prompt A (owner) → merge di `claude/launch-0.3.18`, controlli GitHub a mano, rilascio → prompt C e D; primi giorni di gennaio: AEM, Horgen, Winterthur, AGE e il gestore 262, avvisi in Riparazioni; poi BKW e voci federali nei prezzi dinamici 2027 di Primeo.
- **25 dicembre 2026 — file svizzeri con due prezzi per le stesse ore (0.3.18):**
  - ✅ 23 tariffe in più calcolabili nei file 2026 e 2027 (doppie tariffe vallesane, «Flex» di Bubikon, Villmergen, Goldach); le altre 6892 invariate, confrontate prima e dopo;
  - ✅ se la tariffa non si può calcolare per un errore nel file del gestore, avviso in **Riparazioni**, e dalle opzioni si può scegliere un'altra tariffa anche con Corrente fermo (prima la finestra dava errore);
  - Merenschwand (gestore ElCom 262): nessun listino ufficiale 2027 trovato sul web, resta non calcolabile; da ricontrollare a gennaio;
  - il ramo di lancio resta `claude/launch-0.3.18`: il numero di versione si mette il giorno del lancio (la 0.3.18 è uscita oggi);
  - **Prossimi pezzi:** resoconto del test a casa → correzioni; prompt A (owner) → ramo di lancio aggiornato, rinumerato e unito, controlli GitHub a mano, rilascio → prompt C e D; primi giorni di gennaio: AEM, Horgen, Winterthur, AGE e Merenschwand, avvisi in Riparazioni; poi BKW e voci federali nei prezzi dinamici 2027 di Primeo.
- **28 dicembre 2026 — la notte di Capodanno provata su Home Assistant vero (0.3.19):**
  - ✅ Home Assistant 2026.12.3 con l'orologio spostato alle 23:55 del 31 dicembre (`faketime`), file veri di Lugano, Buochs, Obersiggenthal, Unterbäch e Massagno, più un contratto italiano a tre fasce (1° gennaio in F3);
  - ✅ corretto: il 31 dicembre le ore del 1° gennaio avevano ancora i prezzi 2026, e dopo mezzanotte il prezzo vecchio restava fino a mezz'ora. Ora le tariffe successive si leggono fino a otto giorni prima e valgono da mezzanotte, anche se il gestore o ElCom non rispondono;
  - ✅ avvisi in Riparazioni visti davvero: tariffa cambiata (Buochs, Obersiggenthal), file 2027 mancante (Massagno); per Massagno il prezzo 2026 resta visibile fino al primo aggiornamento dopo mezzanotte, poi i sensori non sono disponibili;
  - **Prossimi pezzi:** resoconto del test a casa → correzioni; prompt A (owner) → ramo di lancio aggiornato, rinumerato e unito, controlli GitHub a mano, rilascio → prompt C e D; primi giorni di gennaio: AEM, Horgen, Winterthur, AGE e Merenschwand, avvisi in Riparazioni; poi BKW e voci federali nei prezzi dinamici 2027 di Primeo.
- **29 dicembre 2026 — tariffe dinamiche a Capodanno, Home Assistant 2026.12.4 (0.3.20):**
  - ✅ confrontate le tariffe dinamiche 2026 e 2027: EKZ passa a quattro zone («Cluster 1-4», indirizzi `grid_400D1_inclFees`…`grid_400D4_inclFees`, che rispondono ma sono vuoti fino al 1° gennaio), Primeo cambia nome («Primeo Dynamisch»), Groupe E e EKZ Einsiedeln continuano. Corrente sceglie la dinamica giusta e in Riparazioni chiede di controllare;
  - ✅ aggiornamento automatico nel primo minuto delle nuove tariffe, così le dinamiche non restano senza prezzo fino a mezz'ora;
  - ✅ prova su Home Assistant 2026.12.4 nuovo: Italia PUN e bioraria, Lugano, Aesch (Primeo), Affoltern am Albis (EKZ), Attalens (Groupe E Vario); e di nuovo la notte del 31 dicembre con l'orologio spostato: cambio a 38 secondi da mezzanotte;
  - **Prossimi pezzi:** resoconto del test a casa → correzioni; prompt A (owner) → ramo di lancio aggiornato, rinumerato e unito, controlli GitHub a mano, rilascio → prompt C e D; dal 1° gennaio: prezzi veri delle API 2027 di EKZ (quattro zone), Primeo (voci federali) e Groupe E; AEM, Horgen, Winterthur, AGE e Merenschwand; poi BKW.
- **30 dicembre 2026 — Horgen torna leggibile, sostituti dello stesso tipo (0.3.21):**
  - ✅ ricontrollati i gestori senza 2027: Werke Horgen ha pubblicato; restano AEM Massagno, Winterthur e AGE (dettagli in `FONTI-DATI.md`);
  - ✅ corretto: quando un gestore toglie una tariffa, il sostituto poteva avere un'altra forma (Horgen: da due fasce a prezzo unico). Corrente ora ricorda la forma della tariffa scelta (nel file salvato su disco) e scarta illuminazione stradale, allacciamenti provvisori e ritiro fotovoltaico. Su 270 gestori: 19 sostituzioni corrette, più la rete del gestore 757;
  - ✅ BKW: la rete dinamica «Sonne Scheint» è nel file dal 1° gennaio; l'API per ora dà solo l'immissione;
  - **Prossimi pezzi:** resoconto del test a casa → correzioni; prompt A (owner) → ramo di lancio aggiornato, rinumerato e unito, controlli GitHub a mano, rilascio → prompt C e D; dal 1° gennaio: prezzi veri delle API 2027 di EKZ (quattro zone), Primeo (voci federali), Groupe E e BKW «Sonne Scheint»; AEM, Winterthur, AGE e Merenschwand.
- **31 dicembre 2026 — Primeo cambia la sua API, corretto subito (0.3.22):**
  - 🐞 dal 30 dicembre il campo «rete» di Primeo contiene solo una parte delle voci federali: prezzo troppo basso di circa 3 cent./kWh → Corrente legge l'uso della rete e aggiunge le voci federali (dettagli in `FONTI-DATI.md`);
  - 🐞 Groupe E 2026, doppia tariffa e «Vario»: 2,3 Rp contati due volte → corretto (l'illuminazione pubblica non entra più nel confronto con ElCom); nel 2027 la doppia tariffa era già giusta (per «Vario» vedi il 1° gennaio);
  - ✅ ricontrollo: nessuna API ha ancora i prezzi del 1° gennaio al mattino del 31; AEM Massagno (404), Winterthur (solo 2026), AGE (403) e Merenschwand senza novità;
  - **Prossimi pezzi:** resoconto del test a casa → correzioni; prompt A (owner) → ramo di lancio aggiornato, rinumerato e unito, controlli GitHub a mano, rilascio → prompt C e D; dal 1° gennaio: prezzi veri delle API 2027 di EKZ (quattro zone), Primeo, Groupe E e BKW «Sonne Scheint»; AEM, Winterthur, AGE e Merenschwand; poi voci federali delle tariffe per aziende e cantieri (una regola per gestore, vedi `FONTI-DATI.md`).
- **1° gennaio 2027 — prezzi 2027 veri, corretto Groupe E «Vario» (0.3.23):**
  - ✅ prezzi dinamici del 1° gennaio confrontati con i totali dei gestori: Primeo torna in tutti i 96 quarti d'ora; EKZ pubblica tutte e quattro le zone;
  - 🐞 Groupe E «Vario»: dal 1° gennaio l'API lascia fuori 2,66 Rp di voci federali, prezzo troppo basso → corretto, torna in tutti i 96 quarti d'ora;
  - ✅ Home Assistant 2026.12.4 riacceso con la configurazione del 31 dicembre: nessun errore, tre avvisi in Riparazioni per le tariffe che hanno cambiato nome; e di nuovo da zero con le tariffe 2027;
  - ⏳ BKW «Sonne Scheint»: nessun prezzo di rete pubblicato; AEM Massagno (404), Winterthur (solo 2026), AGE (403) e Merenschwand senza novità;
  - **Prossimi pezzi:** resoconto del test a casa → correzioni; prompt A (owner) → ramo di lancio aggiornato, rinumerato e unito, controlli GitHub a mano, rilascio → prompt C e D; controllo che i totali di Groupe E e Primeo tornino ancora; BKW «Sonne Scheint», AEM, Winterthur, AGE e Merenschwand; poi voci federali delle tariffe per aziende e cantieri (una regola per gestore, vedi `FONTI-DATI.md`).
