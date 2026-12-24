import pytest

from pythonosc.osc_message_builder import OscMessageBuilder


@pytest.mark.parametrize(
    ("value", "argument_type"),
    [
        ([1, 2], ["i"]),
        ([1], ["i", "i"]),
        ([[1, 2]], [["i"]]),
        ([1], []),
    ],
)
def test_explicit_array_length_mismatch_leaves_builder_unchanged(value, argument_type):
    builder = OscMessageBuilder(address="/example")
    builder.add_arg(0)
    with pytest.raises(ValueError, match="same length"):
        builder.add_arg(value, argument_type)
    builder.add_arg([1, 2], ["i", "i"])
    assert builder.build().params == [0, [1, 2]]


def test_explicit_array_accepts_empty_and_aligned_nested_values():
    builder = OscMessageBuilder(address="/example")
    builder.add_arg([], [])
    builder.add_arg([[1, 2], []], [["i", "i"], []])
    assert builder.build().params == [[], [[1, 2], []]]
