"""Which team handles a ticket. Two steps use it; a name with `_` is not a step file."""

AREAS = {"bug": "engineering", "billing": "finance", "question": "support"}
OTHER = "support"


def area_of(label: str) -> str:
    return AREAS.get(label, OTHER)
