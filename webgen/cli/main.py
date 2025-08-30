import argparse
from webgen.utils.utils import TOOL_NAME, VERSION, AUTHOR, WEBSITE, DEBUG_MODE, CSS_PREPROCESSOR
from webgen.lister.lister import list_files
from webgen.finder.finder import find_files
from webgen.generator.generator import Generator
from webgen.server.server import host_project
from webgen.cli.interactive import start_interactive_mode


def main():
    parser = argparse.ArgumentParser(
        description=f"{TOOL_NAME} - {VERSION}\nBy {AUTHOR} | {WEBSITE}"
    )
    subparsers = parser.add_subparsers(dest="command", help="Sub-commands")

    # Sub-command: process (single HTML file)
    process_parser = subparsers.add_parser(
        "process", help="Process a single HTML file"
    )
    process_parser.add_argument("input", help="Input HTML file")
    process_parser.add_argument("output", help="Output directory")
    process_parser.add_argument(
        "--preprocessor",
        choices=["none", "sass", "less"],
        default=CSS_PREPROCESSOR,
        help="Specify CSS preprocessor (none, sass, or less)"
    )

    # Sub-command: project (entire project directory)
    project_parser = subparsers.add_parser(
        "project", help="Process an entire project directory"
    )
    project_parser.add_argument("input", help="Input project directory")
    project_parser.add_argument("output", help="Output directory")
    project_parser.add_argument(
        "--preprocessor",
        choices=["none", "sass", "less"],
        default=CSS_PREPROCESSOR,
        help="Specify CSS preprocessor (none, sass, or less)"
    )
    project_parser.add_argument(
        "--framework",
        choices=["none", "react", "vue", "svelte"],
        default="none",
        help="Specify frontend framework (none, react, vue, or svelte)"
    )

    # Sub-command: backend (process backend code)
    backend_parser = subparsers.add_parser(
        "backend", help="Generate frontend code from backend code"
    )
    backend_parser.add_argument("input", help="Input backend code file")
    backend_parser.add_argument(
        "output", help="Output directory for frontend code"
    )

    # Sub-command: serve (host a project)
    serve_parser = subparsers.add_parser(
        "serve", help="Host a generated project"
    )
    serve_parser.add_argument("path", help="Path to the project directory")

    # Sub-command: list (list files)
    list_parser = subparsers.add_parser(
        "list", help="List files in a directory"
    )
    list_parser.add_argument("path", help="Path to the directory")
    list_parser.add_argument(
        "--hidden", action="store_true", help="Show hidden files"
    )

    # Sub-command: find (find files)
    find_parser = subparsers.add_parser("find", help="Find files in a directory")
    find_parser.add_argument("path", help="Path to the directory")
    find_parser.add_argument("pattern", help="Glob pattern to search for")

    # Sub-command: component (generate a UI component)
    component_parser = subparsers.add_parser(
        "component", help="Generate a UI component"
    )
    component_parser.add_argument("description", help="Description of the component")
    component_parser.add_argument("output", help="Output directory")
    component_parser.add_argument(
        "--framework",
        choices=["none", "react", "vue", "svelte"],
        default="none",
        help="Specify frontend framework (none, react, vue, or svelte)"
    )

    # Sub-command: interactive (start interactive mode)
    interactive_parser = subparsers.add_parser(
        "interactive", help="Start interactive mode"
    )

    args = parser.parse_args()

    if args.command == "process":
        generator = Generator(preprocessor=args.preprocessor)
        generator.process_file(args.input, args.output)
    elif args.command == "project":
        generator = Generator(preprocessor=args.preprocessor, framework=args.framework)
        generator.process_project(args.input, args.output)
    elif args.command == "backend":
        generator = Generator()
        generator.process_backend(args.input, args.output)
    elif args.command == "serve":
        host_project(args.path)
    elif args.command == "list":
        list_files(args.path, hidden=args.hidden)
    elif args.command == "find":
        find_files(args.path, args.pattern)
    elif args.command == "component":
        generator = Generator(framework=args.framework)
        generator.process_component(args.description, args.output)
    elif args.command == "interactive":
        start_interactive_mode()
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
