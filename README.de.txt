Überwache deine Hoymiles-Mikro-Wechselrichter im lokalen Netzwerk — ohne Cloud-Konto, ohne Abhängigkeit vom Internet.

Die App verbindet sich direkt mit der Hoymiles DTU auf TCP-Port 10081, über die Open-Source-Bibliothek hoymiles-wifi, und liest sie alle 60 Sekunden aus (einstellbar, mindestens 35 s).

UNTERSTÜTZTE HARDWARE
- DTU-WLite, DTU-Lite-S, DTU-Pro, DTU-Pro-S (verschlüsselt) und DTU-W100
- Mikro-Wechselrichter der HMS-Serie an einer dieser DTUs
- Hybrid-Wechselrichter (HYT / HYS): experimentell
- Nicht unterstützt: das HiOne / DTS-WL-G3-Gateway (kein lokales Protokoll)

VERFÜGBARE DATEN
- AC-Leistung, -Spannung, -Strom, -Frequenz und Temperatur
- Leistung, Spannung und Strom je Modul, optional mit Tagesenergie je Modul
- Tages- und Gesamtenergie
- Optionales Leistungsverhältnis (%) aus einer Nennleistung
- Ladezustand und Leistung der Batterie (Hybridsysteme)
- Warnungen heute: wie viele Warnungen der Wechselrichter heute protokolliert hat

HOMEY ENERGY
Die Gesamtenergie fließt als Solarproduktion in Homey Energy und fällt nie durch einen fehlerhaften DTU-Messwert.

FLOWS
Auslöser für Start/Stopp der Solarproduktion, Tagesdaten aktualisiert, Wechselrichterdaten aktualisiert und ein Modul, das nicht mehr produziert, dazu eine Bedingung für aktive Produktion.

EINRICHTUNG
1. Füge ein neues Gerät hinzu und wähle Hoymiles DTU
2. Gib die IP-Adresse der DTU ein oder lass die App dein Netzwerk durchsuchen
3. Modulanzahl, Wechselrichtertyp und Verschlüsselung werden automatisch erkannt

VORAUSSETZUNGEN
- Homey Pro (Firmware 13.0 oder neuer)
- Hoymiles DTU im selben lokalen Netzwerk, TCP-Port 10081 von Homey aus erreichbar
- Eine feste IP-Adresse für die DTU (statisch oder im DHCP reserviert) wird empfohlen

Nicht mit Hoymiles verbunden. Basiert auf hoymiles-wifi (MIT-Lizenz).
