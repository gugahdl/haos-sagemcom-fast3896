# Sagemcom F@st 3896 para Home Assistant

[![hacs_badge](https://img.shields.io/badge/HACS-Custom-41BDF5.svg)](https://hacs.xyz/)

[Read in English](README.md)

Integração custom que lê o modem a cabo **Sagemcom F@st 3896** (DOCSIS 3.1) pela API
local da página dele: estado do link do cabo, níveis de sinal, contadores de erro,
tráfego de internet, reinícios e as falhas do cabo registradas no log de eventos do
modem. Também reinicia o modem.

Tudo roda na rede local. Sem nuvem e sem pacotes Python extras.

> Projeto não oficial, sem ligação com a Sagemcom ou com qualquer operadora.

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

### HACS

1. No HACS, abra o menu ⋮ → **Repositórios personalizados**.
2. Adicione `https://github.com/gugahdl/ha-sagemcom-fast3896` com o tipo **Integração**.
3. Instale **Sagemcom F@st 3896** e reinicie o Home Assistant.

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

* F@st 3896 com firmware de operadora `sw18.83.x` (Brasil), em modo bridge.

Outras versões de firmware do mesmo modem devem funcionar. Se a sua não funcionar,
abra uma issue com o arquivo de **diagnóstico** (Configurações → Dispositivos e
serviços → a integração → ⋮ → Baixar diagnóstico). Ele não leva o endereço, o
usuário, a senha nem o log de eventos.

## Licença

MIT
