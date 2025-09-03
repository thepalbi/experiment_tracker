import argparse
import os
from pathlib import Path

from alembic import command
from alembic.config import Config


def _alembic_config() -> Config:
    here = Path(__file__).resolve().parent.parent.parent
    cfg = Config(str(here / "alembic.ini"))
    # allow overriding db url via env var used in env.py
    return cfg


def cmd_init_db(args):
    cfg = _alembic_config()
    command.upgrade(cfg, "head")
    print("Database is up to date.")


def main():
    parser = argparse.ArgumentParser(description="Tracker manager CLI")
    sub = parser.add_subparsers(dest="command", required=True)
    upgrade_parser = sub.add_parser("upgrade", help="Run migrations up to head")
    upgrade_parser.set_defaults(func=cmd_init_db)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
