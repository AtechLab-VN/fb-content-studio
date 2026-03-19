import os

# Tên dự án
project_name = ""

# Cấu trúc thư mục
folders = [
    f"{project_name}frontend/src/components",
    f"{project_name}frontend/src/pages",
    f"{project_name}frontend/src/services",
    f"{project_name}frontend/src/store",
    f"{project_name}frontend/docs",
]

# Tạo các thư mục
for folder in folders:
    os.makedirs(folder, exist_ok=True)
    print(f"Created folder: {folder}")

# Tạo file README.md và .gitignore cơ bản
files = [
    f"{project_name}/README.md",
    f"{project_name}/.gitignore"
]

for file in files:
    with open(file, "w") as f:
        if file.endswith("README.md"):
            f.write(f"# {project_name}\n\nProject description here.")
        elif file.endswith(".gitignore"):
            f.write("*.pyc\n__pycache__/\nnode_modules/\n.env\n")
    print(f"Created file: {file}")