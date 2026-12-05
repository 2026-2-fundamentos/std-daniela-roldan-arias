"""Generalizaciones compartidas; no contiene correspondencias de identidades."""

from uuid import uuid4

REGIONS = {
    "Barranquilla": "Caribe",
    "Cartagena": "Caribe",
    "Cali": "Pacífica",
    "Bello": "Andina",
    "Bogotá": "Andina",
    "Bucaramanga": "Andina",
    "Envigado": "Andina",
    "Itagüí": "Andina",
    "Manizales": "Andina",
    "Medellín": "Andina",
    "Pereira": "Andina",
    "Rionegro": "Andina",
}
OCCUPATIONS = {
    "Comerciante": "Comercio y oficios",
    "Técnico electricista": "Comercio y oficios",
    "Docente": "Salud y educación",
    "Enfermera": "Salud y educación",
    "Médico": "Salud y educación",
    "Abogada": "Servicios profesionales",
    "Administradora": "Servicios profesionales",
    "Analista financiera": "Servicios profesionales",
    "Arquitecta": "Servicios profesionales",
    "Contadora": "Servicios profesionales",
    "Diseñadora gráfica": "Tecnología y diseño",
    "Ingeniero de sistemas": "Tecnología y diseño",
}
OUTPUT_COLUMNS = [
    "loyalty_card_number",
    "annual_spend",
    "customer_id",
    "age_group",
    "region",
    "occupation_group",
]


def customer_ids(count):
    # Etiquetas aleatorias por entrega; no son hashes predecibles de documentos.
    identifiers = set()
    while len(identifiers) < count:
        identifiers.add("CUST-" + uuid4().hex[:12].upper())
    return sorted(identifiers)
