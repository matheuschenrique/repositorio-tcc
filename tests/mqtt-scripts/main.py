from utils import (begin_tcpdump, analyze_traffic)
from tests import (test_latency_worker, test_larger_payload_worker, test_scalability_worker)
import time
import os
import paho.mqtt.client as mqtt
import json

broker = "192.168.1.10"
user = "192.168.1.13"
ack_topic = "tcc/ack"

latencies = []
send_times = {}
receive_times = {}

def on_message(client, userdata, message):
    global receive_times
    receive_time = time.time()
    payload = json.loads(message.payload.decode())

    if "id" in payload:
        message_id = payload["id"]
        receive_times[message_id] = receive_time

def calculate_latency(send_times, receive_times):
    if not send_times: return []
    latencies = []
    for message_id, send_time in send_times.items():
        if message_id in receive_times:
            latency = receive_times[message_id] - send_time
            latencies.append(latency)
            print(f"Mensagem ID: {message_id}, Latência: {latency:.4f} segundos")
    print(f"❌ Mensagens com falha: {len(send_times) - len(receive_times)}")
    return latencies

def run_tests():
    global send_times, receive_times
    client = mqtt.Client()
    client.connect(broker, 1883, 60)
    client.subscribe(ack_topic)
    client.on_message = on_message
    client.loop_start()

    print("🧹 Limpando arquivos .pcap do diretório...")
    for file in os.listdir("."):
        if file.endswith(".pcap"):
            os.remove(file)
            print(f"Arquivo removido: {file}")
    print("🧹 Limpando os arquivos da pasta results...")
    for file in os.listdir("results"):
        os.remove(os.path.join("results", file))
        print(f"Arquivo removido: {file}")
    scenarios = [
        # ("latency1s", lambda: test_latency_worker(client, 1, 10)),
        # ("latency200ms", lambda: test_latency_worker(client, 0.2, 10)),
        # ("latency100ms", lambda: test_latency_worker(client, 0.1, 10)),
        # ("latency50ms", lambda: test_latency_worker(client, 0.05, 10)),
        # ("larger_payload_1", lambda: test_larger_payload_worker(client, 1, 10, 128)),
        # ("larger_payload_2", lambda: test_larger_payload_worker(client, 1, 10, 256)),
        # ("larger_payload_3", lambda: test_larger_payload_worker(client, 1, 10, 512)),
        # ("larger_payload_4", lambda: test_larger_payload_worker(client, 1, 10, 1024)),
        # ("larger_payload_5", lambda: test_larger_payload_worker(client, 1, 10, 2048)), 
        # ("scalability", lambda: test_scalability_worker(client, 10, 70, 10, 10)),
        ("power_consumption", lambda: test_latency_worker(client, 1, 60))
    ]

    for name, foo in scenarios:
        print(f"\n🚀 Executando o cenário: {name}")
        receive_times = {}
        tcpdump_process = begin_tcpdump(name, broker)
        time.sleep(1)
        send_times = foo()
        tcpdump_process.terminate()
        time.sleep(1)
        latencies = calculate_latency(send_times, receive_times)
        if latencies and name != "scalability" or name != "power_consumption":
            analyze_traffic(name, user, broker, latencies)
        print(f"✅ Cenário {name} concluído.")
        print("=========================================")
        time.sleep(1)

        
if __name__ == "__main__":
    # check if has superuser privileges
    if os.geteuid() != 0:
        print("Por favor, execute este script com privilégios de superusuário.")
        exit(1)
    run_tests()