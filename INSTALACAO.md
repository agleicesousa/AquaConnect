# Instalação e Dependências

Este documento apresenta os requisitos e procedimentos necessários para preparar o ambiente de execução do AquaConnect.

## 1. Pré-requisitos

Instale as seguintes ferramentas:

- **Python 3:** ambiente de execução e gerenciamento das ferramentas Python.
- **Visual Studio Code:** editor de código.
- **Wokwi for VS Code:** extensão para simulação do ESP32.
- **Node.js e npm:** necessários para executar e instalar o Node-RED.
- **Node-RED:** ambiente de processamento dos fluxos de automação.

Links oficiais:

| Ferramenta | Acesso |
|---|---|
| Python 3 | https://www.python.org/downloads/ |
| Visual Studio Code | https://code.visualstudio.com/ |
| Wokwi for VS Code | https://marketplace.visualstudio.com/items?itemName=wokwi.wokwi-vscode |
| Node.js e npm | https://nodejs.org/ |
| Node-RED | https://nodered.org/docs/getting-started/local |

Também é possível baixar o projeto diretamente pelo botão **Code → Download ZIP** na página do GitHub e extrair os arquivos.

## 2. Configuração do Python

Na raiz do projeto, crie um ambiente virtual:

```bash
python3 -m venv .venv
```

Ative o ambiente virtual:

**Linux:**

```bash
source .venv/bin/activate
```

**Windows:**

```powershell
.venv\Scripts\activate
```

Com o ambiente virtual ativado, instale a dependência registrada pelo projeto:

```bash
python -m pip install -r requirements.txt
```

Documentação: https://docs.micropython.org/en/latest/reference/mpremote.html

## 3. Instalação do Node-RED

Com o Node.js e o npm instalados, instale o Node-RED globalmente:

```bash
npm install -g node-red
```

Para instalar o Dashboard 2.0, prepare o diretório de usuário do Node-RED:

```bash
mkdir -p ~/.node-red
cd ~/.node-red
```

Instale o pacote:

```bash
npm install @flowfuse/node-red-dashboard
```

Links oficiais:

- Node-RED: https://nodered.org/
- Dashboard 2.0: https://dashboard.flowfuse.com/

Após a instalação, retorne à pasta raiz do AquaConnect antes de iniciar o servidor.

## 4. Configuração do Visual Studio Code

### 4.1. Instalação da extensão Wokwi

1. Abra o Visual Studio Code.
2. Acesse a aba **Extensões**, utilizando o atalho `Ctrl + Shift + X`.
3. Pesquise por **Wokwi Simulator**.
4. Selecione a extensão oficial da Wokwi.
5. Clique em **Install** e aguarde a conclusão da instalação.

Extensão: https://marketplace.visualstudio.com/items?itemName=wokwi.wokwi-vscode

### 4.2. Ativação da licença

Na primeira utilização, a extensão poderá solicitar a ativação de uma licença.

1. Abra a paleta de comandos com `Ctrl + Shift + P`.
2. Pesquise por `Wokwi: Request a new License`.
3. Execute o comando.
4. Autorize a abertura do site da Wokwi no navegador.
5. Faça login em sua conta Wokwi ou crie uma, caso ainda não possua.
6. Solicite a licença e autorize o retorno das informações ao Visual Studio Code.
7. Confirme a ativação quando solicitado pelo editor.

Após a ativação, a extensão estará pronta para iniciar as simulações.

Documentação: https://docs.wokwi.com/vscode/getting-started

## 5. Firmware do ESP32 e configuração do Wokwi

O projeto utiliza MicroPython no ESP32.

O firmware correspondente deve estar disponível no diretório `esp32`, conforme indicado na configuração `wokwi.toml`.

O arquivo de configuração `esp32/wokwi.toml` e o firmware fornecido pelo projeto devem permanecer juntos no diretório `esp32/`, nos caminhos esperados pelo simulador. Não altere os caminhos já definidos no arquivo `wokwi.toml`.

Não é necessário instalar o MicroPython separadamente no computador para executar a simulação com o firmware fornecido.

**Configuração da comunicação serial:**

Para permitir que o `mpremote` se comunique com o ESP32 simulado, o arquivo `esp32/wokwi.toml` já contém a seguinte propriedade dentro da seção `[wokwi]`:

```toml
rfc2217ServerPort = 4000
```

A porta RFC2217 `4000` já está configurada no arquivo fornecido. Caso precise recriar essa configuração, adicione a propriedade à seção `[wokwi]` existente, sem criar uma segunda seção com o mesmo nome.

Essa configuração disponibiliza a comunicação serial por meio da porta RFC2217 `4000`, utilizada posteriormente pelo comando de execução do MicroPython.

Documentação:

- Firmware ESP32: https://micropython.org/download/ESP32_GENERIC/
- Configuração do Wokwi: https://docs.wokwi.com/vscode/project-config

## 6. Broker MQTT

O AquaConnect utiliza o broker público HiveMQ:

- **Endereço:** `broker.hivemq.com`
- **Porta:** `1883`

Não é necessária a instalação de um broker MQTT local para a configuração atual.

A comunicação utiliza os seguintes tópicos:

- **Telemetria:** `aquaconnect/reservatorio/telemetria`
- **Comando da bomba:** `aquaconnect/reservatorio/bomba/comando`

A conexão depende de acesso à internet.

## 7. Inicialização do AquaConnect

Após concluir as instalações e configurações, siga a sequência abaixo.

### 7.1. Iniciar o simulador ESP32

1. Abra a pasta raiz do AquaConnect no Visual Studio Code.
2. Abra o arquivo `esp32/diagram.json`.
3. Abra a paleta de comandos com `Ctrl + Shift + P`.
4. Pesquise por `Wokwi: Start Simulator` e execute o comando.
5. Caso solicitado, selecione o diretório `esp32` para iniciar a simulação.
6. Aguarde a inicialização do ESP32 virtual e do MicroPython.

Mantenha a aba do simulador visível no Visual Studio Code durante a execução. Quando ela fica oculta, a simulação pode ser pausada, interrompendo a comunicação serial.

### 7.2. Executar o código MicroPython

Com o ambiente virtual ativado e o simulador ESP32 em execução, abra outro terminal na raiz do projeto.

Aguarde a inicialização completa do ESP32 e do MicroPython. Após a inicialização, execute:

```bash
python -m mpremote connect port:rfc2217://localhost:4000 run main.py
```

O comando utiliza a conexão RFC2217 disponibilizada pelo Wokwi para estabelecer a comunicação com o ESP32 simulado e executar o arquivo `main.py`.

O `mpremote` realiza automaticamente a entrada no modo Raw REPL, não sendo necessário acessar ou manipular manualmente o terminal serial do Wokwi.

**Observações:**

- Mantenha o simulador em execução e sua aba visível no Visual Studio Code.
- A porta RFC2217 `4000` precisa estar disponível.
- Evite abrir outra conexão com o terminal serial enquanto o `mpremote` estiver utilizando a porta.
- Caso ocorra o erro `could not enter raw repl`, reinicie a simulação, aguarde a inicialização do MicroPython e execute novamente o comando.

### 7.3. Iniciar o Node-RED

Com o ESP32 simulado em execução e o código MicroPython iniciado, abra outro terminal na raiz do projeto.

Execute:

```bash
node-red flows.json
```

O comando inicia o servidor Node-RED utilizando o arquivo `flows.json` disponibilizado na raiz do AquaConnect.

Aguarde a inicialização do servidor e o carregamento dos fluxos.

O terminal deverá indicar o endereço local do Node-RED:

```text
http://127.0.0.1:1880/
```

Mantenha o terminal em execução durante a utilização do sistema.

## 8. Acesso ao AquaConnect

Após iniciar os componentes e carregar os fluxos, as interfaces estarão disponíveis localmente:

| Interface | Endereço |
|---|---|
| Editor Node-RED | http://127.0.0.1:1880 |
| Dashboard AquaConnect | http://127.0.0.1:1880/dashboard |

**Simulador ESP32 (Wokwi):**

O simulador é acessado diretamente pelo Visual Studio Code, utilizando a extensão Wokwi for VS Code e o arquivo `esp32/diagram.json`.

---

**Observação:** O funcionamento integral do AquaConnect depende da execução simultânea do simulador ESP32, do código MicroPython e do servidor Node-RED, além da disponibilidade da conexão com o broker MQTT.