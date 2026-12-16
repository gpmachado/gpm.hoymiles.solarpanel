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

### `warning_number` é um contador, não um código (2026-12-05)

- Evidência: o HA expõe o campo cru (sensor "Warning number", sem tradução); issue #203 do
  `ha-hoymiles-wifi` mostra o padrão de contador (36 → 37 → 38 durante o dia, volta a 0 de
  madrugada) com o S-Miles dizendo "Normal"; os protos têm `WarnMO.num` / `WInfoMO.WNum`, e os
  alarmes reais vão à nuvem em outra mensagem (WarnReq) com códigos grandes (32769, 16514…).
- Efeito hoje: o bloco "Fault / Alarm Detail" traduz o contador como se fosse código ("SCI Fault
  Reset" para quem teve 4 avisos no dia, "CLA task error" com 5); `alarm_generic` só liga acima de
  255, então nunca liga na prática; o Flow "Fault detected" dispara quando o contador sai de 0.
- Correção (versão separada): parar de traduzir — mostrar "OK" ou "N avisos hoje" — e liberar o
  "Fault detected" do contador. Mostrar o alarme real exige ler a lista de alarmes, que a lib hoje
  não entrega (o `async_get_alarm_list()` devolve só o ack do comando 50).

### Depois do próximo report do Roel (2026-12-05)

- **Preferir a soma dos painéis ao `dtu_daily_energy`** no Daily Energy quando todos os painéis
  reportarem — a fonte do DTU pode vir parcial mesmo num poll completo (visto no gráfico dele).
- **Energia por painel em kWh** (ex.: `meter_power.pvN`) — rendimento por painel no Insights, não só potência.
- **Widget de dashboard com gráfico por painel** — reavalia a decisão "No widget", que era sobre um
  resumo repetindo o tile, não sobre um gráfico.

### `test_dtu.py`

- Add `async_get_alarm_list()` to the diagnostic script.

## Decisions (don't redo)

- **No widget (2026-10-12)** — standard DTUs only have solar data, so a summary widget would repeat the
  device tile. The Deye "Energy Summary" widget was considered and left out.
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
- Warning code table: official Hoymiles table, 264 codes, in `lib/fault_codes.py`.
