"""Read a real modem once with the integration's client and parser (no Home Assistant).

Usage:  python live_probe.py <host> <secrets.yaml> <user_key> <password_key>

The credentials are read from a Home Assistant secrets file so they never appear
on the command line. Serial number and MAC address are not printed. Nothing is
written to the modem.
"""
from __future__ import annotations

import asyncio
import importlib.util
import json
import pathlib
import re
import sys
from datetime import datetime

import aiohttp

PKG = pathlib.Path(__file__).resolve().parent.parent / "custom_components" / "sagemcom_fast3896"
if not PKG.exists():  # files copied flat next to this script
    PKG = pathlib.Path(__file__).resolve().parent


def _load(name: str):
    spec = importlib.util.spec_from_file_location(name, PKG / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


api = _load("api")
parser = _load("parser")


def read_secret(path: str, key: str) -> str | None:
    for line in pathlib.Path(path).read_text(encoding="utf-8").splitlines():
        m = re.match(rf"^\s*{re.escape(key)}\s*:\s*(.*?)\s*$", line)
        if m:
            v = m.group(1)
            if len(v) >= 2 and v[0] == v[-1] and v[0] in "\"'":
                v = v[1:-1]
            return v
    return None


async def main() -> None:
    host, secrets, ukey, pkey = sys.argv[1:5]
    user, pw = read_secret(secrets, ukey), read_secret(secrets, pkey)
    if not user or not pw:
        sys.exit("credentials not found in the secrets file")
    async with aiohttp.ClientSession() as session:
        client = api.Fast3896Client(session, host, user, pw)
        info = await client.async_get_device_info()
        print("device info keys:", sorted(info))
        print("unique id present:", bool(info.get("SerialNumber") or info.get("MACAddress")))
        print("model:", info.get("ModelName"), "| fw:", info.get("SoftwareVersion"))

        t0 = datetime.now()
        raw = await client.async_poll(read_event_log=True)
        print(f"poll took {(datetime.now() - t0).total_seconds():.1f}s")

    docsis = parser.summarize_docsis(raw)
    docsis.pop("downstreams")
    docsis.pop("upstreams")
    print("docsis:", json.dumps(docsis))
    print("memory used %:", parser.memory_used_percent(raw.get("Device/DeviceInfo/MemoryStatus")))
    print("ethernet totals (down, up):", parser.ethernet_totals(raw.get("ethernet")))
    print("uptime:", raw.get("Device/DeviceInfo/UpTime"), "reboots:", raw.get("Device/DeviceInfo/RebootCount"),
          "cause:", raw.get("Device/WatchDog/LastRebootCause"), raw.get("Device/WatchDog/LastRebootSource"))
    log = raw.get("event_log")
    print("event log:", f"{len(log.splitlines())} lines" if log else f"none ({raw.get('event_log_error')})")
    if log:
        now = datetime.now().astimezone()
        res = parser.parse_event_log(log, {}, now, now.tzinfo, tail=5)
        print("failures 24h:", res["failures_24h"], "| last:", res["last_failure_time"], res["last_failure"])


if __name__ == "__main__":
    asyncio.run(main())
