from pathlib import Path
from colorama import Fore, Style


def list_files(path: str, hidden: bool = False):
    try:
        p = Path(path)
        if not p.exists():
            print(f"{Fore.RED}✗ Path '{path}' does not exist."
                  f"{Style.RESET_ALL}")
            return

        for item in sorted(p.iterdir()):
            if not hidden and item.name.startswith('.'):
                continue
            if item.is_dir():
                print(f"{Fore.BLUE}{item.name}/{Style.RESET_ALL}")
            else:
                print(item.name)
    except Exception as e:
        print(f"{Fore.RED}✗ Error listing files: {e}{Style.RESET_ALL}")
