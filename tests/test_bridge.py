import io
import json
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch
import urllib.error

from calcgpt import api, cli, connection, credentials, protocol
from calcgpt.memory import ChatMemory


def response(text="4", **extra):
    data = {"output": [{"type": "message", "content": [{"type": "output_text", "text": text}]}]}
    data.update(extra)
    return io.BytesIO(json.dumps(data).encode())


def device(port="/dev/cu.usbmodemONE", serial="ONE", **kwargs):
    return connection.Device(port, 0x16C0, 0x05E1, serial, kwargs.get("product", "TI-84 Plus CE"))


class ProtocolTests(unittest.TestCase):
    def test_fragmented_and_coalesced_frames(self):
        parser = protocol.Lines()
        self.assertEqual(parser.feed(b"H\nQ:HEL"), [b"H"])
        self.assertEqual(parser.feed(b"LO\r\nQ:1+2\n"), [b"Q:HELLO", b"Q:1+2"])

    def test_overlong_frame_recovers(self):
        parser = protocol.Lines()
        self.assertEqual(parser.feed(b"Q:" + b"x"*241 + b"\nH\n"), [b"", b"H"])
        self.assertEqual(parser.feed(b"Q:" + b"x"*240 + b"\n"), [b"Q:" + b"x"*240])

    def test_maximum_prompt_accepts_split_crlf(self):
        parser = protocol.Lines()
        self.assertEqual(parser.feed(b"Q:" + b"x"*240 + b"\r"), [])
        self.assertEqual(parser.feed(b"\n"), [b"Q:" + b"x"*240])
        self.assertEqual(parser.feed(b"Q:bad\rdata\nH\n"), [b"", b"H"])

    def test_display_is_ascii_bounded_and_cannot_inject_frames(self):
        value = protocol.display_text("π × 2\nR\n" + "x"*2000)
        self.assertTrue(value.startswith("pi * 2 R "))
        self.assertTrue(value.endswith("[TRUNCATED]"))
        self.assertLessEqual(len(value), protocol.MAX_ANSWER)
        self.assertNotIn("\n", value)
        value.encode("ascii")

    def test_invalid_input_never_calls_backend(self):
        backend = Mock(return_value="4")
        for bad in [b"Q:", b"garbage", b"Q:\xff", b"Q: ", b"Q:\x00", b"Q:"+b"x"*241]:
            self.assertTrue(protocol.process_line(bad, backend).startswith(b"E:"))
        backend.assert_not_called()
        self.assertEqual(protocol.process_line(b"H", backend), b"R\n")
        backend.assert_not_called()

    def test_partial_serial_writes(self):
        class Serial:
            def __init__(self): self.out = bytearray()
            def write(self, data):
                self.out.extend(data[:5])
                return min(5, len(data))
            def flush(self): pass
        serial = Serial()
        data = b"A:" + b"a"*180 + b"\n"
        connection.write_all(serial, data)
        self.assertEqual(serial.out, data)

    def test_zero_write_fails(self):
        with self.assertRaises(RuntimeError):
            connection.write_all(Mock(write=Mock(return_value=0)), b"R\n")


class APITests(unittest.TestCase):
    def test_request_settings_and_history(self):
        history = [{"role": "user", "content": "2+2"}]
        opener = Mock(return_value=response())
        self.assertEqual(api.ask_openai(history, "test-model", "fake-key", open_url=opener), "4")
        request = opener.call_args.args[0]
        data = json.loads(request.data)
        self.assertEqual(request.full_url, api.ENDPOINT)
        self.assertEqual(data["input"], history)
        self.assertFalse(data["store"])
        self.assertEqual(data["max_output_tokens"], 1000)
        self.assertEqual(data["reasoning"], {"effort": "low"})
        self.assertEqual(request.get_header("Authorization"), "Bearer fake-key")

    def test_optional_reasoning(self):
        opener = Mock(return_value=response())
        api.ask_openai([], "test-model", "fake", reasoning="auto", open_url=opener)
        self.assertNotIn("reasoning", json.loads(opener.call_args.args[0].data))

    def test_error_messages_are_specific_sanitized_and_not_retried(self):
        for status in (400, 401, 403, 404, 429, 500):
            opener = Mock(side_effect=urllib.error.HTTPError(api.ENDPOINT, status, "private secret", {}, io.BytesIO(b"secret body")))
            with self.assertRaises(api.APIError) as context:
                api.ask_openai([], "test", "fake", open_url=opener)
            self.assertIn(str(status), str(context.exception))
            self.assertNotIn("secret", str(context.exception))
            opener.assert_called_once()

    def test_timeout_no_retry(self):
        opener = Mock(side_effect=TimeoutError())
        with self.assertRaises(api.APIError):
            api.ask_openai([], "test", "fake", open_url=opener)
        opener.assert_called_once()

    def test_malformed_and_empty_responses(self):
        for raw in [b"no json", b"[]", b"{}", b'{"status":"failed","error":{"message":"secret"}}']:
            with self.assertRaises(api.APIError):
                api.ask_openai([], "test", "fake", open_url=Mock(return_value=io.BytesIO(raw)))

    def test_incomplete_answer_is_marked(self):
        result = api.ask_openai([], "test", "fake", open_url=Mock(return_value=response(status="incomplete")))
        self.assertIn("INCOMPLETE", result)

    def test_oversize_response_is_bounded(self):
        with self.assertRaises(api.APIError):
            api.ask_openai([], "test", "fake", open_url=Mock(return_value=io.BytesIO(b"x"*1_000_001)))

    def test_redirects_do_not_forward_credentials(self):
        self.assertIsNone(api._NoRedirect().redirect_request(None, None, 302, "", {}, "https://elsewhere.invalid"))


class MemoryTests(unittest.TestCase):
    def test_bounded_history_roles_and_reset(self):
        backend = Mock(return_value="Answer")
        memory = ChatMemory(backend, 2)
        for question in ("one", "two", "three", "four"):
            memory.answer(question)
        messages = backend.call_args.args[0]
        self.assertEqual([m["role"] for m in messages], ["user", "assistant", "user", "assistant", "user"])
        self.assertEqual([m["content"] for m in messages[::2]], ["two", "three", "four"])
        before = backend.call_count
        self.assertIn("cleared", memory.answer(" new  chat "))
        self.assertEqual(backend.call_count, before)
        self.assertFalse(memory.turns)

    def test_failure_does_not_pollute_context(self):
        backend = Mock(side_effect=api.APIError("rejected"))
        memory = ChatMemory(backend)
        with self.assertRaises(api.APIError): memory.answer("one")
        self.assertFalse(memory.turns)

    def test_zero_history_sends_only_current_question(self):
        backend = Mock(return_value="ok")
        memory = ChatMemory(backend, 0)
        memory.answer("one")
        memory.answer("two")
        self.assertEqual(backend.call_args.args[0], [{"role": "user", "content": "two"}])


class ConnectionTests(unittest.TestCase):
    def test_metadata_filter_and_explicit_selection(self):
        other = device(product="Unrelated CDC device")
        self.assertIsNone(connection.choose_device([other])[0])
        self.assertEqual(connection.choose_device([other], exact=other.port)[0], other)
        good = device()
        self.assertEqual(connection.choose_device([other, good], serial_number="ONE")[0], good)

    def test_multiple_calculators_not_guessed(self):
        first, second = device(), device("/dev/cu.usbmodemTWO", "TWO")
        self.assertIsNone(connection.choose_device([first, second])[0])
        self.assertEqual(connection.choose_device([first, second], serial_number="TWO")[0], second)
        self.assertIsNone(connection.choose_device([second], pinned=first.identity)[0])

    def test_reconnect_preserves_context_without_replaying_requests(self):
        class StopLoop(Exception): pass
        class Serial:
            def __init__(self, parts): self.parts = iter(parts); self.out = bytearray()
            def __enter__(self): return self
            def __exit__(self, *args): return False
            def read(self, count):
                try: return next(self.parts)
                except StopIteration: raise OSError("unplugged")
            def write(self, data): self.out.extend(data); return len(data)
            def flush(self): pass
        first = device()
        changed_port = device("/dev/cu.usbmodemNEW", "ONE")
        wrong_device = device("/dev/cu.usbmodemTWO", "TWO")
        snapshots = iter([[], [first], [changed_port], [wrong_device]])
        sessions = [Serial([b"H\nQ:HEL", b"LO\nQ:UNFINISHED"]), Serial([b"Q:FOLLOWUP\n"])]
        connect = Mock(side_effect=sessions)
        backend = Mock(return_value="ok")
        memory = ChatMemory(backend)
        sleeps = 0
        def sleep(_):
            nonlocal sleeps
            sleeps += 1
            if sleeps == 4: raise StopLoop()
        with self.assertRaises(StopLoop):
            connection.watch(discover=lambda: next(snapshots), connect=connect,
                             answer=memory.answer, sleep=sleep, present=lambda _: True, log=Mock())
        self.assertEqual(connect.call_count, 2)
        self.assertEqual(backend.call_count, 2)
        self.assertEqual(backend.call_args.args[0], [
            {"role": "user", "content": "HELLO"}, {"role": "assistant", "content": "ok"},
            {"role": "user", "content": "FOLLOWUP"}])
        self.assertIn(b"A:ok\n", sessions[1].out)

    def test_disconnect_during_generation_does_not_write_stale_answer(self):
        active = True
        serial = Mock(read=Mock(return_value=b"Q:HELLO\n"), write=Mock(side_effect=lambda b: len(b)))
        def answer(question):
            nonlocal active
            active = False
            return "ok"
        connection.serve_link(serial, "port", answer, present=lambda _: active, log=Mock())
        self.assertEqual(serial.write.call_count, 1)
        serial.write.assert_called_with(b"R\n")

    def test_standby_makes_no_backend_or_connection_calls(self):
        backend, connect = Mock(), Mock()
        with self.assertRaises(KeyboardInterrupt):
            connection.watch(discover=lambda: [], connect=connect, answer=backend,
                             sleep=Mock(side_effect=KeyboardInterrupt), log=Mock())
        backend.assert_not_called()
        connect.assert_not_called()


class CredentialTests(unittest.TestCase):
    @patch("calcgpt.credentials.sys.platform", "darwin")
    def test_long_key_saved_privately_and_verified(self):
        key = "sk-" + "a"*220
        run = Mock(side_effect=[SimpleNamespace(returncode=0), SimpleNamespace(returncode=0, stdout=key+"\n")])
        credentials.save_key(key, account="testuser", run=run)
        first = run.call_args_list[0]
        self.assertNotIn(key, " ".join(first.args[0]))
        self.assertIn(key, first.kwargs["input"])
        self.assertNotIn("shell", first.kwargs)
        self.assertTrue(first.kwargs["capture_output"])

    @patch("calcgpt.credentials.sys.platform", "darwin")
    def test_truncation_is_reported_without_secret(self):
        key = "sk-" + "a"*220
        run = Mock(side_effect=[SimpleNamespace(returncode=0), SimpleNamespace(returncode=0, stdout=key[:128])])
        with self.assertRaises(RuntimeError) as context:
            credentials.save_key(key, account="testuser", run=run)
        self.assertNotIn(key[:30], str(context.exception))

    @patch("calcgpt.credentials.sys.platform", "darwin")
    def test_command_injection_rejected_before_subprocess(self):
        run = Mock()
        for key in ["sk-"+"a"*30+"\nquit", "sk-"+"a"*30+";test", "not-a-secret"]:
            with self.assertRaises(RuntimeError): credentials.save_key(key, account="testuser", run=run)
        run.assert_not_called()

    def test_environment_precedence_is_visible(self):
        key = "sk-"+"b"*30
        with patch.dict("os.environ", {"OPENAI_API_KEY": key}), patch.object(credentials, "read_key") as read:
            log = Mock()
            self.assertEqual(credentials.load_key(log), key)
            read.assert_not_called()
            self.assertIn("overrides Keychain", log.call_args.args[0])

    @patch("calcgpt.credentials.sys.stdin.isatty", return_value=False)
    def test_noninteractive_prompt_fails_closed(self, _):
        with self.assertRaises(RuntimeError): credentials.prompt_key()


class CLITests(unittest.TestCase):
    def test_numeric_limits(self):
        for args in [["--history", "13"], ["--poll", "nan"], ["--timeout", "inf"],
                     ["--max-output-tokens", "0"], ["--port", "/dev/other"]]:
            with self.subTest(args=args), patch("sys.stderr", new=io.StringIO()), self.assertRaises(SystemExit):
                cli.main(args)

    @patch("calcgpt.cli.sys.platform", "darwin")
    def test_echo_does_not_load_key_or_make_api_request(self):
        with patch.dict("sys.modules", {"serial": Mock()}), patch.object(cli, "load_key") as load, \
             patch.object(cli, "ask_openai") as api_call, patch.object(cli, "watch") as watch, \
             patch("sys.stdout", new=io.StringIO()):
            self.assertEqual(cli.main(["--echo"]), 0)
            self.assertIn("USB TEST OK", watch.call_args.kwargs["answer"]("HELLO"))
            load.assert_not_called()
            api_call.assert_not_called()

    @patch("calcgpt.cli.sys.platform", "darwin")
    def test_save_key_is_separate_from_running_bridge(self):
        with patch.object(cli, "prompt_key", return_value="fake"), patch.object(cli, "save_key") as save, \
             patch.object(cli, "watch") as watch, patch("sys.stdout", new=io.StringIO()):
            self.assertEqual(cli.main(["--save-key"]), 0)
            save.assert_called_once_with("fake")
            watch.assert_not_called()


if __name__ == "__main__":
    unittest.main()
