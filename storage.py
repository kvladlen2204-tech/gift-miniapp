import json
from pathlib import Path

DATA_FILE = Path("data/gifts.json")


def _load():
    if not DATA_FILE.exists():
        return {}
    return json.loads(DATA_FILE.read_text(encoding="utf-8"))


def _save(data):
    DATA_FILE.parent.mkdir(exist_ok=True)
    DATA_FILE.write_text(
        json.dumps(data, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )


def save_gift(recipient: str, items: list, viewer_id: str | None = None):
    """
    recipient — метка набора ('forB' / 'forC')
    items — список словарей вида {"type": "photo"/"video", "file_id": ..., "caption": ...}
    viewer_id — Telegram ID того, кому можно смотреть (если None — пока никому)
    """
    data = _load()
    data[recipient] = {"items": items, "viewer_id": viewer_id}
    _save(data)


def get_gift(recipient: str):
    return _load().get(recipient)


def set_viewer(recipient: str, viewer_id: str):
    data = _load()
    if recipient in data:
        data[recipient]["viewer_id"] = viewer_id
        _save(data)
