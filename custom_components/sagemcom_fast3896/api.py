"""Async client for the XMO JSON API of the Sagemcom F@st 3896 cable modem.

Protocol (as implemented by the modem's own web UI, ``gui-api.js``):

* ``POST http://<host>/cgi/json-req`` with a form field ``req=<JSON>``.
* ``hash_pass = sha512(password)`` (the UI uses an empty salt).
* ``ha1 = sha512(user:nonce:hash_pass)`` (the nonce is empty for ``logIn``).
* ``auth-key = sha512(ha1:request_id:cnonce:JSON:/cgi/json-req)``.

Each read opens a session, reads and logs out, the same way the web UI does.
This module has no Home Assistant dependency so it can be tested on its own.
"""
from __future__ import annotations

import asyncio
import hashlib
import json
import random
from typing import Any

import aiohttp

ENDPOINT = "/cgi/json-req"
UINT_MAX = 4294967295
LOG_XPATH = "Device/DeviceInfo/VendorLogFiles/VendorLogFile[@uid=1]"

# Error descriptions that mean "wrong user or password".
_AUTH_ERRORS = ("XMO_AUTHENTICATION_ERR", "XMO_ACCESS_RESTRICTION_ERR")


def _sha512(value: str) -> str:
    return hashlib.sha512(value.encode()).hexdigest()


class SagemcomError(Exception):
    """Generic error returned by the modem."""


class SagemcomAuthError(SagemcomError):
    """The modem rejected the user name or password."""


class SagemcomConnectionError(SagemcomError):
    """The modem could not be reached."""


class Fast3896Client:
    """Minimal XMO client. All public methods are serialised by a lock, because
    the modem keeps one nonce per session and requests must not interleave."""

    def __init__(
        self,
        session: aiohttp.ClientSession,
        host: str,
        username: str,
        password: str,
        timeout: float = 15,
    ) -> None:
        self._session = session
        self._host = host
        self._url = f"http://{host}{ENDPOINT}"
        self._username = username
        self._password = password
        self._hash_pass = _sha512(password)
        self._timeout = aiohttp.ClientTimeout(total=timeout)
        self._session_id = 0
        self._nonce = ""
        self._request_id = 0
        self._lock = asyncio.Lock()

    @property
    def host(self) -> str:
        return self._host

    # ------------------------------------------------------------------ low level
    async def _post(self, actions: list[dict[str, Any]], priority: bool = False) -> list:
        cnonce = random.randint(0, UINT_MAX)
        ha1 = _sha512(f"{self._username}:{self._nonce}:{self._hash_pass}")
        auth_key = _sha512(f"{ha1}:{self._request_id}:{cnonce}:JSON:{ENDPOINT}")
        payload = {
            "request": {
                "id": self._request_id,
                "session-id": self._session_id,
                "priority": priority,
                "actions": actions,
                "cnonce": cnonce,
                "auth-key": auth_key,
            }
        }
        self._request_id += 1
        try:
            async with self._session.post(
                self._url,
                data={"req": json.dumps(payload, separators=(",", ":"))},
                timeout=self._timeout,
            ) as resp:
                resp.raise_for_status()
                text = await resp.text(errors="replace")
        except (aiohttp.ClientError, asyncio.TimeoutError) as err:
            raise SagemcomConnectionError(f"{type(err).__name__}: {err}") from err
        try:
            data = json.loads(text)
        except ValueError as err:
            raise SagemcomError("invalid JSON reply") from err

        reply = data.get("reply", {})
        desc = reply.get("error", {}).get("description", "")
        if desc not in ("XMO_REQUEST_NO_ERR", ""):
            acts = reply.get("actions") or []
            detail = acts[0].get("error", {}).get("description", "") if acts else ""
            full = f"{desc}/{detail}" if detail else desc
            if any(code in full for code in _AUTH_ERRORS):
                raise SagemcomAuthError(full)
            raise SagemcomError(full)
        return reply.get("actions", [])

    async def _login(self) -> None:
        self._session_id = 0
        self._nonce = ""
        self._request_id = 0
        actions = [
            {
                "id": 0,
                "method": "logIn",
                "parameters": {
                    "user": self._username,
                    "persistent": "true",
                    "session-options": {
                        "nss": [{"name": "gtw", "uri": "http://sagemcom.com/gateway-data"}],
                        "language": "ident",
                        "context-flags": {"get-content-name": True, "local-time": True},
                        "capability-depth": 2,
                        "capability-flags": {
                            "name": True,
                            "default-value": False,
                            "restriction": True,
                            "description": False,
                        },
                        "time-format": "ISO_8601",
                        "write-only-string": "_XMO_WRITE_ONLY_",
                        "undefined-write-only-string": "_XMO_UNDEFINED_WRITE_ONLY_",
                    },
                },
            }
        ]
        acts = await self._post(actions, priority=True)
        try:
            params = acts[0]["callbacks"][0]["parameters"]
            self._session_id = params["id"]
            self._nonce = params["nonce"]
        except (IndexError, KeyError, TypeError) as err:
            raise SagemcomError("unexpected logIn reply") from err

    async def _logout(self) -> None:
        try:
            await self._post([{"id": 0, "method": "logOut"}])
        except SagemcomError:
            pass
        self._session_id = 0
        self._nonce = ""

    async def _get_values(self, xpaths: list[str]) -> dict[str, Any]:
        """Read several xpaths in one request. If any xpath is unknown the whole
        request fails (XMO_REQUEST_ACTION_ERR), so only batch known paths."""
        actions = [
            {"id": i, "method": "getValue", "xpath": x, "options": {}}
            for i, x in enumerate(xpaths)
        ]
        acts = await self._post(actions)
        out: dict[str, Any] = {}
        for act, xpath in zip(acts, xpaths):
            cbs = act.get("callbacks") or []
            if cbs and "parameters" in cbs[0]:
                out[xpath] = cbs[0]["parameters"].get("value")
        return out

    async def _get_optional(self, xpath: str) -> Any:
        try:
            return (await self._get_values([xpath])).get(xpath)
        except SagemcomAuthError:
            raise
        except SagemcomError:
            return None

    async def _rpc(self, xpath: str, method: str, parameters: dict | None = None) -> dict:
        acts = await self._post(
            [{"id": 0, "method": method, "xpath": xpath, "parameters": parameters or {}}]
        )
        cbs = acts[0].get("callbacks") if acts else None
        if not cbs:
            raise SagemcomError(f"{method}: no callback")
        return cbs[0].get("parameters", {}) or {}

    async def _fetch_event_log(self) -> str:
        """The event log is downloaded from a URL returned by an RPC. The download
        needs HTTP Basic auth with the modem credentials (the session cookie is not
        accepted)."""
        uri = (await self._rpc(LOG_XPATH, "getVendorLogDownloadURI", {"FileName": "logFile"})).get("uri")
        if not uri:
            raise SagemcomError("empty log URI")
        url = uri if uri.startswith("http") else f"http://{self._host}/{uri.lstrip('/')}"
        try:
            async with self._session.get(
                url,
                auth=aiohttp.BasicAuth(self._username, self._password),
                timeout=self._timeout,
            ) as resp:
                resp.raise_for_status()
                return await resp.text(errors="replace")
        except (aiohttp.ClientError, asyncio.TimeoutError) as err:
            raise SagemcomConnectionError(f"log download: {err}") from err

    # ------------------------------------------------------------------ public API
    async def async_get_device_info(self) -> dict[str, Any]:
        """Login, read static device information, logout. Used by the config flow."""
        async with self._lock:
            await self._login()
            try:
                info = await self._get_values(["Device/DeviceInfo/ModelName"])
                for xpath in (
                    "Device/DeviceInfo/Manufacturer",
                    "Device/DeviceInfo/ModelNumber",
                    "Device/DeviceInfo/SerialNumber",
                    "Device/DeviceInfo/HardwareVersion",
                    "Device/DeviceInfo/SoftwareVersion",
                    "Device/DeviceInfo/MACAddress",
                ):
                    value = await self._get_optional(xpath)
                    if value is not None:
                        info[xpath] = value
                return {k.rsplit("/", 1)[-1]: v for k, v in info.items()}
            finally:
                await self._logout()

    async def async_poll(self, read_event_log: bool = True) -> dict[str, Any]:
        """Login, read status, signal, counters and (optionally) the event log, logout.

        Returns a dict with the raw values keyed by xpath plus ``ethernet`` and
        ``event_log`` (text or None)."""
        async with self._lock:
            await self._login()
            try:
                raw = await self._get_values(
                    [
                        "Device/Docsis/CableModem/Status",
                        "Device/Docsis/CableModem/ServerBootState",
                        "Device/Docsis/CableModem/Downstreams",
                        "Device/Docsis/CableModem/Upstreams",
                        "Device/DeviceInfo/UpTime",
                        "Device/DeviceInfo/RebootCount",
                        "Device/DeviceInfo/SoftwareVersion",
                        "Device/WatchDog/LastRebootCause",
                        "Device/WatchDog/LastRebootSource",
                    ]
                )
                raw["Device/DeviceInfo/MemoryStatus"] = await self._get_optional(
                    "Device/DeviceInfo/MemoryStatus"
                )
                raw["ethernet"] = await self._get_optional("Device/Ethernet/Interfaces")
                raw["event_log"] = None
                raw["event_log_error"] = None
                if read_event_log:
                    try:
                        raw["event_log"] = await self._fetch_event_log()
                    except SagemcomAuthError:
                        raise
                    except SagemcomError as err:
                        raw["event_log_error"] = str(err)
                return raw
            finally:
                await self._logout()

    async def async_reboot(self) -> None:
        """Software reboot, the same as the Restart button of the web UI."""
        async with self._lock:
            await self._login()
            try:
                await self._post(
                    [{"id": 0, "method": "reboot", "xpath": "Device", "parameters": {"source": "GUI"}}]
                )
            except SagemcomConnectionError:
                # The modem may drop the connection before answering: it is rebooting.
                self._session_id = 0
                self._nonce = ""
                return
            except SagemcomError:
                await self._logout()
                raise
            # Accepted: the modem is going down, there is no point in logging out.
            self._session_id = 0
            self._nonce = ""
