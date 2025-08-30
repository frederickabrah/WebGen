from pathlib import Path
from colorama import Fore, Style


def find_files(path: str, pattern: str):
    try:
        p = Path(path)
        if not p.exists():
            print(f"{Fore.RED}✗ Path '{path}' does not exist."
                  f"{Style.RESET_ALL}")
            return

        for item in sorted(p.rglob(pattern)):
            print(item)
    except Exception as e:
        print(f"{Fore.RED}✗ Error finding files: {e}{Style.RESET_ALL}")
