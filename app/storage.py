import json
from pathlib import Path
from threading import Lock

lock = Lock()

def read_json(path):
    path_obj = Path(path)
    if not path_obj.exists():
        return {}
    with lock:
        with open(path_obj, "r", encoding="utf-8") as f:
            return json.load(f)

def write_json(path, data):
    path_obj = Path(path)
    with lock:
        tmp = path_obj.with_suffix(".tmp")
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        tmp.replace(path_obj)
