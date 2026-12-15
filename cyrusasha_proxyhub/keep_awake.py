"""Opt-in Windows execution state, owned by the calling UI thread."""
from __future__ import annotations

import ctypes
import math
import sys
import time

ES_CONTINUOUS = 0x80000000
ES_SYSTEM_REQUIRED = 0x00000001


class KeepAwake:
    def __init__(self, *, clock=time.monotonic, request=None):
        self._clock = clock
        self._request = request
        self._deadline = None

    @property
    def supported(self):
        return self._request is not None or sys.platform == "win32"

    @property
    def active(self):
        return self._deadline is not None

    def _apply(self, flags):
        if self._request is not None:
            return self._request(flags)
        if not self.supported:
            return 0
        func = ctypes.windll.kernel32.SetThreadExecutionState
        func.argtypes = [ctypes.c_uint32]
        func.restype = ctypes.c_uint32
        return func(flags)

    def start(self, minutes):
        if type(minutes) is not int or not 1 <= minutes <= 720:
            raise ValueError("Duration must be an integer from 1 to 720 minutes.")
        if not self._apply(ES_CONTINUOUS | ES_SYSTEM_REQUIRED):
            raise OSError("Windows rejected the sleep prevention request.")
        self._deadline = self._clock() + minutes * 60

    def remaining(self):
        if not self.active:
            return 0
        return max(0, math.ceil(self._deadline - self._clock()))

    def expire(self):
        if self.active and self._clock() >= self._deadline:
            self.stop()

    def stop(self):
        if self.active and self._apply(ES_CONTINUOUS):
            self._deadline = None
