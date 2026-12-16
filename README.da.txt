Følg dine Hoymiles-mikroinvertere på dit lokale netværk — uden skykonto og uden afhængighed af internettet.

Appen forbinder direkte til Hoymiles DTU på TCP-port 10081, med open source-biblioteket hoymiles-wifi, og aflæser den hvert 60. sekund (kan justeres, mindst 35 s).

UNDERSTØTTET HARDWARE
- DTU-WLite, DTU-Lite-S, DTU-Pro, DTU-Pro-S (krypteret) og DTU-W100
- Mikroinvertere i HMS-serien tilsluttet en af disse DTU'er
- Hybridinvertere (HYT / HYS): eksperimentelt
- Ikke understøttet: HiOne / DTS-WL-G3-gatewayen (ingen lokal protokol)

TILGÆNGELIGE DATA
- AC-effekt, -spænding, -strøm, -frekvens og temperatur
- Effekt, spænding og strøm pr. panel, med valgfri daglig energi pr. panel
- Daglig og samlet energi
- Valgfri effektandel (%) ud fra en nominel effekt
- Batteriets ladetilstand og effekt (hybridsystemer)
- Advarsler i dag: hvor mange advarsler inverteren har logget i dag

HOMEY ENERGY
Den samlede energi går til Homey Energy som solproduktion og falder aldrig på grund af en forkert DTU-aflæsning.

FLOWS
Udløsere for start/stop af solproduktion, daglige data opdateret, inverterdata opdateret og et panel, der er holdt op med at producere, plus en betingelse for aktiv produktion.

OPSÆTNING
1. Tilføj en ny enhed og vælg Hoymiles DTU
2. Indtast DTU'ens IP-adresse, eller lad appen søge på netværket
3. Antal paneler, invertertype og kryptering genkendes automatisk

KRAV
- Homey Pro (firmware 13.0 eller nyere)
- Hoymiles DTU på samme lokale netværk, TCP-port 10081 tilgængelig fra Homey
- En fast IP-adresse til DTU'en (statisk eller reserveret i DHCP) anbefales

Ikke tilknyttet Hoymiles. Bygger på hoymiles-wifi (MIT-licens).
