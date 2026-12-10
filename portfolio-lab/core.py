"""Productivity primitives. No automatic screen/microphone capture or exam solver."""
import re


def organize(text: str) -> dict:
    lines = [s.strip() for s in re.split(r'\n+|(?<=[.!?])\s+', text) if s.strip()]
    actions = [s for s in lines if re.search(r'\b(tarea|pendiente|responsable|entregar|revisar|enviar|confirmar|preparar|actualizar|todo|deadline)\b', s, re.I)]
    return {'summary': lines[:3], 'actions': actions[:12], 'words': len(text.split()),
            'engine': 'Extracción local por reglas; no es un modelo de lenguaje'}
