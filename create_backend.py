import os
import subprocess
import sys

project_name = "backend"
venv_name = "venv"

def run_command(command, cwd=None):
    subprocess.run(command, shell=True, check=True, cwd=cwd)

def create_project_structure():
    structure = {
        "app": {
            "__init__.py": "",
            "main.py": '''from fastapi import FastAPI
from app.api.v1 import user

app = FastAPI()

app.include_router(user.router, prefix="/api/v1")

@app.get("/")
def root():
    return {"message": "FastAPI is running"}
''',

            "api": {
                "__init__.py": "",
                "v1": {
                    "__init__.py": "",
                    "user.py": '''from fastapi import APIRouter

router = APIRouter()

@router.get("/users")
def get_users():
    return [{"id": 1, "name": "John Doe"}]
'''
                }
            },

            "core": {
                "__init__.py": "",
                "config.py": '''from pydantic import BaseSettings

class Settings(BaseSettings):
    app_name: str = "FastAPI App"

settings = Settings()
'''
            },

            "models": {"__init__.py": ""},
            "schemas": {"__init__.py": ""},
            "services": {"__init__.py": ""},
            "repositories": {"__init__.py": ""},
            "db": {"__init__.py": ""}
        },

        "requirements.txt": '''fastapi
uvicorn
pydantic
'''
    }

    def create(base, struct):
        for name, content in struct.items():
            path = os.path.join(base, name)
            if isinstance(content, dict):
                os.makedirs(path, exist_ok=True)
                create(path, content)
            else:
                with open(path, "w", encoding="utf-8") as f:
                    f.write(content)

    os.makedirs(project_name, exist_ok=True)
    create(project_name, structure)


def create_venv_and_install():
    print("📦 Creating virtual environment...")

    run_command(f"{sys.executable} -m venv {venv_name}", cwd=project_name)

    if os.name == "nt":
        python_path = os.path.join(venv_name, "Scripts", "python")
    else:
        python_path = os.path.join(venv_name, "bin", "python")

    print("🔧 Bootstrapping pip...")
    run_command(f'"{python_path}" -m ensurepip --upgrade', cwd=project_name)

    print("⬆️ Upgrading pip...")
    run_command(f'"{python_path}" -m pip install --upgrade pip', cwd=project_name)

    print("📥 Installing dependencies...")
    run_command(f'"{python_path}" -m pip install -r requirements.txt', cwd=project_name)


def main():
    print("🚀 Creating FastAPI project with venv...")
    create_project_structure()
    create_venv_and_install()
    print("✅ Done!")
    print(f"\n👉 Next steps:")
    print(f"cd {project_name}")

    if os.name == "nt":
        print(f"{venv_name}\\Scripts\\activate")
    else:
        print(f"source {venv_name}/bin/activate")

    print("uvicorn app.main:app --reload")


if __name__ == "__main__":
    main()