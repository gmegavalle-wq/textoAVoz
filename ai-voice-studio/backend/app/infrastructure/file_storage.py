from pathlib import Path

from pathvalidate import sanitize_filename


class OutputStorage:
    def __init__(self, output_dir: Path) -> None:
        self.output_dir = output_dir.resolve()
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def resolve_output(self, filename: str) -> Path:
        safe_name = sanitize_filename(Path(filename).name)
        if not safe_name or safe_name != filename:
            raise FileNotFoundError("Archivo no encontrado.")

        path = (self.output_dir / safe_name).resolve()
        if self.output_dir not in path.parents and path != self.output_dir:
            raise FileNotFoundError("Archivo no encontrado.")

        if not path.is_file():
            raise FileNotFoundError("Archivo no encontrado.")

        return path
