"""UltraF command-line interface."""
import argparse
from . import output


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="ultraf", description="UltraF API framework")
    parser.add_argument("--version", action="version", version="%(prog)s 0.1.0")
    subparsers = parser.add_subparsers(dest="command")

    run = subparsers.add_parser("run", help="Run an application")
    run.add_argument("location", nargs="?", default="main:app")
    run.add_argument("--host", default="0.0.0.0")
    run.add_argument("--port", type=int, default=8000)
    run.add_argument("--workers", type=int, default=1)

    dev = subparsers.add_parser("dev", help="Run a development server")
    dev.add_argument("location", nargs="?", default="main:app")
    dev.add_argument("--host", default="127.0.0.1")
    dev.add_argument("--port", type=int, default=8000)
    dev.add_argument("--reload", action="store_true")

    create = subparsers.add_parser("create", help="Create a project")
    create.add_argument("directory", nargs="?", default=".")
    create.add_argument("--name")

    test = subparsers.add_parser("test", help="Run tests")
    test.add_argument("path", nargs="?", default="tests")
    test.add_argument("args", nargs=argparse.REMAINDER)

    routes = subparsers.add_parser("routes", help="List routes")
    routes.add_argument("location", nargs="?", default="main:app")

    for name in ("benchmark", "doctor", "security", "database", "deploy", "logs"):
        command = subparsers.add_parser(name)
        command.add_argument("args", nargs=argparse.REMAINDER)
    return parser


def main(argv=None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.command is None:
        parser.print_help()
        return 0
    try:
        if args.command == "run":
            from .commands.run import run as run_command
            run_command(args.location, args.host, args.port, args.workers)
        elif args.command == "dev":
            from .commands.dev import run as dev_command
            dev_command(args.location, args.host, args.port, args.reload)
        elif args.command == "create":
            from .commands.create import run as create_command
            create_command(args.directory, args.name)
        elif args.command == "test":
            from .commands.test import run as test_command
            return test_command(args.path, *args.args)
        elif args.command == "routes":
            from .commands.routes import run as routes_command
            routes_command(args.location)
        elif args.command == "doctor":
            from .commands.doctor import run as doctor_command
            doctor_command()
        elif args.command in {"benchmark", "security", "database", "deploy", "logs"}:
            module = __import__(f"ultraf.cli.commands.{args.command}", fromlist=["run"])
            module.run(*args.args)
        return 0
    except (ImportError, ValueError, FileNotFoundError) as exc:
        output.print_error(str(exc))
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
