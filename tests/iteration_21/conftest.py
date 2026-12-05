from __future__ import annotations


def pytest_addoption(parser):  # type: ignore[no-untyped-def]
    parser.addoption(
        "--genie-group",
        action="append",
        default=[],
        metavar="GROUP",
        help="run only the selected declarative Genie prompt group; repeat for several groups",
    )
