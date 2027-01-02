"""UltraF command-line interface."""
from __future__ import annotations

import argparse
import os

from ultraf._version import __version__

from . import output


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="ultraf", description="UltraF API framework")
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    subparsers = parser.add_subparsers(dest="command")

    run = subparsers.add_parser("run", help="Run an application with a production ASGI server")
    run.add_argument("location", nargs="?", default="main:app")
    run.add_argument("--host", default=os.getenv("ULTRAF_HOST", "127.0.0.1"))
    run.add_argument("--port", type=int, default=os.getenv("ULTRAF_PORT", "8000"))
    run.add_argument("--workers", type=int, default=os.getenv("ULTRAF_WORKERS", "1"))
    run.add_argument("--studio", action="store_true",
                     help="Mount the Studio UI/API under /studio (production config)")
    run.add_argument("--log-level", default=os.getenv("ULTRAF_LOG_LEVEL", "info"))

    dev = subparsers.add_parser("dev", help="Run a development server")
    dev.add_argument("location", nargs="?", default="main:app")
    dev.add_argument("--host", default=os.getenv("ULTRAF_HOST", "127.0.0.1"))
    dev.add_argument("--port", type=int, default=os.getenv("ULTRAF_PORT", "8000"))
    dev.add_argument("--reload", action="store_true")
    dev.add_argument("--no-studio", action="store_true",
                     help="Do not mount the Studio UI/API under /studio")
    dev.add_argument("--log-level", default=os.getenv("ULTRAF_LOG_LEVEL", "info"))

    create = subparsers.add_parser("create", help="Create a project")
    create.add_argument("directory", nargs="?", default=".")
    create.add_argument("--name")

    test = subparsers.add_parser("test", help="Run tests")
    test.add_argument("path", nargs="?", default="tests")
    test.add_argument("args", nargs=argparse.REMAINDER)

    routes = subparsers.add_parser("routes", help="List application routes")
    routes.add_argument("location", nargs="?", default="main:app")

    database = subparsers.add_parser("database", help="Manage database migrations")
    database_commands = database.add_subparsers(dest="database_command")
    for name in ("migrate", "status"):
        command = database_commands.add_parser(name)
        command.add_argument("location", nargs="?", default="main:app")
        command.add_argument("--directory", "-d", help="Directory containing SQL migrations")

    deploy = subparsers.add_parser("deploy", help="Validate deployment configuration")
    deploy.add_argument("target", nargs="?", default="docker")
    deploy.add_argument("--config", help="Path to a deployment configuration file")

    benchmark = subparsers.add_parser("benchmark", help="Run benchmark scenarios")
    benchmark.add_argument("scenario", nargs="?")

    subparsers.add_parser("doctor", help="Diagnose the local installation")
    subparsers.add_parser("security", help="Run repository security checks")

    logs = subparsers.add_parser("logs", help="Read application logs")
    logs.add_argument("path", nargs="?", default="logs/ultraf.log")
    logs.add_argument("lines", nargs="?", type=int, default=100)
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

            run_command(
                args.location,
                args.host,
                args.port,
                args.workers,
                log_level=args.log_level,
                studio=args.studio,
            )
        elif args.command == "dev":
            from .commands.dev import run as dev_command

            dev_command(
                args.location,
                args.host,
                args.port,
                args.reload,
                log_level=args.log_level,
                studio=not args.no_studio,
            )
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
        elif args.command == "database":
            if not args.database_command:
                parser.error("database requires migrate or status")
            from .commands.database import run as database_command

            database_command(
                args.location,
                args.database_command,
                directory=args.directory,
            )
        elif args.command == "deploy":
            from .commands.deploy import run as deploy_command

            deploy_command(args.target, config=args.config)
        elif args.command == "benchmark":
            from .commands.benchmark import run as benchmark_command

            benchmark_command(args.scenario)
        elif args.command == "security":
            from .commands.security import run as security_command

            return security_command()
        elif args.command == "logs":
            from .commands.logs import run as logs_command

            logs_command(args.path, args.lines)
        return 0
    except (ImportError, AttributeError, ValueError, FileNotFoundError, RuntimeError) as exc:
        output.print_error(str(exc))
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
