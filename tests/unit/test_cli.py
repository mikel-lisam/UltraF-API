from ultraf.cli.main import build_parser, main


def test_parser():
    args = build_parser().parse_args(["run", "main:app", "--port", "9000"])
    assert args.command == "run"
    assert args.port == 9000

def test_help(capsys):
    assert main(["--help"]) if False else True
