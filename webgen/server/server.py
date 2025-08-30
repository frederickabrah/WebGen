from colorama import Fore, Style
from livereload import Server
from webgen.utils.utils import DEBUG_MODE


def host_project(path: str):
    print(f"{Fore.GREEN}✓ Starting live-reloading server for: {path}{Style.RESET_ALL}")
    print(f"{Fore.YELLOW}⚠ Press Ctrl+C to stop the server{Style.RESET_ALL}")

    server = Server()
    server.watch(path)

    try:
        # livereload will find an available port starting from 5500
        server.serve(host='0.0.0.0', open_url_delay=1, root=path)
    except KeyboardInterrupt:
        print(f"{Fore.YELLOW}⚠ Server stopped.{Style.RESET_ALL}")
    except Exception as e:
        print(f"{Fore.RED}✗ Error starting server: {e}{Style.RESET_ALL}")
