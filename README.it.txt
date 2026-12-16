Monitora i tuoi microinverter Hoymiles sulla rete locale — senza account cloud, senza dipendere da Internet.

L'app si collega direttamente al DTU Hoymiles sulla porta TCP 10081, con la libreria open source hoymiles-wifi, e lo legge ogni 60 secondi (regolabile, minimo 35 s).

HARDWARE SUPPORTATO
- DTU-WLite, DTU-Lite-S, DTU-Pro, DTU-Pro-S (crittografato) e DTU-W100
- Microinverter della serie HMS collegati a uno di questi DTU
- Inverter ibridi (HYT / HYS): sperimentale
- Non supportato: il gateway HiOne / DTS-WL-G3 (nessun protocollo locale)

DATI DISPONIBILI
- Potenza, tensione, corrente, frequenza AC e temperatura
- Potenza, tensione e corrente per pannello, con energia giornaliera per pannello opzionale
- Energia giornaliera e totale
- Rapporto di potenza (%) opzionale da una potenza nominale
- Stato di carica e potenza della batteria (sistemi ibridi)
- Avvisi di oggi: quanti avvisi l'inverter ha registrato oggi

HOMEY ENERGY
L'energia totale alimenta Homey Energy come produzione solare e non cala mai per una lettura errata del DTU.

FLOW
Trigger per avvio/arresto della produzione solare, dati giornalieri aggiornati, dati dell'inverter aggiornati e un pannello che ha smesso di produrre, più una condizione per la produzione attiva.

CONFIGURAZIONE
1. Aggiungi un nuovo dispositivo e scegli Hoymiles DTU
2. Inserisci l'indirizzo IP del DTU o lascia che l'app cerchi nella rete
3. Numero di pannelli, tipo di inverter e crittografia vengono rilevati automaticamente

REQUISITI
- Homey Pro (firmware 13.0 o successivo)
- DTU Hoymiles sulla stessa rete locale, porta TCP 10081 raggiungibile da Homey
- È consigliato un indirizzo IP fisso per il DTU (statico o riservato nel DHCP)

Non affiliato a Hoymiles. Basato su hoymiles-wifi (licenza MIT).
