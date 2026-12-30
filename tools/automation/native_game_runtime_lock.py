"""Hold the VPS automation mutex until release, EOF, or process termination.

Run with an interactive stdin, for example exec_command with tty=True. Send
``ping`` to check ownership and ``release`` to finish the iteration. Windows
releases the mutex even if this process crashes or is terminated.
"""

import argparse
import ctypes
from ctypes import wintypes
import os
import sys


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("acquire",))
    parser.parse_args()
    if os.name != "nt":
        parser.error("This lock targets the Windows VPS")

    kernel = ctypes.WinDLL("kernel32", use_last_error=True)
    kernel.CreateMutexW.argtypes = (ctypes.c_void_p, wintypes.BOOL, wintypes.LPCWSTR)
    kernel.CreateMutexW.restype = wintypes.HANDLE
    kernel.WaitForSingleObject.argtypes = (wintypes.HANDLE, wintypes.DWORD)
    kernel.WaitForSingleObject.restype = wintypes.DWORD
    kernel.ReleaseMutex.argtypes = (wintypes.HANDLE,)
    kernel.ReleaseMutex.restype = wintypes.BOOL
    kernel.CloseHandle.argtypes = (wintypes.HANDLE,)
    kernel.CloseHandle.restype = wintypes.BOOL

    mutex = kernel.CreateMutexW(None, False, "Global\\CODPORT-SP-native-game-runtime")
    if not mutex:
        raise ctypes.WinError(ctypes.get_last_error())
    owned = False
    try:
        result = kernel.WaitForSingleObject(mutex, 0)
        if result == 0x102:  # WAIT_TIMEOUT
            print("NATIVE_GAME_RUNTIME_BUSY", flush=True)
            return 75
        if result not in (0, 0x80):  # WAIT_OBJECT_0, WAIT_ABANDONED
            raise ctypes.WinError(ctypes.get_last_error())
        owned = True
        print(f"NATIVE_GAME_RUNTIME_LOCKED pid={os.getpid()}", flush=True)
        for line in sys.stdin:
            command = line.strip()
            if command == "release":
                break
            if command == "ping":
                print("NATIVE_GAME_RUNTIME_LOCK_HELD", flush=True)
        return 0
    finally:
        if owned:
            kernel.ReleaseMutex(mutex)
        kernel.CloseHandle(mutex)


if __name__ == "__main__":
    sys.exit(main())
