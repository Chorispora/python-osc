import asyncio

import pytest

from pythonosc.dispatcher import Dispatcher
from pythonosc.osc_bundle_builder import IMMEDIATELY, OscBundleBuilder
from pythonosc.osc_message import OscMessage
from pythonosc.osc_message_builder import OscMessageBuilder


def message(address: str) -> OscMessage:
    return OscMessageBuilder(address=address).build()


def dispatch(dispatcher: Dispatcher, data: bytes, use_async: bool) -> list[str]:
    client_address = ("127.0.0.1", 1234)
    if use_async:
        return asyncio.run(
            dispatcher.async_call_handlers_for_packet(data, client_address)
        )
    return dispatcher.call_handlers_for_packet(data, client_address)


@pytest.mark.parametrize("use_async", [False, True])
def test_register_mapping_from_callback(use_async: bool) -> None:
    dispatcher = Dispatcher()

    def configure(_address: str) -> str:
        dispatcher.map("/next", lambda _address: "/mapped")
        return "/configured"

    dispatcher.map("/configure", configure)
    dispatcher.set_default_handler(lambda _address: "/default")
    bundle = OscBundleBuilder(IMMEDIATELY)
    for address in ("/configure", "/next", "/missing"):
        bundle.add_content(message(address))

    assert dispatch(dispatcher, bundle.build().dgram, use_async) == [
        "/configured",
        "/mapped",
        "/default",
    ]


@pytest.mark.parametrize("use_async", [False, True])
def test_callback_removal_takes_effect_on_the_next_message(use_async: bool) -> None:
    dispatcher = Dispatcher()

    def remove(_address: str) -> str:
        dispatcher.unmap("/update", removed)
        return "/remove"

    def removed(_address: str) -> str:
        return "/old"

    dispatcher.map("/update", remove)
    dispatcher.map("/update", removed)

    assert dispatch(dispatcher, message("/update").dgram, use_async) == [
        "/remove",
        "/old",
    ]
    assert [
        handler.callback for handler in dispatcher.handlers_for_address("/update")
    ] == [remove]
