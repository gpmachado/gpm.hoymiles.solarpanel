Monitor your Hoymiles microinverters on your local network — no cloud account, no internet dependency.

The app connects directly to the Hoymiles DTU on TCP port 10081, using the open-source hoymiles-wifi library, and reads it every 60 seconds (adjustable, minimum 35 s).

SUPPORTED HARDWARE
- DTU-WLite, DTU-Lite-S, DTU-Pro, DTU-Pro-S (encrypted) and DTU-W100
- HMS series microinverters connected to one of these DTUs
- Hybrid inverters (HYT / HYS): experimental
- Not supported: the HiOne / DTS-WL-G3 gateway (no local protocol)

AVAILABLE DATA
- AC power, voltage, current, frequency and temperature
- Power, voltage and current per panel, with optional daily energy per panel
- Daily and lifetime energy
- Optional power ratio (%) from a nominal power setting
- Battery state of charge and power (hybrid systems)
- Warnings today: how many warnings the inverter logged today

HOMEY ENERGY
Lifetime Energy feeds Homey Energy as solar production and never drops on a bad DTU reading.

FLOWS
Triggers for solar production started/stopped, daily data updated, inverter data updated and a panel that stopped producing, plus a condition for active production.

SETUP
1. Add a new device and choose Hoymiles DTU
2. Enter the DTU IP address or let the app scan your network
3. Panel count, inverter type and encryption are detected automatically

REQUIREMENTS
- Homey Pro (firmware 13.0 or later)
- Hoymiles DTU on the same local network, TCP port 10081 reachable from Homey
- A fixed IP address for the DTU (static or reserved in DHCP) is recommended

Not affiliated with Hoymiles. Built on hoymiles-wifi (MIT License).
