"""Shared pytest configuration for the daqpyutils tests.

Tests marked `network` need to reach PyPI and are skipped by default, so the
suite passes without a web proxy. Pass `--run-network` to run every test.
"""

import pytest


def pytest_addoption(parser: pytest.Parser) -> None:
    """Add the --run-network option."""
    parser.addoption(
        "--run-network",
        action="store_true",
        default=False,
        help="Also run tests marked 'network', which need to reach PyPI.",
    )


def pytest_collection_modifyitems(
    config: pytest.Config, items: list[pytest.Item]
) -> None:
    """Skip tests marked `network` unless --run-network was given."""
    if config.getoption("--run-network"):
        return

    skip_network = pytest.mark.skip(
        reason="Needs network access to PyPI; use --run-network to run it."
    )
    for item in items:
        if "network" in item.keywords:
            item.add_marker(skip_network)
