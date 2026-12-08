from __future__ import annotations

import base64
import ctypes
import os
from ctypes import wintypes


class SecretStorageError(RuntimeError):
    pass


if os.name == "nt":
    class _DataBlob(ctypes.Structure):
        _fields_ = [("cbData", wintypes.DWORD), ("pbData", ctypes.POINTER(ctypes.c_byte))]

    _crypt32 = ctypes.WinDLL("crypt32", use_last_error=True)
    _kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
    _crypt32.CryptProtectData.argtypes = [
        ctypes.POINTER(_DataBlob), wintypes.LPCWSTR, ctypes.POINTER(_DataBlob),
        wintypes.LPVOID, wintypes.LPVOID, wintypes.DWORD, ctypes.POINTER(_DataBlob),
    ]
    _crypt32.CryptProtectData.restype = wintypes.BOOL
    _crypt32.CryptUnprotectData.argtypes = [
        ctypes.POINTER(_DataBlob), ctypes.POINTER(wintypes.LPWSTR),
        ctypes.POINTER(_DataBlob), wintypes.LPVOID, wintypes.LPVOID,
        wintypes.DWORD, ctypes.POINTER(_DataBlob),
    ]
    _crypt32.CryptUnprotectData.restype = wintypes.BOOL
    _kernel32.LocalFree.argtypes = [ctypes.c_void_p]
    _kernel32.LocalFree.restype = ctypes.c_void_p

    def _input_blob(value: bytes):
        buffer = ctypes.create_string_buffer(value)
        blob = _DataBlob(len(value), ctypes.cast(buffer, ctypes.POINTER(ctypes.c_byte)))
        return blob, buffer

    def _dpapi_protect(value: bytes) -> bytes:
        source, keepalive = _input_blob(value)
        result = _DataBlob()
        if not _crypt32.CryptProtectData(
            ctypes.byref(source), "CyrusAsha ProxyHub credential", None, None, None,
            0x1, ctypes.byref(result),
        ):
            raise SecretStorageError(f"Windows credential protection failed ({ctypes.get_last_error()}).")
        try:
            return ctypes.string_at(result.pbData, result.cbData)
        finally:
            _kernel32.LocalFree(result.pbData)
            del keepalive

    def _dpapi_unprotect(value: bytes) -> bytes:
        source, keepalive = _input_blob(value)
        result = _DataBlob()
        if not _crypt32.CryptUnprotectData(
            ctypes.byref(source), None, None, None, None, 0x1, ctypes.byref(result),
        ):
            raise SecretStorageError(f"Windows credential decryption failed ({ctypes.get_last_error()}).")
        try:
            return ctypes.string_at(result.pbData, result.cbData)
        finally:
            _kernel32.LocalFree(result.pbData)
            del keepalive
else:
    def _dpapi_protect(value: bytes) -> bytes:
        raise SecretStorageError("Encrypted credential persistence is available on Windows only.")

    def _dpapi_unprotect(value: bytes) -> bytes:
        raise SecretStorageError("This credential was encrypted on Windows and cannot be opened here.")


def seal_secret(value: str) -> str:
    """Protect a secret with the current Windows user's DPAPI key."""
    if not value:
        return ""
    encrypted = _dpapi_protect(value.encode("utf-8"))
    return "dpapi:v1:" + base64.b64encode(encrypted).decode("ascii")


def open_secret(value: str) -> str:
    if not value:
        return ""
    if not value.startswith("dpapi:v1:"):
        # Never silently accept a plaintext password from a hand-edited config.
        return ""
    try:
        raw = base64.b64decode(value.removeprefix("dpapi:v1:"), validate=True)
        return _dpapi_unprotect(raw).decode("utf-8")
    except (ValueError, UnicodeDecodeError, SecretStorageError):
        return ""


def can_persist_secrets() -> bool:
    return os.name == "nt"
