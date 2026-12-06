from pathlib import Path


def resolve_dataset_path(filename: str) -> Path:
    """Resolve a dataset CSV path, checking `dataset/` at repo root first."""
    backend_dir = Path(__file__).resolve().parent.parent
    repo_root = backend_dir.parent
    candidates = [
        repo_root / 'dataset' / filename,
        repo_root / filename,
        backend_dir / filename,
    ]
    for path in candidates:
        if path.exists():
            return path
    return candidates[0]
