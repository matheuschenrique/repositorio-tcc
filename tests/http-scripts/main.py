from utils import (begin_tcpdump, analyze_traffic)
from tests import (test_latency_worker, test_larger_payload_worker, test_scalability_worker, get_failed_requests, test_latency_with_threads)
import time
import os

host = "192.168.1.10"
user = "192.168.1.13"
# url = "http://192.168.1.22/send"
url = f"http://{host}/send"
headers = {"Content-Type": "application/json"}

def run_tests():
    print("🧹 Limpando arquivos .pcap do diretório...")
    for file in os.listdir("."):
        if file.endswith(".pcap"):
            os.remove(file)
            print(f"Arquivo removido: {file}")
    scenarios = [
        # ("latency1s", lambda: test_latency_with_threads(url, headers, 1, 10)),
        # ("latency200ms", lambda: test_latency_with_threads(url, headers, 0.2, 10)),
        # ("latency100ms", lambda: test_latency_with_threads(url, headers, 0.1, 10)),
        # ("latency50ms", lambda: test_latency_with_threads(url, headers, 0.05, 10)),
        # # ("latency10ms", lambda: test_latency_with_threads(url, headers, 0.01, 10)),
        # ("larger_payload_1", lambda: test_larger_payload_worker(url, headers, 1, 10, 128)),
        # ("larger_payload_2", lambda: test_larger_payload_worker(url, headers, 1, 10, 256)),
        # ("larger_payload_3", lambda: test_larger_payload_worker(url, headers, 1, 10, 512)),
        # ("larger_payload_4", lambda: test_larger_payload_worker(url, headers, 1, 10, 1024)),
        # ("larger_payload_5", lambda: test_larger_payload_worker(url, headers, 1, 10, 2048)), 
        # ("scalability", lambda: test_scalability_worker(url, headers, 10, 70, 10, 10)),
        ("power_consumption", lambda: test_latency_worker(url, headers, 1, 30)),
    ]

    for name, foo in scenarios:
        print(f"\n🚀 Executando o cenário: {name}")
        tcpdump_process = begin_tcpdump(name, host)
        time.sleep(1)
        latencies = foo()
        tcpdump_process.terminate()
        time.sleep(1)
        print(f"❌ Mensagens com falha: {get_failed_requests()}")
        if latencies:
            analyze_traffic(name, user, host, latencies)
        print(f"✅ Cenário {name} concluído.")
        print("=========================================")
        time.sleep(1)

        
if __name__ == "__main__":
    # check if has superuser privileges
    if os.geteuid() != 0:
        print("Por favor, execute este script com privilégios de superusuário.")
        exit(1)
    run_tests()