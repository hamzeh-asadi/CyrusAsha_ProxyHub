import unittest

from cyrusasha_proxyhub.keep_awake import ES_CONTINUOUS, ES_SYSTEM_REQUIRED, KeepAwake


class KeepAwakeTests(unittest.TestCase):
    def test_expiry_clears_request_once(self):
        clock = [0]
        calls = []
        guard = KeepAwake(clock=lambda: clock[0], request=lambda flags: calls.append(flags) or 1)
        guard.start(1)
        self.assertEqual(guard.remaining(), 60)
        clock[0] = 59.25
        guard.expire()
        self.assertEqual(guard.remaining(), 1)
        clock[0] = 60
        guard.expire()
        guard.stop()
        self.assertFalse(guard.active)
        self.assertEqual(calls, [ES_CONTINUOUS | ES_SYSTEM_REQUIRED, ES_CONTINUOUS])

    def test_explicit_cancel_and_restart(self):
        clock = [0]
        guard = KeepAwake(clock=lambda: clock[0], request=lambda _: 1)
        guard.start(1)
        clock[0] = 30
        guard.start(2)
        self.assertEqual(guard.remaining(), 120)
        guard.stop()
        self.assertFalse(guard.active)

    def test_validation_and_api_failure(self):
        guard = KeepAwake(request=lambda _: 0)
        for duration in [0, 721, -1, True, 2.5]:
            with self.assertRaises(ValueError):
                guard.start(duration)
        with self.assertRaises(OSError):
            guard.start(1)
        self.assertFalse(guard.active)
