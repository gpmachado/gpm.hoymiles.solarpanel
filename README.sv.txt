Övervaka dina Hoymiles-mikroväxelriktare i ditt lokala nätverk — utan molnkonto och utan beroende av internet.

Appen ansluter direkt till Hoymiles DTU på TCP-port 10081, med open source-biblioteket hoymiles-wifi, och läser av den var 60:e sekund (justerbart, minst 35 s).

HÅRDVARA SOM STÖDS
- DTU-WLite, DTU-Lite-S, DTU-Pro, DTU-Pro-S (krypterad) och DTU-W100
- Mikroväxelriktare i HMS-serien anslutna till någon av dessa DTU:er
- Hybridväxelriktare (HYT / HYS): experimentellt
- Stöds inte: gatewayen HiOne / DTS-WL-G3 (inget lokalt protokoll)

TILLGÄNGLIGA DATA
- AC-effekt, -spänning, -ström, -frekvens och temperatur
- Effekt, spänning och ström per panel, med valfri daglig energi per panel
- Daglig och total energi
- Valfri effektkvot (%) utifrån en nominell effekt
- Batteriets laddningsnivå och effekt (hybridsystem)
- Varningar i dag: hur många varningar växelriktaren loggat i dag

HOMEY ENERGY
Den totala energin går till Homey Energy som solproduktion och sjunker aldrig på grund av en felaktig DTU-avläsning.

FLOWS
Utlösare för start/stopp av solproduktion, dagliga data uppdaterade, växelriktardata uppdaterade och en panel som slutat producera, samt ett villkor för aktiv produktion.

INSTALLATION
1. Lägg till en ny enhet och välj Hoymiles DTU
2. Ange DTU:ns IP-adress eller låt appen söka i nätverket
3. Antal paneler, växelriktartyp och kryptering identifieras automatiskt

KRAV
- Homey Pro (firmware 13.0 eller senare)
- Hoymiles DTU i samma lokala nätverk, TCP-port 10081 nåbar från Homey
- En fast IP-adress för DTU:n (statisk eller reserverad i DHCP) rekommenderas

Inte knuten till Hoymiles. Bygger på hoymiles-wifi (MIT-licens).
