import network  # type: ignore[reportMissingImports]  # Disponível no firmware MicroPython do ESP32.
import time
import json
from machine import Pin, ADC  # type: ignore[reportMissingImports]  # Disponível no firmware MicroPython do ESP32.
from umqtt.simple import MQTTClient  # type: ignore[reportMissingImports]  # Disponível no firmware MicroPython do ESP32.

# --- Constantes de Tempo e Compensação do Epoch ---
UNIX_EPOCH_OFFSET = 946684800

# --- Configurações de Rede e Broker MQTT ---
WIFI_SSID = "Wokwi-GUEST"
WIFI_PASSWORD = ""
MQTT_BROKER = "broker.hivemq.com"
MQTT_PORT = 1883
MQTT_CLIENT_ID = "ESP32_AquaConnect_Device_01"
TOPIC_TELEMETRIA = b"aquaconnect/reservatorio/telemetria"
TOPIC_COMANDO = b"aquaconnect/reservatorio/bomba/comando"

# --- Mapeamento dos Pinos GPIO ---
sensor_nivel = ADC(Pin(34))
sensor_nivel.atten(ADC.ATTN_11DB)  # Tensão de leitura completa: 0.0V a 3.3V
rele_bomba = Pin(2, Pin.OUT)
led_status = Pin(4, Pin.OUT)

bomba_ligada = False
    
# --- Algoritmo de Média Móvel ---
TAMANHO_JANELA = 5
buffer_leituras = [0] * TAMANHO_JANELA
index_buffer = 0

def aplicar_media_movel(nova_leitura):
    global index_buffer
    buffer_leituras[index_buffer] = nova_leitura
    index_buffer = (index_buffer + 1) % TAMANHO_JANELA
    return sum(buffer_leituras) / TAMANHO_JANELA

# --- Função Callback MQTT ---
def mqtt_callback(topic, msg):
    global bomba_ligada
    try:
        topico_str = topic.decode('utf-8')
        payload_str = msg.decode('utf-8').strip()
        print("[MQTT IN] Mensagem recebida no tópico [{:s}]: {:s}".format(topico_str, payload_str))
        
        if payload_str == "ON":
            bomba_ligada = True
            rele_bomba.value(1)
            led_status.value(1)
            print("[SISTEMA/NUVEM] Bomba LIGADA por comando de automação.")
        elif payload_str == "OFF":
            bomba_ligada = False
            rele_bomba.value(0)
            led_status.value(0)
            print("[SISTEMA/NUVEM] Bomba DESLIGADA por comando de automação.")
    except Exception as err:
        print("[ERRO CALLBACK] Falha no processamento do comando:", err)

# --- Conexão Wi-Fi ---
def conectar_wifi():
    wlan = network.WLAN(network.STA_IF)
    wlan.active(True)
    if not wlan.isconnected():
        print("[Wi-Fi] Estabelecendo conexão com a rede {:s}...".format(WIFI_SSID))
        wlan.connect(WIFI_SSID, WIFI_PASSWORD)
        tentativas = 0
        while not wlan.isconnected() and tentativas < 20:
            time.sleep(0.5)
            print(".", end="")
            tentativas += 1
    if wlan.isconnected():
        print("\n[Wi-Fi] Conectado! Endereço IP atribuído:", wlan.ifconfig()[0])

# --- Inicialização do Cliente MQTT ---
def inicializar_cliente_mqtt():
    cliente = MQTTClient(MQTT_CLIENT_ID, MQTT_BROKER, port=MQTT_PORT, keepalive=60)
    cliente.set_callback(mqtt_callback)
    try:
        cliente.connect()
        print("[MQTT] Conectado com sucesso ao Broker:", MQTT_BROKER)
        cliente.subscribe(TOPIC_COMANDO)
        print("[MQTT] Inscrito no tópico de comando:", TOPIC_COMANDO.decode('utf-8'))
        return cliente
    except Exception as e:
        print("[MQTT ERRO] Falha ao conectar ao Broker:", e)
        return None

# Inicialização física dos pinos
rele_bomba.value(0)
led_status.value(0)

conectar_wifi()

for _ in range(TAMANHO_JANELA):
    aplicar_media_movel(sensor_nivel.read())

client = inicializar_cliente_mqtt()
INTERVALO_ENVIO_SEGUNDOS = 3
ultimo_envio = time.time()
CAPACIDADE_MAXIMA_RESERVATORIO_LITROS = 10000

# --- Loop Principal ---
while True:
    try:
        if client is None:
            print("[MQTT RECOVERY] Tentando reestabelecer conexão com o Broker...")
            client = inicializar_cliente_mqtt()
            time.sleep(2)
            continue
            
        client.check_msg()
        
        if (time.time() - ultimo_envio) >= INTERVALO_ENVIO_SEGUNDOS:
            leitura_bruta = sensor_nivel.read()
            leitura_suavizada = aplicar_media_movel(leitura_bruta)
            nivel_percentual = round((leitura_suavizada / 4095.0) * 100, 1)
            
            # Salvaguarda de Borda (Edge Fallback)
            if nivel_percentual >= 98.0 and bomba_ligada:
                print("[EDGE SAFEGUARD] Nível crítico (>=98%)! Desligamento forçado local da bomba.")
                bomba_ligada = False
                rele_bomba.value(0)
                led_status.value(0)
                
            volume_litros = int((nivel_percentual / 100.0) * CAPACIDADE_MAXIMA_RESERVATORIO_LITROS)
            status_str = "ON" if bomba_ligada else "OFF"
            timestamp_unix = int(time.time() + UNIX_EPOCH_OFFSET)
            
            telemetria_data = {
                "id_dispositivo": "ESP32_AQUACONNECT_01",
                "nivel_percentual": nivel_percentual,
                "volume_litros": volume_litros,
                "status_bomba": status_str,
                "timestamp": timestamp_unix
            }
            
            payload_json = json.dumps(telemetria_data)
            client.publish(TOPIC_TELEMETRIA, payload_json)
            print("[MQTT OUT] Telemetria publicada:", payload_json)
            ultimo_envio = time.time()
            
    except OSError as err_rede:
        print("[ERRO DE REDE/SOCKET] Conexão interrompida:", err_rede)
        client = None
        time.sleep(2)
    except Exception as err_geral:
        print("[ERRO INESPERADO NO LOOP]:", err_geral)
        time.sleep(2)
    time.sleep(0.1)
