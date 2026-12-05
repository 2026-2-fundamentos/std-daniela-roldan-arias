"""Normalización explícita de los formatos presentes en ventas.csv."""

from datetime import datetime
import re
import unicodedata

COLUMNS = [
    "supplier_id",
    "supplier",
    "country",
    "city",
    "purchase_date",
    "amount",
    "discount",
    "weight",
    "units",
    "unit_price",
    "contact_email",
]
MISSING = {"", "n/a", "na", "null", "none"}
CITY_NAMES = {
    "bogota": "Bogotá",
    "medellin": "Medellín",
    "sopo": "Sopó",
    "tenjo": "Tenjo",
}
SUPPLIERS = [
    "IBM Colombia S.A.S.",
    "Microsoft Colombia Inc.",
    "Grupo Éxito S.A.",
    "Ecopetrol S.A.",
    "Cementos Argos S.A.",
    "Bancolombia S.A.",
    "Google Colombia Ltda.",
    "Amazon Web Services Colombia",
    "Oracle Colombia Ltda.",
    "Siemens S.A.S.",
    "Alpina Productos Alimenticios",
    "Postobón S.A.",
    "Claro Colombia",
    "Nutresa S.A.",
    "SAP Colombia S.A.S.",
    "Schneider Electric",
    "ABB Colombia Ltda.",
    "Sura S.A.",
    "Telefónica Colombia",
    "Corona S.A.S.",
]


def text(value):
    return " ".join(str(value).strip().split()) if value is not None else ""


def normalized_key(value):
    ascii_text = (
        unicodedata.normalize("NFKD", text(value)).encode("ascii", "ignore").decode()
    )
    return re.sub(r"[^a-z0-9]", "", ascii_text.lower())


SUPPLIER_NAMES = {normalized_key(value): value for value in SUPPLIERS}


def supplier(value):
    return SUPPLIER_NAMES.get(normalized_key(value), text(value))


def city(value):
    return CITY_NAMES[normalized_key(value)]


def country(value):
    if normalized_key(value) not in {"co", "col", "colombia"}:
        raise ValueError(f"Unsupported country: {value}")
    return "COL"


def money(value):
    value = text(value).lower().replace("cop", "").replace("$", "").replace(" ", "")
    if value in MISSING:
        return None
    multiplier = 1000 if value.endswith("k") else 1
    value = value.removesuffix("k")
    # A final two-digit group is decimal; preceding separators are thousands.
    decimal = re.search(r"[.,](\d{2})$", value)
    if decimal:
        whole = re.sub(r"[.,]", "", value[: decimal.start()])
        value = whole + "." + decimal.group(1)
    else:
        value = re.sub(r"[.,]", "", value)
    return float(value) * multiplier


def discount(value):
    value = text(value).lower()
    if value in MISSING:
        return None
    number = float(value.replace("%", ""))
    number = number / 100 if "%" in value or number > 1 else number
    if not 0 <= number <= 1:
        raise ValueError("Discount outside [0, 1]")
    return number


def weight(value):
    value = text(value).lower().replace(",", ".")
    if value in MISSING:
        return None
    match = re.fullmatch(r"([0-9.]+)\s*(kg|g|ton)?", value)
    if not match:
        raise ValueError(f"Invalid weight: {value}")
    return float(match[1]) * {None: 1, "kg": 1, "g": 0.001, "ton": 1000}[match[2]]


def units(value):
    value = text(value).lower()
    return None if value in MISSING else int(value)


def purchase_date(value):
    # Slash dates prefer day/month; month/day is used only when day/month is invalid.
    for format_string in (
        "%Y-%m-%d",
        "%Y/%m/%d",
        "%d/%m/%Y",
        "%m/%d/%Y",
        "%d-%m-%y",
        "%d.%m.%Y",
    ):
        try:
            return datetime.strptime(text(value), format_string).date().isoformat()
        except ValueError:
            continue
    raise ValueError(f"Invalid date: {value}")


def email(value):
    value = text(value).lower()
    return value if re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+", value) else None
