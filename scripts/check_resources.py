"""Read-only Windows resource check; never stops processes or changes settings."""
import ctypes
from pathlib import Path
import shutil

ROOT = Path(__file__).resolve().parents[1]


def resources() -> tuple[float, float]:
    class Memory(ctypes.Structure):
        _fields_ = [("length", ctypes.c_ulong), ("load", ctypes.c_ulong)] + [
            (name, ctypes.c_ulonglong) for name in ("total", "available", "page_total", "page_available", "virtual_total", "virtual_available", "extended")
        ]
    state = Memory()
    state.length = ctypes.sizeof(state)
    if not ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(state)):
        raise RuntimeError("Windows memory query failed")
    return shutil.disk_usage(ROOT).free / 2**30, state.available / 2**30


def require_resources() -> None:
    disk, memory = resources()
    print(f"Project disk free: {disk:.2f} GiB; available RAM: {memory:.2f} GiB", flush=True)
    if disk < 6 or memory < 3:
        raise SystemExit("Need at least 6 GiB disk and 3 GiB available RAM for setup/model verification. Close memory-heavy apps normally and retry; no settings changes needed.")


if __name__ == "__main__":
    require_resources()
