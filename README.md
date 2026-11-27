# AquaConnect

Sistema IoT de monitoramento e controle de nível de reservatório, desenvolvido como projeto acadêmico do curso de **Análise e Desenvolvimento de Sistemas (ADS) da UNIFOR**, na disciplina de **Fundamentos de Internet das Coisas**.

O projeto utiliza um ESP32 com MicroPython para coletar leituras do sensor de nível, publicar os dados por MQTT e receber comandos para o acionamento da bomba. O Node-RED processa as mensagens e disponibiliza a interface de acompanhamento e controle por meio do Dashboard 2.0.

## Objetivo

Demonstrar a integração entre dispositivos IoT, comunicação MQTT e uma plataforma de automação, permitindo acompanhar o nível do reservatório e controlar a bomba de forma remota.

## Tecnologias utilizadas

- **ESP32:** microcontrolador utilizado na simulação do dispositivo.
- **MicroPython:** implementação do firmware da aplicação.
- **Wokwi:** simulação do circuito e do ESP32.
- **MQTT:** protocolo de comunicação entre o dispositivo e o sistema.
- **HiveMQ Public Broker:** broker MQTT utilizado pelo projeto.
- **Node-RED:** processamento das mensagens e automação.
- **FlowFuse Dashboard 2.0:** interface visual do sistema.
- **Python / mpremote:** execução do código MicroPython por meio da conexão serial do simulador.

## Funcionamento geral

1. O potenciômetro representa o sensor de nível conectado ao ESP32.
2. O ESP32 realiza as leituras e aplica uma média móvel para suavizar os valores.
3. Os dados de nível, volume estimado e estado da bomba são publicados no tópico MQTT de telemetria.
4. O Node-RED recebe as mensagens e atualiza o Dashboard.
5. Os comandos de acionamento da bomba são enviados pelo Node-RED ao tópico MQTT de comando.
6. O ESP32 recebe o comando e atualiza as saídas correspondentes ao relé e ao LED de status.

## Estrutura do repositório

```text
AquaConnect/
├── README.md
├── INSTALACAO.md
├── requirements.txt
├── .gitignore
├── main.py
├── flows.json
└── esp32/
    ├── diagram.json
    ├── wokwi.toml
    └── ESP32_GENERIC-20260824-v1.29.0.bin
```

## Requisitos e execução

As instruções de instalação, configuração e execução estão documentadas em [`INSTALACAO.md`](INSTALACAO.md).

A dependência Python `mpremote` está registrada em `requirements.txt`. O Node-RED e o pacote `@flowfuse/node-red-dashboard` são instalados separadamente, conforme o guia.

## Comunicação MQTT

O projeto utiliza o broker público `broker.hivemq.com`, na porta `1883`, com os seguintes tópicos:

| Finalidade | Tópico |
|---|---|
| Telemetria do reservatório | `aquaconnect/reservatorio/telemetria` |
| Comandos da bomba | `aquaconnect/reservatorio/bomba/comando` |

## Simulação

Os arquivos necessários à simulação estão em `esp32/`. O firmware MicroPython utilizado pelo projeto foi mantido no repositório para facilitar a reprodução do ambiente de simulação.

## Contexto acadêmico

Projeto desenvolvido para fins educacionais no curso de Análise e Desenvolvimento de Sistemas (ADS) da UNIFOR.
