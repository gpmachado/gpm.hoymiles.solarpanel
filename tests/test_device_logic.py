"""Logic checks for device.py / driver.py, run outside Homey:

    python3 tests/test_device_logic.py

Stubs the Homey SDK and the DTU network client; uses the real hoymiles_wifi
protobufs from python_packages (no network, no hardware).
"""

import asyncio
import glob
import importlib.util
import json
import os
import sys
import types
from datetime import datetime, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
SP = glob.glob("python_packages/*/.venv/lib/python3*/site-packages")[0]
sys.path.insert(0, SP)
# Stub the Homey SDK and app package imports so device.py loads outside Homey.
m = types.ModuleType("hoymiles_wifi.dtu")
m.DTU = object
sys.modules["hoymiles_wifi.dtu"] = m
for name in (
    "homey",
    "homey.device",
    "homey.driver",
    "homey.app",
    "astral",
    "astral.sun",
):
    sys.modules[name] = types.ModuleType(name)
sys.modules["homey.device"].Device = object
sys.modules["homey.driver"].Driver = object
sys.modules["homey.app"].App = object
sys.modules["astral"].LocationInfo = object
sys.modules["astral.sun"].sun = None


def load(modname, path):
    spec = importlib.util.spec_from_file_location(modname, path)
    m = importlib.util.module_from_spec(spec)
    sys.modules[modname] = m
    spec.loader.exec_module(m)
    return m


for pkg in ("app", "app.drivers", "app.drivers.hoymiles", "app.lib"):
    sys.modules[pkg] = types.ModuleType(pkg)
load("app.lib.fault_codes", "lib/fault_codes.py")
load("app.lib.debug", "lib/debug.py")
load("app.lib.local_time", "lib/local_time.py")
load("app.app", "app.py")
drv = load("app.drivers.hoymiles.driver", "drivers/hoymiles/driver.py")
dev = load("app.drivers.hoymiles.device", "drivers/hoymiles/device.py")
from hoymiles_wifi.protobuf import ESData_pb2  # noqa: E402 (after sys.path setup)


def es(powers, energies, soc):
    m = ESData_pb2.ESDataReqDTO()
    for p, e in zip(powers, energies):
        pv = m.pv_panels.add()
        pv.power = p
        pv.energy = e
    if soc is not None:
        m.battery_management.state_of_charge = soc
    return m


class FakeDTU:
    def __init__(self, replies):
        self.replies = replies

    async def async_get_energy_storage_data(
        self, dtu_serial_number, inverter_serial_number
    ):
        r = self.replies[inverter_serial_number]
        if isinstance(r, Exception):
            raise r
        return r


class D(dev.HoymilesDevice):
    def __init__(self, settings, replies):
        self.s = settings
        self.vals = {}
        self._dtu = FakeDTU(replies)

    def get_setting(self, k):
        return self.s.get(k)

    async def set_capability_value(self, c, v):
        self.vals[c] = v

    async def set_available(self):
        pass

    async def set_unavailable(self, msg):
        self.vals["unavailable"] = msg

    def log(self, *a):
        pass


settings = {
    "is_hybrid": True,
    "dtu_sn": "123",
    "inverter_sns": json.dumps(["1", "2", "3"]),
}
d = D(
    settings,
    {1: es([1000, 500], [100, 50], 90), 2: es([200], [30], 90), 3: es([0], [20], 30)},
)
asyncio.run(d._poll_hybrid())
assert d.vals["measure_power"] == 1700, d.vals
assert abs(d.vals["meter_power"] - 20.0) < 1e-9, d.vals  # 200 * 0.1 kWh
assert d.vals["measure_battery"] == 70, d.vals  # (90+90+30)/3
assert d.vals["alarm_generic"] is False

# One inverter down: power still shown, lifetime NOT written (would understate total).
d.vals.clear()
d._dtu = FakeDTU({1: es([100], [101], 50), 2: OSError("down"), 3: es([0], [20], 50)})
asyncio.run(d._poll_hybrid())
assert d.vals["measure_power"] == 100 and "meter_power" not in d.vals, d.vals

# Build list: hybrid has no daily tile.
assert "meter_power.today" not in drv._build_capabilities(2, False, True)
print("hybrid checks OK")


class R(D):
    def __init__(self, settings, caps):
        super().__init__(settings, {})
        self.caps = set(caps)
        self.opts = {}

    def has_capability(self, c):
        return c in self.caps

    async def add_capability(self, c):
        self.caps.add(c)

    async def set_capability_options(self, c, o):
        self.opts[c] = o

    async def set_settings(self, s):
        self.s.update(s)


# Paired with 2 panels, live data shows 4, PV detail hidden: adds pv3/pv4 power only.
r = R(
    {"panel_count": 2, "three_phase": False, "showPvDetail": False},
    drv._build_capabilities(2, False, False),
)
r._last_pv_count = 4
added = asyncio.run(r.restore_capabilities())
assert set(added) == {"measure_power.pv3", "measure_power.pv4"}, added
assert (
    r.s["panel_count"] == 4
    and r.opts["measure_power.pv3"]["title"]["en"] == "Panel 3 Power"
)
# on_settings path: new three_phase value passed in, adds phase caps.
added = asyncio.run(r.restore_capabilities({"three_phase": True}))
assert "measure_voltage.phase_a" in added, added
print("restore checks OK")


# Night window crossing midnight UTC (e.g. UTC-6: sunrise 12.5h, sunset 1.0h UTC next day).
class N(D):
    def __init__(self):
        pass


n = N()


def night_at(hour, times):
    real = dev.datetime

    class Fixed(real):
        @classmethod
        def now(cls, tz=None):
            return real(2026, 6, 1, int(hour), int(hour % 1 * 60), tzinfo=timezone.utc)

    dev.datetime = Fixed
    try:
        return n._is_night_time_from(times)
    finally:
        dev.datetime = real


assert night_at(6.0, (12.5, 1.0)) is True  # 00:00 local
assert night_at(18.0, (12.5, 1.0)) is False  # 12:00 local
assert night_at(3.0, (5.0, 20.0)) is True and night_at(12.0, (5.0, 20.0)) is False


# W100 legacy rows: one grid row per inverter, values aggregated.
def row(sn, port, gv, gp):
    return types.SimpleNamespace(
        pv_sn=sn,
        pv_port=port,
        pv_power=100,
        pv_vol=300,
        pv_cur=50,
        pv_energy_total=1000,
        pv_energy=20,
        pv_fault_num=0,
        grid_vol=gv,
        grid_freq=5000 if gv else 0,
        grid_p=gp,
        grid_i=10 if gv else 0,
        pv_temp=250,
    )


legacy = types.SimpleNamespace(
    dtu_sn="10D3",
    pv_data=[row("A", 1, 2300, 500), row("A", 2, 0, 0), row("B", 1, 2310, 400)],
)
out = dev.HoymilesDevice._normalize_legacy_real_data(legacy)
assert (
    out.dtu_power == 900 and len(out.pv_data) == 3 and out.sgs_data[0].voltage == 2305
), out


# W100: a311 first, a303 fallback, then stick to whichever returned panels.
class FakeW100Dtu:
    def __init__(self, new, old):
        self.new, self.old, self.calls = new, old, []

    async def async_get_real_data_new(self):
        self.calls.append("a311")
        return self.new

    async def async_get_real_data(self):
        self.calls.append("a303")
        return self.old


def w100(new, old):
    w = dev.HoymilesDevice()
    w.log = lambda *a: None
    w._dtu = FakeW100Dtu(new, old)
    return w


new_ok = types.SimpleNamespace(pv_data=[object()])
w = w100(new_ok, legacy)
assert asyncio.run(w._read_w100()) is new_ok and w._w100_proto == "a311"
w._dtu.new = types.SimpleNamespace(pv_data=[])  # asleep: no a303 retry once a311 worked
asyncio.run(w._read_w100())
assert w._dtu.calls == ["a311", "a311"], w._dtu.calls

w = w100(None, legacy)
assert asyncio.run(w._read_w100()).dtu_power == 900 and w._w100_proto == "a303"
asyncio.run(w._read_w100())
assert w._dtu.calls == ["a311", "a303", "a303"], w._dtu.calls

w = w100(None, None)
assert asyncio.run(w._read_w100()) is None and w._w100_proto is None


# A night must end the "same day" for the daily-zero guard.
class Night(D):
    def __init__(self):
        self.vals = {}
        self.s = {}

    async def _apply_zeros(self):
        pass


nd = Night()
nd._last_poll_ok_date = datetime.now(timezone.utc).date()
asyncio.run(nd._apply_night_backoff((5.0, 20.0)))
assert nd._last_poll_ok_date is None
print("night/legacy checks OK")


# Power ratio: tile follows nominal_power; value = power / nominal.
class P(R):
    async def remove_capability(self, c):
        self.caps.discard(c)


p = P({"nominal_power": 1600}, ["measure_power"])
asyncio.run(p._sync_power_ratio_cap())
assert "measure_power_ratio" in p.caps
asyncio.run(p._set_power(400.0))
assert p.vals["measure_power"] == 400.0 and p.vals["measure_power_ratio"] == 25, p.vals
asyncio.run(p._sync_power_ratio_cap(0))  # on_settings passes the new value
assert "measure_power_ratio" not in p.caps
print("power ratio checks OK")

# Regression (10-13 dev log): devices paired before nominal_power existed have no
# stored value; on_init must not crash and must not add the tile.
old = P({}, ["measure_power"])
asyncio.run(old._sync_power_ratio_cap())
assert "measure_power_ratio" not in old.caps
# Hidden PV detail must stay hidden on init (no sentinel coercing it to "show").
hid = R({"panel_count": 1, "showPvDetail": False}, ["measure_power"])
asyncio.run(hid._sync_detail_caps("showPvDetail", hid._pv_detail_caps()))
assert "measure_voltage.pv1" not in hid.caps, hid.caps
print("init default checks OK")


# Repair (10-13 log): saving a new IP must rebuild the DTU right away —
# set_settings() from the app doesn't fire on_settings.
class Session:
    def __init__(self):
        self.handlers = {}

    def set_handler(self, name, fn):
        self.handlers[name] = fn


class RepairDev(R):
    built = 0

    def get_id(self):
        return "dev"

    async def _build_dtu(self):
        self.built += 1


class Drv(drv.HoymilesDriver):
    def __init__(self):
        pass

    def log(self, *a):
        pass


rd = RepairDev({"ip": "192.168.1.201"}, [])
sess = Session()
asyncio.run(Drv().on_repair(sess, rd))
asyncio.run(sess.handlers["save_repair"]({"ip": "10.10.10.201"}))
assert rd.s["ip"] == "10.10.10.201" and rd.built == 1, (rd.s, rd.built)
print("repair checks OK")


# ── Flow triggers use the Python SDK device-card API ─────────────────────────
# Python SDK: get_device_trigger_card(id).trigger(device, tokens). The app-level
# get_trigger_card(id).trigger() takes no device — the JS-style call raised a
# TypeError that was swallowed, so no trigger ever fired.
class DeviceCard:
    calls = []

    async def trigger(self, device, tokens=None, **kwargs):
        DeviceCard.calls.append((device, tokens))


class AppCard:
    async def trigger(self, tokens=None, **kwargs):
        pass


class Flow:
    def get_device_trigger_card(self, card_id):
        return DeviceCard()

    def get_trigger_card(self, card_id):
        return AppCard()


td = D({}, [])
td.homey = types.SimpleNamespace(flow=Flow())
asyncio.run(td._trigger("solar_production_started", {"power": 120.0}))
assert DeviceCard.calls == [(td, {"power": 120.0})], DeviceCard.calls
print("flow trigger checks OK")


# ── Per-device "Debug logging": only the enabled DTU, never secrets ──────────
import io  # noqa: E402
import logging  # noqa: E402

dbg = sys.modules["app.lib.debug"]
dbg.install()
handler = next(h for h in logging.getLogger("hoymiles_wifi").handlers
               if any(isinstance(f, dbg._Filter) for f in h.filters))
buf = io.StringIO()
handler.setStream(buf)
lib = logging.getLogger("hoymiles_wifi")


async def dtu_poll(device_id):
    dbg.scope.set(device_id)  # what _poll_loop does
    await asyncio.sleep(0)
    lib.debug(f"[*] Request message: from {device_id}")
    lib.debug(f"Response: 820103494f548a010c<wifi-password> {device_id}")
    lib.warning(f"timeout {device_id}")


async def two_dtus():
    await asyncio.gather(dtu_poll("dtu-201"), dtu_poll("dtu-202"))


dbg.set_enabled("dtu-201", True)
asyncio.run(two_dtus())
dbg.set_enabled("dtu-201", False)
out = buf.getvalue()
assert "from dtu-201" in out and "from dtu-202" not in out, out
assert "Response" not in out and "wifi-password" not in out, out
assert "timeout dtu-201" in out and "timeout dtu-202" in out, out
assert "hoymiles_wifi[dtu-201]" in out and "hoymiles_wifi[dtu-202]" in out, out  # device tagged
print("debug scope checks OK")


# ── Production started/stopped: hysteresis, transient DTU zeros, night close ─
class TrigDev(D):
    def __init__(self):
        super().__init__({}, [])
        self.fired = []

    def has_capability(self, c):
        return False

    def log(self, *a):
        pass

    async def _trigger(self, card, tokens):
        if card != "data_updated":  # fires every poll, not a transition
            self.fired.append(card)


async def run_powers(dev, powers):
    for w in powers:
        await dev._fire_flow_triggers(float(w), 1.5)


td = TrigDev()
asyncio.run(run_powers(td, [0, 3, 5.9, 12]))            # dawn: below 25 W, no start
assert td.fired == [], td.fired
asyncio.run(run_powers(td, [30]))                       # start above 25 W
assert td.fired == ["solar_production_started"], td.fired
asyncio.run(run_powers(td, [400, 0, 140.9, 600]))      # one transient DTU zero mid-day
assert td.fired == ["solar_production_started"], td.fired
asyncio.run(run_powers(td, [9, 4, 3, 2]))               # dusk: three low polls in a row
assert td.fired.count("solar_production_stopped") == 1, td.fired
assert td.fired[-1] == "daily_data_updated", td.fired

tn = TrigDev()                                          # micro falls asleep above the threshold
asyncio.run(run_powers(tn, [0, 300, 40]))
tn.fired.clear()
tn._was_night = False
tn._backoff_until = 0
asyncio.run(tn._apply_night_backoff((8.2, 20.9)))
assert tn.fired == ["solar_production_stopped", "daily_data_updated"], tn.fired
print("production trigger checks OK")


# Daily Energy midnight reset: zero once per new local date, default on, can be turned off,
# and a restart after midnight still resets (state lives in the device store).
class MR(R):
    def __init__(self, settings, store=None):
        super().__init__(settings, ["meter_power.today"])
        self.store = dict(store or {})

    def get_store(self):
        return self.store

    async def set_store_value(self, k, v):
        self.store[k] = v


def _on(day):
    async def _local_date():
        return day
    return _local_date


mr = MR({})
mr._local_date = _on("2026-11-22")
asyncio.run(mr._maybe_reset_daily())                    # first run: only remembers the date
assert "meter_power.today" not in mr.vals and not mr._daily_stale
assert mr.store["dailyLocalDate"] == "2026-11-22", mr.store
mr._last_poll_ok_daily = 2.1
mr._local_date = _on("2026-11-23")
asyncio.run(mr._maybe_reset_daily())
assert mr.vals["meter_power.today"] == 0 and mr._daily_stale and mr._last_poll_ok_daily == 0
assert mr.store == {"dailyLocalDate": "2026-11-23", "dailyStale": True}, mr.store
mr.vals.clear()
asyncio.run(mr._maybe_reset_daily())                    # same day: no second reset
assert mr.vals == {}, mr.vals

# Restart at 02:00: the store still says yesterday, so the new process resets.
rs = MR({}, {"dailyLocalDate": "2026-11-22", "dailyStale": False})
rs._local_date = _on("2026-11-23")
asyncio.run(rs._maybe_reset_daily())
assert rs.vals["meter_power.today"] == 0 and rs._daily_stale, rs.vals
# Restart in the afternoon after the reset: hold resumes, no new reset.
ra = MR({}, {"dailyLocalDate": "2026-11-23", "dailyStale": True})
ra._local_date = _on("2026-11-23")
asyncio.run(ra._maybe_reset_daily())
assert ra.vals == {} and ra._daily_stale, ra.vals

off = MR({"reset_daily_midnight": False}, {"dailyLocalDate": "2026-11-22", "dailyStale": True})
off._daily_local_date = "2026-11-22"
off._daily_stale = True
off._local_date = _on("2026-11-23")
asyncio.run(off._maybe_reset_daily())
assert off.vals == {} and not off._daily_stale and off.store["dailyStale"] is False, off.vals

# The local date itself (11-24 BR log: reset at 00:00 UTC = 21:00 local). homey 0.0.11
# reports "UTC" whatever the Homey is set to; -42.7° longitude gives UTC-3.
lt_mod = sys.modules["app.lib.local_time"]
_real_dt = lt_mod.datetime


class _Frozen(datetime):
    @classmethod
    def now(cls, tz=None):
        instant = datetime(2026, 11, 24, 0, 1, tzinfo=timezone.utc)
        return instant.astimezone(tz) if tz else instant


lt_mod.datetime = _Frozen
try:
    for homey_tz, store, expect_log in (
        ("UTC", {}, "UTC-3 from longitude -42.7 (Homey reports UTC)"),
        ("America/Sao_Paulo", {}, "Homey time zone America/Sao_Paulo"),
        # stored before the Homey moved (Tokyo is 12 h from -42.7°): ignored
        ("UTC", {"homeyTimezone": "Asia/Tokyo"}, "UTC-3 from longitude -42.7 (Homey reports UTC)"),
        ("UTC", {"homeyTimezone": "America/Sao_Paulo"},
         "stored time zone America/Sao_Paulo (Homey reports UTC)"),
    ):
        ld = MR({"solar_longitude": -42.6984}, store)
        ld.homey = types.SimpleNamespace(clock=types.SimpleNamespace(get_timezone=lambda tz=homey_tz: tz))
        ld.logs = []
        ld.log = ld.logs.append
        assert asyncio.run(ld._local_date()) == "2026-11-23", (homey_tz, store)
        assert ld.logs == [f"Daily Energy reset uses {expect_log}"], ld.logs
    assert ld.store["homeyTimezone"] == "America/Sao_Paulo"
finally:
    lt_mod.datetime = _real_dt
print("daily reset checks OK")


# Lifetime guard (11-24 NL log, 10D3): at dusk the DTU reported -14 kWh on two
# polls in a row; accepting it made Homey Energy count +14 kWh the next morning.
lt = R({}, ["meter_power"])
asyncio.run(lt._update_lifetime(8904737, 120.0))
for w in (8890382, 8890382, 8890382):                   # dusk / night / storm: 0 W
    asyncio.run(lt._update_lifetime(w, 0.0))
assert lt.vals["meter_power"] == 8904.737, lt.vals
asyncio.run(lt._update_lifetime(8904800, 27.0))         # morning: real total back
assert lt.vals["meter_power"] == 8904.8, lt.vals
# Genuine reset (DTU swapped): accepted after two producing polls.
asyncio.run(lt._update_lifetime(1200, 300.0))
assert lt.vals["meter_power"] == 8904.8
asyncio.run(lt._update_lifetime(1201, 310.0))
assert lt.vals["meter_power"] == 1.201, lt.vals
print("lifetime guard checks OK")


# Encrypted DTU with a drifted clock (hoymiles-wifi 0.7 PR #111): the offset
# measured from app_info goes into the live DTU and into every rebuild.
import time as _time  # noqa: E402

ck = R({"ip": "1.2.3.4", "is_encrypted": True, "enc_rand": "00" * 16}, [])
ck._dtu = types.SimpleNamespace(is_encrypted=True, dtu_time_offset=0)
ck._note_dtu_clock(types.SimpleNamespace(timestamp=round(_time.time()) - 120))
assert abs(ck._dtu.dtu_time_offset + 120) <= 1, ck._dtu.dtu_time_offset
assert abs(ck._dtu_config()[2]["dtu_time_offset"] + 120) <= 1
plain = R({"ip": "1.2.3.4"}, [])
plain._dtu = types.SimpleNamespace(is_encrypted=False, dtu_time_offset=0)
plain._note_dtu_clock(types.SimpleNamespace(timestamp=round(_time.time()) - 120))
assert plain._dtu.dtu_time_offset == 0 and "dtu_time_offset" not in plain._dtu_config()[2]
print("dtu clock offset checks OK")


# Per-panel hold (16-panel NL report, 12-05): each morning poll had a few panels
# zeroed, so the summed Lifetime dropped 1-5 MWh and Daily Energy jumped around.
def pvs(*rows):
    return [types.SimpleNamespace(serial_number=1000 + i // 4, port_number=i % 4 + 1,
                                  energy_total=t, energy_daily=d, power=w,
                                  voltage=2300, current=100)
            for i, (t, d, w) in enumerate(rows)]


ph = R({}, [])
ph.logs = []
ph.log = ph.logs.append
tot, day, held, dead = ph._hold_panels(pvs((1_250_000, 80, 300), (1_300_000, 90, 310), (1_200_000, 70, 290)))
assert held == set() and sum(tot) == 3_750_000 and sum(day) == 240
tot, day, held, dead = ph._hold_panels(pvs((1_250_005, 85, 300), (0, 0, 0), (1_200_004, 74, 290)))
assert held == {2} and sum(tot) == 3_750_009 and sum(day) == 249, (held, tot, day)
assert "panels [2] of 3 reported a lower Lifetime" in ph.logs[-1], ph.logs
tot, day, held, dead = ph._hold_panels(pvs((1_250_010, 90, 300), (1_300_020, 95, 310), (1_200_008, 78, 290)))
assert held == set() and sum(day) == 263
# Replaced microinverter on panel 3: held for 9 polls, accepted on the 10th.
for n in range(1, dev._PANEL_RESET_POLLS + 1):
    tot, day, held, dead = ph._hold_panels(pvs((1_250_010, 90, 300), (1_300_020, 95, 310), (500 + n, 5, 280)))
    assert (held == {3}) == (n < dev._PANEL_RESET_POLLS), (n, held)
assert tot[2] == 500 + dev._PANEL_RESET_POLLS and "new baseline" in ph.logs[-1], ph.logs
print("panel hold checks OK")


# "A panel stopped producing": 30 min below 5 W while the others produce; fires once.
class IdleDev(TrigDev):
    def __init__(self):
        super().__init__()
        self.tokens = []

    async def _trigger(self, card, tokens):
        self.fired.append(card)
        self.tokens.append(tokens)


clock = [0.0]
_real_time = dev.time
dev.time = types.SimpleNamespace(monotonic=lambda: clock[0], time=_real_time.time)
try:
    idl = IdleDev()
    sunny = lambda w2: pvs((1, 0, 3000), (1, 0, w2), (1, 0, 2900))  # noqa: E731
    for minute in range(0, 31, 5):                     # panel 2 dead in full sun
        clock[0] = minute * 60
        asyncio.run(idl._check_idle_panels(sunny(0)))
    assert idl.fired == ["panel_not_producing"] and idl.tokens == [{"panel": 2}], idl.fired
    clock[0] = 60 * 60
    asyncio.run(idl._check_idle_panels(sunny(0)))
    assert len(idl.fired) == 1                          # once per episode
    asyncio.run(idl._check_idle_panels(sunny(400)))   # back: re-armed
    for minute in range(61, 120, 5):                   # dusk: everyone low, never fires
        clock[0] = minute * 60
        asyncio.run(idl._check_idle_panels(pvs((1, 0, 100), (1, 0, 0), (1, 0, 150))))
    # A held panel reporting 0 W is a dead microinverter, not a bad reading to
    # ignore: it must still fire (12-05 follow-up).
    for minute in range(120, 156, 5):
        clock[0] = minute * 60
        asyncio.run(idl._check_idle_panels(sunny(0)))
    assert len(idl.fired) == 2 and idl.tokens[-1] == {"panel": 2}, (idl.fired, idl.tokens)
finally:
    dev.time = _real_time
print("idle panel checks OK")


# 12-05 follow-up A: a panel that dies after producing is held for Lifetime/Daily,
# but after _PANEL_RESET_POLLS all-zero polls it must show 0 W (not a frozen last
# value) and still be seen by the idle check. All zeros never become the Lifetime.
dp = R({}, [])
dp.logs = []
dp.log = dp.logs.append
dp._hold_panels(pvs((1_250_000, 80, 300), (1_300_000, 90, 310), (1_200_000, 70, 290)))
zeroed = ((1_250_000, 80, 300), (0, 0, 0), (1_200_000, 70, 290))
for n in range(1, dev._PANEL_RESET_POLLS + 1):
    tot, day, held, dead = dp._hold_panels(pvs(*zeroed))
    assert dead == ({2} if n >= dev._PANEL_RESET_POLLS else set()), (n, dead)
assert held == {2} and sum(tot) == 3_750_000 and sum(day) == 240, (held, tot, day)
assert any("nothing but zeros" in line for line in dp.logs), dp.logs
print("dead panel hold checks OK")


# 12-05 follow-up B: a whole row with no serial number keeps the identity that
# position had in the previous poll, so the hold still catches it.
ns = R({}, [])
ns._hold_panels(pvs((1_250_000, 80, 300), (1_300_000, 90, 310), (1_200_000, 70, 290)))
blank = pvs((1_250_000, 80, 300), (0, 0, 0), (1_200_000, 70, 290))
blank[1].serial_number, blank[1].port_number = 0, 0
tot, day, held, dead = ns._hold_panels(blank)
assert held == {2} and sum(tot) == 3_750_000 and sum(day) == 240, (held, tot, day)
print("panel without serial checks OK")


# 12-05 follow-up C: Daily Energy never drops on an incomplete poll (a panel held,
# or fewer panels than configured) — DTU total or panel sum, same rule. A complete
# poll may come back lower (dawn reset) and is still accepted.
class PollDTU:
    def __init__(self, obj):
        self.obj = obj

    async def async_get_real_data_new(self):
        return self.obj


def poll_data(rows, dtu_w, dtu_daily):
    return types.SimpleNamespace(
        device_serial_number="1", dtu_power=dtu_w * 10, dtu_daily_energy=dtu_daily,
        pv_data=rows, tgs_data=[],
        sgs_data=[types.SimpleNamespace(voltage=2300, current=100, frequency=5000,
                                        temperature=300, warning_number=0)],
    )


def poll_dev(panel_count=3):
    d = R({"panel_count": panel_count}, drv._build_capabilities(panel_count, False, False))
    d._get_sunrise_sunset = lambda: None
    d.homey = types.SimpleNamespace(
        i18n=types.SimpleNamespace(get_language=lambda: "en"), flow=types.SimpleNamespace())
    d.logs = []
    d.log = d.logs.append
    return d


pe = poll_dev()
pe._dtu = PollDTU(poll_data(pvs((1_250_000, 80, 300), (1_300_000, 90, 310), (1_200_000, 70, 290)), 120, 0))
asyncio.run(pe._poll_standard())
assert abs(pe.vals["meter_power.today"] - 0.24) < 1e-9, pe.vals
pe._dtu = PollDTU(poll_data(pvs((1_250_000, 80, 300), (0, 0, 0), (1_200_000, 70, 290)), 120, 0))
asyncio.run(pe._poll_standard())
assert abs(pe.vals["meter_power.today"] - 0.24) < 1e-9, pe.vals      # held panel: no drop
pe._dtu = PollDTU(poll_data(pvs((1_250_000, 80, 300), (1_300_000, 90, 310)), 120, 0))
asyncio.run(pe._poll_standard())
# A row missing entirely keeps its last Daily in the sum (the hold), so the tile
# still does not drop — and Panel Count is not consulted (1.1.34).
assert abs(pe.vals["meter_power.today"] - 0.24) < 1e-9, pe.vals
pe._dtu = PollDTU(poll_data(pvs((1_250_000, 5, 300), (1_300_000, 5, 310), (1_200_000, 5, 290)), 120, 0))
asyncio.run(pe._poll_standard())
assert abs(pe.vals["meter_power.today"] - 0.015) < 1e-9, pe.vals     # complete poll: accepted
print("daily on incomplete poll checks OK")


# Same poll path, tile side: the dead panel shows 0 W after the threshold while
# Lifetime keeps the last good sum (never reset to 0).
td = poll_dev()
td._dtu = PollDTU(poll_data(pvs((1_250_000, 80, 300), (1_300_000, 90, 310), (1_200_000, 70, 290)), 300, 0))
asyncio.run(td._poll_standard())
assert td.vals["measure_power.pv2"] == 31 and td.vals["meter_power"] == 3750.0, td.vals
for _ in range(dev._PANEL_RESET_POLLS):
    td._dtu = PollDTU(poll_data(pvs((1_250_000, 80, 300), (0, 0, 0), (1_200_000, 70, 290)), 300, 0))
    asyncio.run(td._poll_standard())
assert td.vals["measure_power.pv2"] == 0 and td.vals["measure_power.pv1"] == 30, td.vals
assert td.vals["meter_power"] == 3750.0, td.vals
print("dead panel tile checks OK")


# 12-05 follow-up D: a held panel's Daily from yesterday must not leak into today
# (its Lifetime is still held at dawn, so the stored Daily would be added).
md = MR({}, {"dailyLocalDate": "2026-11-22", "dailyStale": False})
md._panel_held = {(1000, 1): [1_250_000, 2300, 0]}
md._local_date = _on("2026-11-23")
asyncio.run(md._maybe_reset_daily())
assert md._panel_held[(1000, 1)] == [1_250_000, 0.0, 0], md._panel_held
print("held daily across midnight checks OK")


# 12-05 review: the Daily clamp must not apply to a poll that is "incomplete"
# forever — Panel Count above the real number of panels, or a dead panel.
# Otherwise yesterday's total (which the DTU still reports for a few polls after
# production starts) is written once and then locked in for the whole day.
mis = poll_dev(panel_count=4)                      # configured 4, the DTU has 3
mis._dtu = PollDTU(poll_data(pvs((1_250_000, 5200, 300), (1_300_000, 0, 310), (1_200_000, 0, 290)), 120, 5200))
asyncio.run(mis._poll_standard())                  # dawn: the DTU still shows yesterday
assert abs(mis.vals["meter_power.today"] - 5.2) < 1e-9, mis.vals
mis._dtu = PollDTU(poll_data(pvs((1_250_000, 50, 300), (1_300_000, 0, 310), (1_200_000, 0, 290)), 120, 50))
asyncio.run(mis._poll_standard())                  # DTU resets: the tile must follow
assert abs(mis.vals["meter_power.today"] - 0.05) < 1e-9, mis.vals

dead_d = poll_dev()                                # 3 panels, panel 2 dies
dead_d._dtu = PollDTU(poll_data(pvs((1_250_000, 5200, 300), (1_300_000, 0, 310), (1_200_000, 0, 290)), 120, 5200))
asyncio.run(dead_d._poll_standard())
for _ in range(dev._PANEL_RESET_POLLS):            # held -> dead, still all zeros
    dead_d._dtu = PollDTU(poll_data(pvs((1_250_000, 5200, 300), (0, 0, 0), (1_200_000, 0, 290)), 120, 5200))
    asyncio.run(dead_d._poll_standard())
dead_d._dtu = PollDTU(poll_data(pvs((1_250_000, 50, 300), (0, 0, 0), (1_200_000, 0, 290)), 120, 50))
asyncio.run(dead_d._poll_standard())
assert abs(dead_d.vals["meter_power.today"] - 0.05) < 1e-9, dead_d.vals
print("daily stuck-total checks OK")


# 1.1.34: a panel that disappears from the poll entirely (the DTU sends fewer
# rows than before) keeps its last totals in the sum, and Lifetime Energy is no
# longer gated on Panel Count (never lowered since 1.1.26, so a value above the
# rows the DTU sends froze the meter for good).
def prow(sn, port, total, daily, power):
    return types.SimpleNamespace(serial_number=sn, port_number=port, energy_total=total,
                                 energy_daily=daily, power=power, voltage=2300, current=100)


rows3 = [prow(1000, 1, 1_250_000, 80, 300), prow(1000, 2, 1_300_000, 90, 310),
         prow(1000, 3, 1_200_000, 70, 290)]
mp = R({}, [])
mp._hold_panels(rows3)
tot, day, held, dead = mp._hold_panels([rows3[0], rows3[2]])   # port 2 missing entirely
assert sum(tot) == 3_750_000 and sum(day) == 240, (tot, day)
assert all(not isinstance(k[0], str) for k in mp._panel_held), mp._panel_held
# Same row count, other identities (10D3 a311 -> a303): never add the old ones on top.
tot, day, held, dead = mp._hold_panels([prow(77, p.port_number, p.energy_total, p.energy_daily, p.power)
                                        for p in rows3])
assert sum(tot) == 3_750_000, tot
print("missing panel checks OK")

lp = poll_dev(panel_count=4)                                    # 4 configured, 3 real
lp._dtu = PollDTU(poll_data(rows3, 120, 0))
asyncio.run(lp._poll_standard())
assert lp.vals["meter_power"] == 3750.0, lp.vals                # written, not skipped
lp._dtu = PollDTU(poll_data([prow(1000, 1, 1_250_100, 90, 300), prow(1000, 2, 1_300_100, 100, 310),
                             prow(1000, 3, 1_200_100, 80, 290)], 120, 0))
asyncio.run(lp._poll_standard())
assert lp.vals["meter_power"] == 3750.3, lp.vals                # and keeps advancing
print("lifetime without panel count checks OK")


# warning_number counts today's warnings (S-Miles says Normal while it reads 4/5,
# HA shows it climbing 36 -> 40 over a day): show the count, never a fault.
from app.lib.fault_codes import describe_warning_count  # noqa: E402

assert describe_warning_count(0) == "OK"
assert describe_warning_count(1) == "1 warning today"
assert describe_warning_count(5, "nl") == "5 waarschuwingen vandaag"
assert describe_warning_count(5, "xx") == "5 warnings today"
wc = R({}, ["alarm_generic", "fault_description"])
wc.homey = types.SimpleNamespace(i18n=types.SimpleNamespace(get_language=lambda: "en"))
src = types.SimpleNamespace(frequency=6000, temperature=300)
asyncio.run(wc._apply_shared_electrical_caps(src, 5))
assert wc.vals["alarm_generic"] is False and wc.vals["fault_description"] == "5 warnings today", wc.vals
print("warning count checks OK")
