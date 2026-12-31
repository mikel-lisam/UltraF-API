"""Create a new UltraF project."""
from pathlib import Path

TEMPLATE_DIR = Path(__file__).parents[1] / "templates" / "project"

def create_project(directory: str | Path, name: str | None = None) -> Path:
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=True)
    name = name or directory.name
    values = {"project_name": name, "app_name": name.replace("-", "_")}
    for template in TEMPLATE_DIR.iterdir():
        if template.is_file():
            content = template.read_text()
            for key, value in values.items():
                content = content.replace("{{ " + key + " }}", value).replace("{{" + key + "}}", value)
            (directory / template.name.removesuffix(".j2")).write_text(content)
    return directory

def run(directory: str = ".", name: str | None = None) -> None:
    path = create_project(directory, name)
    print(f"Created UltraF project in {path}")
