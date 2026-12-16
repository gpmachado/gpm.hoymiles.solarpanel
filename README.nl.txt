Volg je Hoymiles-micro-omvormers via je lokale netwerk — geen cloudaccount, geen afhankelijkheid van internet.

De app maakt rechtstreeks verbinding met de Hoymiles DTU op TCP-poort 10081, met de opensourcebibliotheek hoymiles-wifi, en leest die elke 60 seconden uit (instelbaar, minimaal 35 s).

ONDERSTEUNDE HARDWARE
- DTU-WLite, DTU-Lite-S, DTU-Pro, DTU-Pro-S (versleuteld) en DTU-W100
- Micro-omvormers uit de HMS-serie aangesloten op een van deze DTU's
- Hybride omvormers (HYT / HYS): experimenteel
- Niet ondersteund: de HiOne / DTS-WL-G3-gateway (geen lokaal protocol)

BESCHIKBARE GEGEVENS
- AC-vermogen, -spanning, -stroom, -frequentie en temperatuur
- Vermogen, spanning en stroom per paneel, met optioneel dagopbrengst per paneel
- Dag- en totaalopbrengst
- Optioneel vermogensverhouding (%) op basis van een nominaal vermogen
- Laadtoestand en vermogen van de accu (hybride systemen)
- Waarschuwingen vandaag: hoeveel waarschuwingen de omvormer vandaag heeft gelogd

HOMEY ENERGY
De totale opbrengst gaat als zonne-opwek naar Homey Energy en daalt nooit door een foute DTU-uitlezing.

FLOWS
Triggers voor start/stop van de zonne-opwek, dagelijkse gegevens bijgewerkt, omvormergegevens bijgewerkt en een paneel dat stopt met produceren, plus een conditie voor actieve opwek.

INSTALLATIE
1. Voeg een nieuw apparaat toe en kies Hoymiles DTU
2. Vul het IP-adres van de DTU in of laat de app je netwerk scannen
3. Aantal panelen, type omvormer en versleuteling worden automatisch herkend

VEREISTEN
- Homey Pro (firmware 13.0 of hoger)
- Hoymiles DTU in hetzelfde lokale netwerk, TCP-poort 10081 bereikbaar vanaf Homey
- Een vast IP-adres voor de DTU (statisch of gereserveerd in DHCP) wordt aanbevolen

Niet gelieerd aan Hoymiles. Gebouwd op hoymiles-wifi (MIT-licentie).
