import asyncio
import socket
from unittest import mock

import pytest

from pythonosc.tcp_client import AsyncTCPClient


async def _enter(client):
    async with client:
        pass


@pytest.mark.parametrize("family", [socket.AF_INET, socket.AF_INET6])
def test_async_tcp_client_passes_the_requested_address_family(family):
    writer = mock.Mock()
    writer.wait_closed = mock.AsyncMock()
    with mock.patch(
        "asyncio.open_connection", return_value=(mock.Mock(), writer)
    ) as open_:
        asyncio.run(_enter(AsyncTCPClient("localhost", 31337, family=family)))
        open_.assert_awaited_once_with("localhost", 31337, family=family)


def test_async_tcp_client_remains_dual_stack_without_an_explicit_family():
    writer = mock.Mock()
    writer.wait_closed = mock.AsyncMock()
    with mock.patch(
        "asyncio.open_connection", return_value=(mock.Mock(), writer)
    ) as open_:
        asyncio.run(_enter(AsyncTCPClient("::1", 31337)))
        open_.assert_awaited_once_with("::1", 31337, family=socket.AF_UNSPEC)
