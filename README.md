# Hoymiles Wi-Fi Integration for Homey

Local monitoring for Hoymiles microinverters via DTU — no cloud required.

Connects directly to the DTU over your local network using the open-source [hoymiles-wifi](https://github.com/suaveolent/hoymiles-wifi) library.

---

## Supported Hardware

| Device | Status |
|--------|--------|
| DTU-WLite | Supported |
| DTU-Lite-S | Supported |
| DTU-Pro | Supported |
| DTU-Pro-S (encrypted) | Supported |
| DTU-W100 (serial 10D3…) | Supported (contributed and tested by users) |
| Hybrid inverters (HYT / HYS) | Experimental — tested against a HYT-10.0HV's output |

HMS series microinverters connected via any of the above DTUs. Confirmed working: HMS-2000DW-4T.

Not supported: the HiOne / DTS-WL-G3 gateway (it doesn't offer the local protocol on port 10081).

---

## Features

- Local-only communication — no internet or cloud dependency
- Auto-detection of panel count, single/three-phase, hybrid and encryption
- Per-panel power, voltage and current monitoring; optional per-panel daily energy
- AC power, voltage, current, frequency and temperature
- Daily and lifetime energy reporting (Lifetime Energy feeds Homey Energy and never drops on bad DTU readings; Daily Energy can reset at midnight)
- Optional Power Ratio (%) from a nominal power setting
- Hybrid/battery storage support (state of charge, active power)
- Configurable polling interval (minimum 35 seconds)
- Device availability tracking with error threshold
- Warnings Today — how many warnings the inverter logged today (or OK). The DTU only sends this daily count, not fault codes
- Debug logging setting for diagnostic reports (switches itself off after 60 minutes)
- DTU and inverter model shown in the device settings (read from the serial number; some serials only tell a range, e.g. HMS-1600/1800/2000-4T)

---

## Flow cards

Triggers:

- **Solar production started** / **Solar production stopped**
- **Daily data updated** — once a day when production stops, with today's production as a token
- **Inverter data updated** — on every successful poll, with power and today's production as tokens
- **A panel stopped producing** — one panel below 5 W for 30 minutes while the others produce

Condition:

- **Solar production is / is not active**

Retired in 1.1.38: **Fault/alarm detected**, **Fault/alarm is active** and **Fault is ...**. The DTU sends no fault codes, so they could no longer fire. Flows that already use them keep working; the cards are hidden from the card list.

---

## Requirements

- Homey Pro (SDK v3, Homey ≥ 13.0)
- Hoymiles DTU on the same local network as Homey
- TCP port 10081 accessible from Homey
- DTU IP address (static or reserved DHCP recommended)

---

## Setup

1. Install the app on Homey
2. Add a new device — choose **Hoymiles DTU**
3. Enter the DTU IP address or let the app scan the local network
4. The app detects panel count, inverter type and encryption automatically

---

## Tested hardware

- Hoymiles HMS-2000DW-4T
- Hoymiles DTU-Lite-S (6-panel setup)
- Hoymiles DTU-Pro (firmware H09.01.02 / V00.07.02)

---

## Notes

- Not affiliated with Hoymiles
- Built on [hoymiles-wifi](https://github.com/suaveolent/hoymiles-wifi) (MIT License)
- Third-party license notices in `third Party Notices.md`
