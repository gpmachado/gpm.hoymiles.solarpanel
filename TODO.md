# TODO

## Open

### HF-800-1WB (DTU Gen3 integrado) — não suportado, precisa de dados (2026-12-16)

- Issue #13 fechada sem retorno. Para avaliar: saída de `python test_dtu.py <IP>` de uma unidade
  (porta 10081 aberta? app_info responde? criptografia? real_data com PV?).
- Se o protocolo local funcionar, cada HF-800-1WB vira um dispositivo separado.

### Energy meter support (`meter_data`)

- DTU-Pro with a Hoymiles meter (e.g. DTSU666) reports grid power per phase/total, import/export energy,
  voltage, current and power factor. The HA hoymiles_wifi integration already reads these (read-only).
- Would give grid import/export in Homey Energy.
- Needs a user with a meter to test.

### Depois do próximo report do Roel (2026-12-05)

- **Preferir a soma dos painéis ao `dtu_daily_energy`** no Daily Energy quando todos os painéis
  reportarem — a fonte do DTU pode vir parcial mesmo num poll completo (visto no gráfico dele).
- **Widget de dashboard com gráfico por painel** — além do Solar Summary, que mostra só os totais.

## Decisions (don't redo)

- **Solar Summary widget (2026-12-24)** — replaces "No widget (2026-10-12)": it adds up all paired DTUs (power,
  today, this/last month, lifetime), which no device tile shows. Month = lifetime minus its value on the 1st
  (device store); an app cannot read Insights without homey:manager:api. It only reads the devices' last values: no new device or
  capability, so Homey Energy keeps counting each DTU once.
- **Read-only by design** — no power limit / curtailment. Users who need to change inverter settings use the
  official S-Miles app.
- **"Lifetime Energy" title kept as-is (2026-08-24)** — SolarEdge's official HA wording; naming varies by
  vendor. If revisited: change the "en" string in `driver.py` and re-apply the title in on_init so paired
  devices pick it up.
- **No-data DTU rebuild stays** — the 20-min no-data rebuild also refreshes `enc_rand`, which is what recovers
  DTU WLite-S / Pro-S after the night (the old "restart the app every morning" problem). Rebuilding only on
  exceptions would bring that back.
- **Pre-sunrise polling** — the 30-min buffer before sunrise is intentional; routine log lines are throttled
  (15-min heartbeat), so the noise is already handled.

## Done

- Power ratio: `nominal_power` setting + `measure_power_ratio` (%) capability, added/removed with the setting.
- Fault/warning flow cards: trigger `fault_detected`, conditions `has_active_fault` and `fault_is` (`9927fcb`).
- Warning code table: official Hoymiles table, 264 codes, in `lib/fault_codes.py`. Since 1.1.38 it only feeds
  the deprecated `fault_is` autocomplete; can be removed once old Flows are unlikely.
- `warning_number` is a daily warning count, not a fault code: tile shows "Warnings Today" (1.1.35, renamed 1.1.38);
  fault Flow cards deprecated (1.1.38).
- Per-panel daily energy tiles (`meter_power.pvN_today`, opt-in setting) — 1.1.37.
- DTU alarm list (0xA304): `other/warn_list.py`; both test DTUs returned an empty list (2026-12-05).
