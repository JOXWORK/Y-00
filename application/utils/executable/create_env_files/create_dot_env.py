from pathlib import Path


def main():
    ROOT_DIR = Path(__file__).cwd()
    ENV_DIR = ROOT_DIR / "application" / "environment"

    if not ENV_DIR.exists():
        raise Exception(f"Environment dir does not exists [ENV_DIR={ENV_DIR}]")

    for object in ENV_DIR.rglob("*"):
        if not object.is_file():
            continue

        obj_dir = object.parent
        obj_filename = object.name

        env_filename = obj_filename.replace(".template", "")
        env_file = obj_dir / env_filename

        env_file.touch()


if __name__ == "__main__":
    main()
