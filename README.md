# Sagemcom F@st 3896 (Claro) para Home Assistant

[![hacs_badge](https://img.shields.io/badge/HACS-Default-41BDF5.svg)](https://hacs.xyz/)
[![Validate](https://github.com/gugahdl/haos-sagemcom-fast3896/actions/workflows/validate.yml/badge.svg)](https://github.com/gugahdl/haos-sagemcom-fast3896/actions/workflows/validate.yml)

**Português** · [English](#english)

Integração custom feita para o modem a cabo **Sagemcom F@st 3896** (DOCSIS 3.1) da
**Claro**, e que funciona também com o modem em **modo bridge** (o modo em que ele só
entrega a internet para o seu roteador). Ela lê a API local da página do modem: estado do link do cabo, níveis de sinal, contadores de erro,
tráfego de internet, reinícios e as falhas do cabo registradas no log de eventos do
modem. Também reinicia o modem.

Tudo roda na rede local. Sem nuvem e sem pacotes Python extras.

> Projeto não oficial, sem ligação com a Sagemcom nem com a Claro.

## O que aparece no Home Assistant

| Entidade | O que mostra |
| --- | --- |
| **Link do cabo** (binary sensor) | Ligado enquanto o DOCSIS estiver `OPERATIONAL`. |
| **Status DOCSIS** | Status bruto informado pelo modem, mais o estado de boot. |
| **SNR mínimo de descida** | Menor SNR entre os canais de descida (dB). A tabela por canal fica nos atributos. |
| **Potência de descida** (mínima / máxima) | dBmV, só canais SC-QAM. |
| **Potência de subida** (mínima / máxima) | dBmV, só canais ATDMA. |
| **Canais travados** (descida / subida) | Canais travados, com o total nos atributos. |
| **Erros sem correção** | Só cresce: a integração continua a contagem quando o modem reinicia. |
| **Download total / Upload total** | Bytes que passam pelas portas Ethernet do modem, também mantidos entre reinícios. Use em cards de estatística ou num `utility_meter` para consumo por dia e por mês. |
| **Ligado desde** | Quando o modem ligou pela última vez. |
| **Falhas do cabo (24 h)** / **Última falha do cabo** | T3/T4 timeout, perda de sincronia, falha de ranging, falha de DHCP, MDD timeout e CM-STATUS de falha achados no log de eventos. |
| **Reiniciar** (botão) | Reinício por software, o mesmo botão Reiniciar da página do modem. |
| Diagnóstico | Firmware, número de reinícios, causa do último reinício, memória usada, erros corrigidos (alguns desativados por padrão). |

### Sobre os números

* **Canais DOCSIS 3.1.** O canal OFDM de descida corrige bilhões de palavras por LDPC,
  o que é normal, e o OFDMA de subida informa potência 110 quando não tem valor. Os
  dois ficam fora das contas de potência e de erros corrigidos (mas aparecem na tabela
  de canais).
* **Tráfego.** O modem conta bytes por porta Ethernet. Em **modo bridge** todo o tráfego
  da internet passa por essas portas, então os totais batem com o consumo. Em modo
  roteador, o tráfego do Wi-Fi do próprio modem não entra.
* **Log de eventos.** O modem guarda o log só na memória RAM, então ele some a cada
  queda de energia. A integração lembra das falhas que já viu por 48 horas. As
  milhares de linhas de `login`/`logout` são ignoradas.

## Instalação

### Marketplace / HACS (recomendado)

A integração está no catálogo padrão do HACS, que a partir do Home Assistant 2026.11
vem embutido como **Marketplace**.

1. Abra **Configurações → Marketplace** (ou o **HACS**, em versões anteriores).
2. Procure por **Sagemcom F@st 3896** e instale.
3. Reinicie o Home Assistant.

<details>
<summary>Sem acesso ao catálogo? Adicione como repositório personalizado</summary>

1. No Marketplace/HACS, abra o menu ⋮ → **Repositórios personalizados**.
2. Adicione `https://github.com/gugahdl/haos-sagemcom-fast3896` com o tipo **Integração**.
3. Instale **Sagemcom F@st 3896** e reinicie o Home Assistant.

</details>

### Manual

Copie `custom_components/sagemcom_fast3896` para a pasta `custom_components` da
configuração do Home Assistant e reinicie.

## Configuração

**Configurações → Dispositivos e serviços → Adicionar integração → Sagemcom F@st 3896**

* **Endereço**: o IP do modem. Em modo bridge costuma ser `192.168.100.1`.
* **Usuário** e **Senha**: os da página do modem, normalmente impressos na etiqueta.

Várias senhas erradas seguidas podem bloquear o login do modem por um tempo. Se o
modem passar a recusar a senha salva, a leitura para e o Home Assistant pede a senha
de novo (sem ficar tentando em loop).

### Opções

* **Intervalo de leitura** (padrão 300 s, de 60 a 3600). Cada leitura entra, lê e sai
  do modem, igual à página web.
* **Ler o log de eventos** (padrão ligado). Desligue para não baixar o log.

## Testado com

* F@st 3896 da Claro, firmware `sw18.83.x`, em modo bridge.

Outras versões de firmware do mesmo modem devem funcionar. Se a sua não funcionar,
abra uma issue com o arquivo de **diagnóstico** (Configurações → Dispositivos e
serviços → a integração → ⋮ → Baixar diagnóstico). Ele não leva o endereço, o
usuário, a senha nem o log de eventos.

## Licença

MIT

---

<a id="english"></a>

# English

A custom integration built for **Claro**'s **Sagemcom F@st 3896** DOCSIS 3.1 cable
modem (Brazil), that also works with the modem in **bridge mode** (when it only hands
the Internet connection to your own router). It reads the modem's local web API: cable link status, signal levels, error counters, Internet
traffic, reboots and the cable failures recorded in the modem's event log. It can
also restart the modem.

Everything runs locally. No cloud and no extra Python packages.

> Unofficial project. Not affiliated with or endorsed by Sagemcom or Claro.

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

### Marketplace / HACS (recommended)

The integration is in the HACS default catalog, which ships built into Home Assistant
2026.11 and later as the **Marketplace**.

1. Open **Settings → Marketplace** (or **HACS** on older versions).
2. Search for **Sagemcom F@st 3896** and install it.
3. Restart Home Assistant.

<details>
<summary>No catalog access? Add it as a custom repository</summary>

1. In the Marketplace/HACS, open the menu ⋮ → **Custom repositories**.
2. Add `https://github.com/gugahdl/haos-sagemcom-fast3896` with the type **Integration**.
3. Install **Sagemcom F@st 3896** and restart Home Assistant.

</details>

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

* Claro F@st 3896, firmware `sw18.83.x`, in bridge mode.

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
