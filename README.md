# Sagemcom F@st 3896 for Home Assistant

[![hacs_badge](https://img.shields.io/badge/HACS-Custom-41BDF5.svg)](https://hacs.xyz/)
[![Validate](https://github.com/gugahdl/ha-sagemcom-fast3896/actions/workflows/validate.yml/badge.svg)](https://github.com/gugahdl/ha-sagemcom-fast3896/actions/workflows/validate.yml)

[Leia em português](README.pt-BR.md)

A custom integration that reads the **Sagemcom F@st 3896** DOCSIS 3.1 cable modem
over its local web API: cable link status, signal levels, error counters, Internet
traffic, reboots and the cable failures recorded in the modem's event log. It can
also restart the modem.

Everything runs locally. No cloud and no extra Python packages.

> Unofficial project. Not affiliated with or endorsed by Sagemcom or any operator.

## What you get

| Entity | Description |
| --- | --- |
| **Cable link** (binary sensor) | On while the DOCSIS link is `OPERATIONAL`. |
| **DOCSIS status** | Raw status reported by the modem, plus the boot state. |
| **Lowest downstream SNR** | Lowest SNR across downstream channels (dB). The per-channel table is in the attributes. |
| **Downstream power** (lowest / highest) | dBmV, SC-QAM channels only. |
| **Upstream power** (lowest / highest) | dBmV, ATDMA channels only. |
| **Channels locked** (down / up) | Locked channels, with the total in the attributes. |
| **Uncorrectable codewords** | Grows forever: the integration keeps counting across modem reboots. |
| **Download total / Upload total** | Bytes through the modem's Ethernet ports, also kept across reboots. Use them in the Energy-style statistics cards or a `utility_meter` for daily and monthly usage. |
| **Online since** | When the modem last started. |
| **Cable failures (24 h)** / **Last cable failure** | T3/T4 timeouts, loss of sync, ranging failures, DHCP failures, MDD timeouts and CM-STATUS failure events found in the event log. |
| **Restart** (button) | Software restart, the same as the Restart button on the modem's page. |
| Diagnostics | Firmware, reboot count, last reboot cause, memory used, corrected codewords (some disabled by default). |

### Notes on the numbers

* **DOCSIS 3.1 channels.** The OFDM downstream corrects billions of codewords with
  LDPC, which is normal, and the OFDMA upstream reports a placeholder power of 110
  when it has no value. Both are left out of the power and corrected-codeword
  figures (they still appear in the channel table).
* **Traffic.** The modem counts bytes per Ethernet port. In **bridge mode** every byte
  of the Internet connection crosses those ports, so the totals match your Internet
  usage. In router mode, Wi-Fi traffic of the modem itself is not included.
* **Event log.** The modem keeps its log in RAM only, so it is erased on every power
  cut. The integration remembers the failures it has already seen for 48 hours.
  Thousands of `login`/`logout` lines are filtered out.

## Installation

### HACS

1. In HACS, open the menu ⋮ → **Custom repositories**.
2. Add `https://github.com/gugahdl/ha-sagemcom-fast3896` with the type **Integration**.
3. Install **Sagemcom F@st 3896** and restart Home Assistant.

### Manual

Copy `custom_components/sagemcom_fast3896` into the `custom_components` folder of your
Home Assistant configuration and restart.

## Setup

**Settings → Devices & services → Add integration → Sagemcom F@st 3896**

* **Host**: the modem address. In bridge mode it is usually `192.168.100.1`.
* **User name** and **Password**: the ones of the modem's web page, usually printed
  on the label.

Several wrong passwords in a row can lock the modem login for a while. If the modem
starts rejecting the saved password, polling stops and Home Assistant asks you to
enter it again (no retries in a loop).

### Options

* **Polling interval** (default 300 s, 60 to 3600). Each read logs in, reads and logs
  out, the same way the web page does.
* **Read the event log** (default on). Turn it off to skip the log download.

## Tested with

* F@st 3896 with operator firmware `sw18.83.x` (Brazil), in bridge mode.

Other firmware versions of the same modem probably work. If yours does not, open an
issue with the **diagnostics** file (Settings → Devices & services → the integration →
⋮ → Download diagnostics). It leaves out the address, user name, password and the
event log.

## How it works

The modem's web page talks to a JSON API at `/cgi/json-req` (Sagemcom "XMO"). Each
request is signed with SHA-512 hashes of the password and a nonce from the login.
The integration reads these paths:

* `Device/Docsis/CableModem/{Status,ServerBootState,Downstreams,Upstreams}`
* `Device/DeviceInfo/{UpTime,RebootCount,SoftwareVersion,MemoryStatus}`
* `Device/WatchDog/{LastRebootCause,LastRebootSource}`
* `Device/Ethernet/Interfaces` (byte counters)
* the event log, through the `getVendorLogDownloadURI` RPC

and calls the `reboot` RPC on `Device` for the restart button.

## Development

```bash
pip install -r requirements_test.txt
pytest
```

`scripts/live_probe.py` reads a real modem once with the integration's client,
taking the credentials from a secrets file, and prints a summary without the serial
number or MAC address.

## License

MIT
