from __future__ import annotations
import os, json
from pathlib import Path

def ensure_dir(p: str|Path):
    Path(p).mkdir(parents=True, exist_ok=True)

def save_json(path: str|Path, obj):
    ensure_dir(Path(path).parent)
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(obj, f, indent=2)
