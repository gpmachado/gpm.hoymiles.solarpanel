"""Hoymiles Wi-Fi Solar Panel — Python runtime."""

import json
import os
from collections.abc import Mapping
from typing import Any

from homey.app import App

from app.lib import debug
from app.lib.fault_codes import known_fault_names

# ── Debug verbosity ───────────────────────────────────────────────────────────
# True  → every DEBUG line from this app (app.*) and from the hoymiles_wifi
#         library (each DTU request in hex, read lengths, frame format) for all
#         devices, plus one "poll ok" line per poll — `homey app run --remote`.
# False → production. Never publish with True. Remote users get the same per
#         device via the "Debug logging" device setting (auto-off after an hour).
# Secrets the library logs (encryption key/nonce, raw responses holding the
# DTU's Wi-Fi password) are always dropped — see lib/debug.py.
DEBUG_LOG = False


def _app_version() -> str:
    try:
        manifest = os.path.join(os.path.dirname(__file__), "app.json")
        with open(manifest, encoding="utf-8") as f:
            return json.load(f).get("version", "unknown")
    except Exception:
        return "unknown"


def _lib_version() -> str:
    try:
        from importlib.metadata import version
        return version("hoymiles-wifi")
    except Exception:
        return "unknown"


class HoymilesApp(App):

    async def on_init(self) -> None:
        await super().on_init()
        debug.install(force=DEBUG_LOG)
        self.log(f"gpm.hoymiles.solarpanel v{_app_version()} started — hoymiles-wifi {_lib_version()}"
                 f"{' — DEBUG_LOG on' if DEBUG_LOG else ''}")
        self._register_flow_conditions()

    async def on_uninit(self) -> None:
        self.log("App stopped")

    def get_solar_summary(self) -> dict[str, float | None] | None:
        """Totals of all paired DTUs for the Solar Summary widget; None without devices.

        Only reads the devices' last values: no DTU request, no new capability,
        so Homey Energy is not affected.
        """
        devices = self.homey.drivers.get_driver("hoymiles").get_devices()
        if not devices:
            return None

        def total(capability: str, sources: list) -> float | None:
            values = [d.get_capability_value(capability) for d in sources if d.has_capability(capability)]
            values = [v for v in values if v is not None]
            return sum(values) if values else None

        # An unreachable DTU keeps its last power reading, which is no longer true.
        return {
            "power": total("measure_power", [d for d in devices if d.get_available()]),
            "today": total("meter_power.today", devices),
            "total": total("meter_power", devices),
        }

    def _register_flow_conditions(self) -> None:
        """Register run listeners for condition flow cards."""

        async def _is_solar_producing(
            card_arguments: Mapping[str, Any], **kwargs: Any
        ) -> bool:
            device = card_arguments.get("device")
            if not device:
                return False
            power = device.get_capability_value("measure_power") or 0
            return float(power) > 5.0

        async def _has_active_fault(
            card_arguments: Mapping[str, Any], **kwargs: Any
        ) -> bool:
            device = card_arguments.get("device")
            if not device:
                return False
            # fault_description shows today's warning count, not a fault.
            return bool(device.get_capability_value("alarm_generic"))

        async def _fault_is(card_arguments: Mapping[str, Any], **kwargs: Any) -> bool:
            device = card_arguments.get("device")
            fault = card_arguments.get("fault")
            if not device or not fault:
                return False
            name = fault.get("name") if isinstance(fault, dict) else fault
            current = device.get_capability_value("fault_description") or "OK"
            return name == current

        async def _fault_autocomplete(query: str, **kwargs: Any) -> list[dict]:
            device = kwargs.get("device")
            lang = device._lang() if device else "en"
            names = known_fault_names(lang)
            if not device or not bool(device.get_setting("is_hybrid")):
                # No battery on non-hybrid devices — never suggest
                # battery/BMS-specific faults for them.
                names = [n for n in names if "battery" not in n.lower() and "bms" not in n.lower()]
            query_lower = (query or "").lower()
            return [{"name": n} for n in names if query_lower in n.lower()]

        try:
            self.homey.flow.get_condition_card("is_solar_producing") \
                .register_run_listener(_is_solar_producing)
            self.homey.flow.get_condition_card("has_active_fault") \
                .register_run_listener(_has_active_fault)
            fault_is_card = self.homey.flow.get_condition_card("fault_is")
            fault_is_card.register_run_listener(_fault_is)
            fault_is_card.register_argument_autocomplete_listener("fault", _fault_autocomplete)
        except Exception as e:
            self.log(f"Flow condition registration failed: {e}")


homey_export = HoymilesApp
