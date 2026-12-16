Følg med på Hoymiles-mikrovekselretterne dine i det lokale nettverket — uten skykonto og uten avhengighet av internett.

Appen kobler seg direkte til Hoymiles DTU på TCP-port 10081, med åpen kildekode-biblioteket hoymiles-wifi, og leser den av hvert 60. sekund (justerbart, minst 35 s).

STØTTET MASKINVARE
- DTU-WLite, DTU-Lite-S, DTU-Pro, DTU-Pro-S (kryptert) og DTU-W100
- Mikrovekselrettere i HMS-serien koblet til en av disse DTU-ene
- Hybridvekselrettere (HYT / HYS): eksperimentelt
- Ikke støttet: HiOne / DTS-WL-G3-gatewayen (ingen lokal protokoll)

TILGJENGELIGE DATA
- AC-effekt, -spenning, -strøm, -frekvens og temperatur
- Effekt, spenning og strøm per panel, med valgfri daglig energi per panel
- Daglig og total energi
- Valgfri effektandel (%) ut fra en nominell effekt
- Batteriets ladenivå og effekt (hybridsystemer)
- Advarsler i dag: hvor mange advarsler vekselretteren har logget i dag

HOMEY ENERGY
Total energi går til Homey Energy som solproduksjon og synker aldri på grunn av en feil avlesning fra DTU-en.

FLOWS
Utløsere for start/stopp av solproduksjon, daglige data oppdatert, vekselretterdata oppdatert og et panel som har sluttet å produsere, pluss en betingelse for aktiv produksjon.

OPPSETT
1. Legg til en ny enhet og velg Hoymiles DTU
2. Skriv inn IP-adressen til DTU-en eller la appen søke i nettverket
3. Antall paneler, vekselrettertype og kryptering gjenkjennes automatisk

KRAV
- Homey Pro (fastvare 13.0 eller nyere)
- Hoymiles DTU i samme lokale nettverk, TCP-port 10081 tilgjengelig fra Homey
- En fast IP-adresse for DTU-en (statisk eller reservert i DHCP) anbefales

Ikke tilknyttet Hoymiles. Bygger på hoymiles-wifi (MIT-lisens).
