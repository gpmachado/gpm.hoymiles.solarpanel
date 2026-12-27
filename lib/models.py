"""DTU and inverter model names, read from the first 4 digits of the serial
number (tables in hoymiles_wifi). Information only — nothing depends on it."""

from hoymiles_wifi.hoymiles import get_dtu_model_name, get_inverter_model_name


def _name(lookup, serial: str) -> str:
    try:
        name = lookup(serial)
    except (ValueError, IndexError):  # not a hexadecimal serial
        return "Unknown"
    # The 4 model digits identify no one, and are what a support request needs.
    return f"Unknown ({serial[:4].upper()})" if name == "Unknown" else name


def dtu_model(serial: str) -> str:
    """Model of a DTU from its serial as stored in the dtu_sn setting (hex text)."""
    name = _name(get_dtu_model_name, serial)
    return "Built-in DTU" if name == "DTUBI" else name  # HMS-…W: DTU inside the inverter


def inverter_model(serial: int) -> str:
    """Model of a microinverter from its serial as sent in the panel data."""
    return _name(get_inverter_model_name, f"{serial:x}")
