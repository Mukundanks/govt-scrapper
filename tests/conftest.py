"""Shared pytest fixtures."""

import socket
from typing import NoReturn

import pytest


def _refuse_network(*args: object, **kwargs: object) -> NoReturn:
    """Stand-in for socket functions: always refuses."""
    raise RuntimeError("Network access is not allowed in tests")


@pytest.fixture(autouse=True)
def block_network(monkeypatch: pytest.MonkeyPatch) -> None:
    """Make any attempt to open a network connection fail.

    This enforces spec section 6: tests never contact a live site. They use
    the saved sample pages in tests/fixtures/ instead.
    """
    monkeypatch.setattr(socket.socket, "connect", _refuse_network)
    monkeypatch.setattr(socket, "create_connection", _refuse_network)
