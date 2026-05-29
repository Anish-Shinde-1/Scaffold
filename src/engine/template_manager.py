import json
from pathlib import Path


class TemplateManager:
    def __init__(self):
        self.base_dir = Path(__file__).resolve().parent
        self.base_dir.mkdir(parents=True, exist_ok=True)
        self.file = self.base_dir / "templates.json"
        self.templates = self.load_templates()

    def load_templates(self):

        if not self.file.exists():
            self.file.write_text(json.dumps({"templates": {}}, indent=4))
            return {}

        try:
            data = json.loads(self.file.read_text())
            return data.get("templates", {})
        except json.JSONDecodeError:
            print("Warning: templetes.json has been corrupted.")

            ans = (
                input(
                    "Do you want to recreate the templates file from scratch?   [y/n] :"
                )
                .strip()
                .lower()
                .startswith("y")
            )
            if ans:
                self.file.write_text(json.dumps({"templates": {}}, indent=4))
            else:
                print("Exiting scaffold")
                raise Exception("JSON file Corrupted")

            return {}

    def save_templates(self):
        data = {"templates": self.templates}
        self.file.write_text(json.dumps(data, indent=4))

    def add_template(self, name, blueprint):
        if name in self.templates:
            ans = (
                input(
                    f"Template {name} already exists. Do you want to overwrite? [y/n]:"
                )
                .strip()
                .lower()
                .startswith("y")
            )

            if not ans:
                print("Template not saved")
                return

        self.templates[name] = blueprint
        self.save_templates()
        print(f"Template '{name}' saved successfully.")

    def get_template(self, name):
        if name not in self.templates:
            raise KeyError(f"Template {name} not found")

        return self.templates[name]

    def list_templates(self):
        if not self.templates:
            print("No templates saved yet")
            return

        print("Saved templates:")
        for name, blueprint in self.templates.items():
            print(f"- {name} : {blueprint}")

    def delete_template(self, name):
        if name not in self.templates:
            raise KeyError(f"Template {name} not found")

        del self.templates[name]
        self.save_templates()
        print(f"Successfully deleted template '{name}'.")
