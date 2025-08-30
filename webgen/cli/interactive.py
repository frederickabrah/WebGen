from colorama import Fore, Style
from webgen.generator.generator import Generator
from webgen.utils.utils import DEFAULT_OUTPUT_DIR

def start_interactive_mode():
    print(f"{Fore.CYAN}Welcome to WebGen Interactive Mode!{Style.RESET_ALL}")
    print("Let's generate some code together.")

    while True:
        print(f"\n{Fore.YELLOW}Choose an action:{Style.RESET_ALL}")
        print("1. Process a single HTML file")
        print("2. Process an entire project directory")
        print("3. Generate frontend from backend code")
        print("4. Generate a UI component")
        print("5. Exit")

        choice = input(f"{Fore.GREEN}Enter your choice (1-5): {Style.RESET_ALL}").strip()

        if choice == '1':
            input_file = input("Enter the path to the input HTML file: ").strip()
            output_dir = input(f"Enter the output directory (default: {DEFAULT_OUTPUT_DIR}): ").strip() or DEFAULT_OUTPUT_DIR
            preprocessor = input("Enter CSS preprocessor (none, sass, less - default: none): ").strip() or "none"
            generator = Generator(preprocessor=preprocessor)
            generator.process_file(input_file, output_dir)
        elif choice == '2':
            input_dir = input("Enter the path to the input project directory: ").strip()
            output_dir = input(f"Enter the output directory (default: {DEFAULT_OUTPUT_DIR}): ").strip() or DEFAULT_OUTPUT_DIR
            preprocessor = input("Enter CSS preprocessor (none, sass, less - default: none): ").strip() or "none"
            framework = input("Enter frontend framework (none, react, vue, svelte - default: none): ").strip() or "none"
            generator = Generator(preprocessor=preprocessor, framework=framework)
            generator.process_project(input_dir, output_dir)
        elif choice == '3':
            backend_file = input("Enter the path to the backend code file: ").strip()
            output_dir = input(f"Enter the output directory (default: {DEFAULT_OUTPUT_DIR}): ").strip() or DEFAULT_OUTPUT_DIR
            generator = Generator()
            generator.process_backend(backend_file, output_dir)
        elif choice == '4':
            description = input("Enter a description for the UI component: ").strip()
            output_dir = input(f"Enter the output directory (default: {DEFAULT_OUTPUT_DIR}): ").strip() or DEFAULT_OUTPUT_DIR
            framework = input("Enter frontend framework (none, react, vue, svelte - default: none): ").strip() or "none"
            generator = Generator(framework=framework)
            generator.process_component(description, output_dir)
        elif choice == '5':
            print(f"{Fore.CYAN}Exiting interactive mode. Goodbye!{Style.RESET_ALL}")
            break
        else:
            print(f"{Fore.RED}Invalid choice. Please enter a number between 1 and 5.{Style.RESET_ALL}")
