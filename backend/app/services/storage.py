from pathlib import Path
from uuid import uuid4


class LocalMediaStore:
    """Disk-backed media storage; mount its root on FastAPI's Render disk."""

    def __init__(self, root: str | Path):
        self.root = Path(root).resolve()
        self.root.mkdir(parents=True, exist_ok=True)

    def save(self, filename: str, content: bytes) -> str:
        suffix = Path(filename).suffix.lower()
        key = f"{uuid4().hex}{suffix}"
        target = (self.root / key).resolve()
        if target.parent != self.root:
            raise ValueError("Invalid media path")
        target.write_bytes(content)
        return key

    def resolve(self, key: str) -> Path:
        target = (self.root / key).resolve()
        if target.parent != self.root:
            raise ValueError("Invalid media key")
        return target
