v1.1.38

The Fault / Alarm Detail tile is renamed Warnings Today: since 1.1.35 it shows how many warnings the inverter logged today (or OK), because that is all the DTU sends.
The Fault/alarm detected trigger and the Fault/alarm is active and Fault is ... conditions are retired: the DTU sends no fault codes, so they could no longer fire or be true. Flows that use them keep working; the cards are hidden from the card list and their hints say so.
Encrypted DTUs (DTU-Pro-S, DTU WLite-S): on some installs (seen on Homey Self-Hosted Server) the encryption setting came back switched off after an app restart, so the DTU sent no data until the no-data recovery turned it back on hours later. The app now checks the DTU's own encryption flag at startup and turns the setting back on right away.
All device settings, Flow card hints and Flow tokens are now translated into the 10 app languages (before, several were English only).

v1.1.37

Fixed Lifetime Energy dropping and coming back on DTUs with many panels, which Homey Energy counted as extra solar production (up to hundreds of kWh): some DTUs send a frozen, lower panel total for hours around dusk, and 1.1.33 accepted it after 10 minutes as if a microinverter had been replaced. A lower total is now only accepted once it grows again, as a replaced microinverter's does.
With several inverters on one DTU, Inverter Temperature now shows the hottest inverter that reported instead of jumping between inverters (or to 0 on an incomplete poll), and AC voltage and frequency come from an inverter that reported.
New device setting "Show per-panel daily energy" (off by default): adds a Panel {n} Daily Energy (kWh) tile per panel, reset at midnight like Daily Energy. Its Insights history shows each panel's yield per day, so panels can be compared like in the S-Miles report. A panel held for a bad reading keeps its last value, and the tiles stay at 0 after midnight until production starts.
Hybrid inverters (tested against the output of a HYT-10.0HV-EUG1): pairing and repair now work for hybrids that ignore the standard DTU request and only answer the hybrid commands.
Hybrids get a Daily Energy tile, and Lifetime Energy is now added up by the app: the inverter only sends a PV counter that restarts every day, which froze Lifetime Energy at the best day so far. It starts counting when the device is added; production from before that is not included.
The solar production started/stopped, daily data updated and data updated Flow cards now also work for hybrids.
Diagnostic reports: hybrids log the raw energy, battery and grid values once every 15 minutes (no serial numbers).

v1.1.35

A panel that reports empty values in a poll keeps its last Lifetime and Daily for that poll, and a whole empty row (no serial number) keeps the identity its position had before — so Daily Energy and the panel tiles stop jumping on DTUs with many panels.
A panel that has been all zeros for about 10 minutes now shows 0 W instead of its last value, and the "A panel stopped producing" Flow can fire for it after 30 minutes. Its Lifetime and Daily keep the last good values, and every panel starts the new day at 0 so yesterday's Daily is never added to today.
Daily Energy no longer drops on a poll where a panel had to be held. A complete poll still follows the DTU, so the morning reset keeps working, and a permanently incomplete setup (a dead panel, or Panel Count set higher than the real number of panels) can no longer lock in yesterday's total.
Fixed Lifetime Energy freezing for good when the DTU sends fewer panels than the Panel Count setting: a panel missing from the poll keeps its last total in the sum, and Panel Count is no longer consulted.
Fault / Alarm Detail now shows how many warnings the inverter logged today (or OK) instead of a fault name: the number the DTU sends is a daily warning count, not a fault code, so it used to show texts like SCI Fault Reset or CLA task error while S-Miles said Normal. The Fault/alarm detected Flow and the Fault/alarm is active condition no longer react to that count.
Diagnostic reports: every log line now shows which DTU it belongs to, the "poll ok" line shows how many panels were held, and the "implausible drop" line is limited to once every 15 minutes.

v1.1.33

Fixed Daily Energy and the panel tiles jumping around on DTUs with many panels: some DTUs return a few panels with empty values in a poll, mostly in low light. Those panels now keep their last values for that poll. Lifetime Energy also keeps updating instead of being skipped. A replaced microinverter is picked up after about 10 minutes.
New Flow trigger "A panel stopped producing", with the panel number: fires when one panel stays below 5 W for 30 minutes while the other panels on the DTU produce, so clouds, dawn and dusk don't count.

v1.1.32

Updated the Hoymiles communication library to 0.7.4 (pinned, so every install gets the same tested version). Encrypted DTUs (DTU-Pro-S, DTU WLite-S) reject requests when their own clock is more than ~30 seconds off Homey's, which showed up as "no data" until a restart. The app now measures the DTU's clock offset and corrects for it, both during pairing and while running.

v1.1.30

Fixed Homey Energy counting extra solar generation in the morning (sometimes several kWh before sunrise): some DTUs report a lower Lifetime Energy for a while at dusk, which the app accepted, so the real total coming back the next morning was counted as new production. Lifetime Energy now never drops while the panels aren't producing (dusk, night, dark weather, shade); a genuine reset, e.g. a replaced DTU, is still accepted once they produce again. It also keeps its last value across app restarts.

v1.1.29

Fixed the Daily Energy midnight reset being skipped when the app or Homey restarted after midnight (e.g. after a Homey update or reboot): Daily Energy now resets correctly after a restart too.

v1.1.28

New device setting "Reset Daily Energy at midnight" (on by default): the DTU only resets its daily counter when production starts, so Daily Energy used to show yesterday's total all night and early in the morning. It now goes to 0 at midnight (Homey's time zone) and stays 0 until the panels produce. Uncheck it to keep the DTU's own value. Lifetime Energy and Homey Energy are not affected.

v1.1.27

Fixed DTUs with a 10D3 serial showing no data even though pairing read all panels: the app now tries the standard realtime-data command first and only falls back to the legacy W100 command if that returns no panels, then keeps using whichever one worked.

v1.1.26

Fixed hybrid (energy storage) systems showing no values at all — every poll failed on fields that don't exist in the storage data.
Power, Lifetime Energy and battery level now update; the battery level is a true average across inverters.
Removed the Daily Energy tile on hybrids, which never had a value (the storage data has no daily field).
Pairing now refuses a hybrid gateway whose inverter list can't be read, instead of adding a device that never updates.
Added a "Restore capabilities" button (device settings → Maintenance) that re-adds missing tiles with their correct names — no re-pairing, Flows and Insights are kept.
Changing Panel Count or Three-phase in the settings now adds the matching tiles right away.
The panel count is no longer lowered on restart, which froze some panel tiles.
Fixed yesterday's Daily Energy showing in the early morning for locations east of UTC+5 (e.g. Asia, Australia).
Changing Solar latitude/longitude now takes effect right away instead of the next day.
New optional "Nominal power (W)" setting: when set, adds a Power Ratio (%) tile (current power ÷ nominal power), handy for Flows such as "production below 10%".
Repair: a new DTU IP address now takes effect immediately (it used to wait up to 20 minutes for an automatic reconnect).
Fixed: device Flow triggers (solar production started/stopped, daily data updated, data updated, fault detected) never fired.
"Solar production started" now needs more than 25 W (it fired at dawn on 5 W), and "stopped" needs three low readings in a row, so a single 0 W reading from the DTU mid-day no longer fires stopped + started; at night "stopped" and the daily summary also fire when the inverter falls asleep first.
New device setting "Debug logging": when asked for a diagnostic report, turn it on for the DTU with the problem — it logs every poll and request for that DTU only (never the Wi-Fi password or encryption keys) and switches itself off after 60 minutes.

v1.1.25

EXPERIMENTAL, contributed and tested by a user (thank you!): added support for the DTU-W100 (10D3 serial family), which rejects the standard realtime-data command but works through the legacy one — detected automatically by serial prefix, no setting to configure.
Includes a longer warm-up pause after sunrise and a longer "no data" backoff tuned for this DTU's slower responses, with the same automatic connection-rebuild safety net as every other DTU (just with more patience: 2 hours instead of 20 minutes).
Also fixed a bug (unrelated to the W100) where changing the Polling Interval setting had no effect until something else triggered a restart.

v1.1.24

Fixed Lifetime Energy occasionally dropping and then jumping back up in the history — it's now rejected if fewer panels report in a poll than configured (the previous sum was incomplete, not wrong data from the device), and any other drop must repeat on the next poll before being accepted, so a one-off bad reading can't get stuck hiding real production increases from a genuinely lower value.

v1.1.23

Raised the Panel Count limit from 8 to 32 — installations with more than 8 panels on one DTU couldn't be paired correctly, and the automatic panel-count self-correction (which runs once at startup) silently failed to fix a wrong value above 8.

v1.1.22

Fixed: A possible startup failure when encryption settings (enc_rand) became corrupted — the device now falls back to unencrypted mode instead of failing to start.
Improved: Crash resilience during polling — a single bad panel/phase reading no longer skips the rest of an update.
Improved: Reduced routine log verbosity so diagnostic reports capture more useful history leading up to an issue instead of repeated status lines.

v1.1.21

Fixed: Prevented a crash during encrypted DTU recovery when Homey fails to save refreshed DTU settings such as signal strength, firmware info, or encryption metadata.
Improved: Polling now continues after unexpected polling errors instead of stopping silently.

v1.1.20

Fixed: Night-time detection for locations west of UTC (e.g. UTC-6) where sunset falls on the next calendar day in UTC. The app now polls correctly during local daytime and only backs off during local night.

v1.1.19

Improved: Recovery for encrypted DTU-Pro-S / DTU WLite-S devices after overnight offline periods.

v1.1.18

Fixed: Daily Energy no longer drops to 0 at the end of the day when the DTU reports a temporary zero value at low power.
Improved: Diagnostics now include raw daily energy, warning numbers, and DTU-Pro-S recovery context.

v1.1.17

Test: rebuilds the local DTU connection after prolonged daytime "no data" responses, to improve recovery when a DTU comes back online after the night.

v1.1.14

Fixed: app crash on startup when Homey location is configured — error saving coordinates to device settings was not handled correctly.

v1.1.13

Added: Flow card triggers and conditions for automations (solar production started/stopped, daily summary, data updated, is solar producing).
Fixed: Solar production started trigger no longer fires on every app restart.
Fixed: Night backoff activating at wrong hours when Homey location is not configured.

v1.1.10

Improved: Pairing now starts with automatic network scanning and only offers manual IP entry when discovery fails
Improved: Multiple DTUs can be discovered and added in one pairing flow
Improved: Sunrise and sunset times are now cached once per day instead of recalculated on every poll
Removed: Repair flow

v1.1.4

Fixed: pairing error crash ("Homey object has no attribute '__'") — now shows a proper error message when the DTU cannot be reached.

⚠️ Action required: re-add your devices after updating.

This version is a complete rewrite in Python (previously Node.js).
Existing devices paired with the old version must be removed and re-added.

Steps:
1. Go to Homey → Devices
2. Long-press your inverter → Remove
3. Add Device → Hoymiles → follow the setup wizard

This is a one-time migration. We apologize for the inconvenience.

v1.1.3

Rewritten in Python — no cloud required, same local polling via TCP.
Added: Auto-detection of panel count, three-phase, hybrid and encryption during pairing.
Added: Hybrid inverter support (energy storage / battery).
Added: Three-phase inverter support.
Added: Automatic network scan for DTU discovery (no IP needed if on same subnet).
Improved: Single universal driver replaces the two separate HMS variants.

v1.1.0

Added: Two driver variants — Hoymiles HMS (2-panel) for HMS-800/600 and Hoymiles HMS (4-panel) for HMS-2000/1600
Added: Daily Energy (meter_power.today) capability — resets at midnight
Added: Crash reporting via Sentry (homey-log) for production builds

v1.0.5

Improved: App Store page description updated to a single concise sentence as requested in review feedback
Fixed: Device no longer incorrectly shows as Unavailable at night or during network outages
Added: Diagnostic info (Wi-Fi signal, SSID, firmware version) in device settings
Added: Smart night mode now uses your Homey's location to calculate sunrise/sunset automatically (NOAA algorithm)

v1.0.3

Added: Device settings now show Wi-Fi Signal Strength, Wi-Fi SSID, DTU AP SSID, Firmware SW and HW Version — fetched automatically from the DTU at startup

v1.0.2

Note: v1.0.1 was skipped due to a publish error
Fixed: Device no longer shows as Unavailable during normal offline periods (night, cloudy startup)
Fixed: Alarm no longer triggers for informational DTU codes (Low Irradiation, Low Power at startup)
Added: Smart night mode — polling backs off to every 30 minutes between sunset and sunrise
Added: During daytime network outages, polling backs off to every 5 minutes
Improved: Capability titles are more descriptive (Lifetime Energy, Inverter Alarm, Grid Frequency, Inverter Temperature)
Improved: Lifetime Energy moved to the bottom of the device card

v1.0.0

Initial release
Local polling via TCP — no cloud required
Real-time power, voltage, current, frequency, temperature per DTU
Per-panel power, voltage and current (up to 4 panels)
Lifetime energy accumulation (kWh)
