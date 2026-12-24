from unittest import mock

import pytest

from pythonosc.udp_client import UDPClient


@pytest.mark.parametrize(
    ("default", "override", "expected"), [(None, 0.25, 0.0), (0.4, 0.0, 0.4)]
)
def test_receive_restores_constructor_default_after_an_override(
    default, override, expected
):
    current = 0.0
    seen = []

    def settimeout(value):
        nonlocal current
        current = value

    def recv(size):
        seen.append(current)
        return b"data"

    with mock.patch("socket.socket") as factory:
        factory.return_value.settimeout.side_effect = settimeout
        factory.return_value.recv.side_effect = recv
        client = UDPClient("127.0.0.1", 31337, timeout=default)
        assert client.receive(timeout=override) == b"data"
        assert client.receive() == b"data"

    assert seen == [override, expected]
