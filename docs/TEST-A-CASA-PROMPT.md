# Test a casa — prompt per una sessione Claude Code sul laptop dell'owner

> Regola del progetto (owner, 8 novembre 2026): quello che può fare Claude lo fa Claude; l'owner riceve un prompt, non una lista di clic.
> Da usare quando la sessione cloud non raggiunge il laptop. Nell'app Claude su **Dome_Laptop** apri una sessione **Code** che gira **su questo computer**, scegli la cartella `C:\Users\domen\OneDrive\Desktop\Claude\Smarthome`, incolla il prompt qui sotto e, alla fine, incolla il resoconto nella sessione di lavoro su Corrente.
> Restano all'owner: le finestre «Vuoi consentire…» di Windows, la password del nuovo utente di Home Assistant, la sua tariffa, il suo giudizio.

```text
Lavori per conto di Domenico, sul suo laptop Windows, su richiesta di Claude Code che sviluppa Corrente (integrazione di Home Assistant per i prezzi della luce in Svizzera e in Italia: https://github.com/MichaelPito/ha-corrente). Obiettivo: installare Home Assistant in una macchina virtuale VirtualBox collegata alla rete di casa, così Domenico prova Corrente con la sua tariffa e i suoi dispositivi.

REGOLE (valgono per tutto il compito):
- Lavora solo nella cartella C:\Users\domen\OneDrive\Desktop\Claude\Smarthome e in C:\HomeAssistantVM (passo 1). Non cancellare né spostare file fuori da queste due cartelle.
- Prima di installare un programma o cambiare un'impostazione di Windows, dimmi cosa farai e aspetta il mio «sì».
- Non chiedere, non scrivere e non salvare password, codici o token. Le password le scrivo io, nel browser.
- Nessun costo e nessun pagamento. Scarica solo da siti ufficiali (home-assistant.io e il suo GitHub, virtualbox.org o winget).
- Non toccare Hyper-V, BIOS, antivirus o firewall. Se servirebbe, fermati e dimmelo.
- Se un controllo non torna, FERMATI e dimmi cosa vedi, senza aggirare il problema.

PASSI:
1. Controlli: versione di Windows, RAM (servono almeno 8 GB), spazio libero sul disco C: (almeno 35 GB), virtualizzazione attiva nel firmware (in PowerShell: (Get-CimInstance Win32_Processor).VirtualizationFirmwareEnabled, oppure systeminfo). Nota: la cartella Smarthome è in OneDrive; la macchina virtuale (circa 30 GB) NON va lì: mettila in C:\HomeAssistantVM, così OneDrive non prova a caricarla. Chiedimi il «sì» per creare quella cartella. Se un requisito manca, fermati e dimmi marca e modello del laptop.
2. VirtualBox: controlla se c'è già (VBoxManage --version, anche in "C:\Program Files\Oracle\VirtualBox"). Se manca, chiedimi il «sì» e installalo con: winget install --id Oracle.VirtualBox -e. La finestra di Windows la confermo io. Controllo: VBoxManage --version risponde.
3. Immagine di Home Assistant OS: apri https://www.home-assistant.io/installation/windows e prendi il link dell'immagine per VirtualBox (file haos_ova-<versione>.vdi.zip, dal GitHub ufficiale home-assistant/operating-system). Scaricala in C:\HomeAssistantVM ed estraila. Controllo: c'è un file .vdi di qualche GB. Annota la versione.
4. Rete: trova la scheda di rete in uso (Get-NetAdapter con stato Up e la rotta predefinita; se c'è il cavo, preferiscilo al Wi-Fi) e il suo nome esatto per VirtualBox (VBoxManage list bridgedifs).
5. Macchina virtuale, con VBoxManage (controlla la sintassi con l'aiuto della versione installata):
   - nome «Home Assistant», tipo Oracle Linux 64-bit (ostype Oracle_64), cartella C:\HomeAssistantVM;
   - memoria 2048 MB, 2 processori, firmware EFI (senza EFI non parte), audio disattivato;
   - scheda 1: bridged sulla scheda del passo 4;
   - controller SATA (AHCI) con il file .vdi come disco.
   Controllo: VBoxManage showvminfo "Home Assistant" mostra EFI, bridged e il disco.
6. Sospensione: finché il test gira il laptop non deve andare in sospensione quando è collegato alla corrente. Leggi il valore attuale (powercfg /query), dimmelo, e chiedimi il «sì» prima di impostare powercfg /change standby-timeout-ac 0. Annota il valore vecchio per rimetterlo alla fine.
7. Avvio: VBoxManage startvm "Home Assistant" --type headless. Il primo avvio dura 15–20 minuti. Ogni 30 secondi prova http://homeassistant.local:8123. Se dopo 5 minuti il nome non risponde, cerca l'indirizzo: MAC della scheda della VM (showvminfo) e arp -a, poi prova http://<indirizzo>:8123. Aspetta finché la pagina risponde (al massimo 25 minuti).
   Se la VM non prende nessun indirizzo (capita con alcuni Wi-Fi): spegnila (VBoxManage controlvm "Home Assistant" acpipowerbutton), prova UNA volta un'altra scheda dell'elenco di bridgedifs e riavviala. Se ancora niente, fermati e dimmelo.
8. Quando la pagina risponde, passa a me e guidami (io clicco e scrivo, tu mi dici cosa):
   a. apro l'indirizzo nel browser, creo l'utente (la password la scrivo io), come posizione scelgo casa mia;
   b. Corrente: Impostazioni → Marketplace → Aggiungi da link → https://github.com/MichaelPito/ha-corrente → Aggiungi. La prima volta il Marketplace chiede di collegare un account GitHub (legge solo dati pubblici). Poi installo Corrente e riavvio Home Assistant;
   c. Impostazioni → Dispositivi e servizi → Aggiungi integrazione → Corrente → Svizzera → il mio comune → la mia tariffa come sulla bolletta;
   d. le domande della parte 3 di https://github.com/MichaelPito/ha-corrente/blob/main/docs/TEST-A-CASA.md (le rispondo io).
9. Non spegnere e non cancellare la macchina virtuale: la lascio accesa qualche giorno per vedere i cambi di fascia.

RESOCONTO FINALE (scrivilo così, senza password né dati della bolletta):
- Laptop: Windows (versione), RAM, spazio libero, virtualizzazione sì/no
- VirtualBox: versione; installato oggi sì/no
- Home Assistant OS: versione; indirizzo che funziona (homeassistant.local oppure IP)
- Rete: scheda usata (cavo/Wi-Fi)
- Sospensione: valore vecchio → valore nuovo
- Corrente: installato sì/no (versione); comune, gestore e tariffa scelti
- Risposte alle domande della parte 3 (le mie parole)
- Errori: quelli di Impostazioni → Sistema → Registri con «corrente», oppure «nessuno»
- Problemi: nessuno, oppure dove ti sei fermato e perché
```
