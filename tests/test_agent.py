"""Offline tests of agent.py: the empty-turn retry and the tool list (no model, no server)."""

import asyncio
import os
import sys
import unittest
from unittest import mock

sys.path.insert(
    0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "agents")
)
from strands.models.openai import OpenAIModel  # noqa: E402

from hello_gemma import agent as A  # noqa: E402

EMPTY = [{"messageStart": {"role": "assistant"}}, {"messageStop": {}}]
TEXT = [{"contentBlockDelta": {"delta": {"text": "It is 9:00 in Tokyo."}}}]
BLANK_TEXT = [{"contentBlockDelta": {"delta": {"text": "  \n"}}}]
TOOL = [{"contentBlockStart": {"start": {"toolUse": {"name": "get_current_time"}}}}]


def scripted(turns):
    """A stand-in for OpenAIModel.stream that plays one scripted turn per call."""
    calls = []

    async def stream(self, *args, **kwargs):
        calls.append(1)
        for e in turns[len(calls) - 1]:
            yield e

    return stream, calls


def run(turns, retry="1"):
    stream, calls = scripted(turns)
    model = A.RetryEmptyOpenAIModel(
        client_args={"base_url": "http://127.0.0.1:9/v1", "api_key": "local"},
        model_id="gemma-4-e2b",
    )

    async def collect():
        return [e async for e in model.stream([])]

    with (
        mock.patch.object(OpenAIModel, "stream", stream),
        mock.patch.dict(os.environ, {"GEMMA_RETRY_EMPTY": retry}),
    ):
        return asyncio.run(collect()), len(calls)


class Retry(unittest.TestCase):
    def test_text_on_first_try_is_passed_through(self):
        events, calls = run([TEXT])
        self.assertEqual((events, calls), (TEXT, 1))

    def test_tool_call_counts_as_a_reply(self):
        events, calls = run([TOOL])
        self.assertEqual((events, calls), (TOOL, 1))

    def test_empty_turn_is_asked_again(self):
        events, calls = run([EMPTY, TEXT])
        self.assertEqual((events, calls), (TEXT, 2))

    def test_whitespace_only_text_is_empty(self):
        events, calls = run([BLANK_TEXT, TOOL])
        self.assertEqual((events, calls), (TOOL, 2))

    def test_three_empty_turns_return_the_last(self):
        events, calls = run([EMPTY, EMPTY, EMPTY])
        self.assertEqual((events, calls), (EMPTY, 3))

    def test_retry_off_asks_once(self):
        events, calls = run([EMPTY, TEXT], retry="0")
        self.assertEqual((events, calls), (EMPTY, 1))


class Tools(unittest.TestCase):
    def names(self, diff):
        with mock.patch.dict(os.environ, {"GEMMA_DIFF_TOOL": diff}):
            return sorted(A.make_agent(callback_handler=None).tool_names)

    def test_difference_tool_on_by_default(self):
        self.assertEqual(
            self.names("1"),
            ["get_current_time", "get_time_difference", "get_weather"],
        )

    def test_difference_tool_off(self):
        self.assertEqual(self.names("0"), ["get_current_time", "get_weather"])


if __name__ == "__main__":
    unittest.main()
