import threading
import subprocess
from statistics import mean, median, stdev
from scapy.all import rdpcap
import json
import os

def begin_tcpdump(name, host):
    print(f"Capturando tráfego TCP para {name}.pcap...")
    return subprocess.Popen(
        ["tcpdump", "-i", "any", "-w", f"{name}.pcap", f"tcp port 1883 and host {host}"],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL
    )

def look_for_json(tcp_payload):
    pos = 0
    while True:
        json_start = tcp_payload.find("{", pos)
        if json_start == -1:
            break
        json_end = tcp_payload.find("}", json_start)
        if json_end == -1:
            break

        json_str = tcp_payload[json_start:json_end + 1]
        pos = json_end + 1
        try:
            json_payload = json.loads(json_str)
            if isinstance(json_payload, dict):
                return json_payload
        except json.JSONDecodeError:
            print(f"Erro ao decodificar JSON: {json_str}")
            pos += 1

def analyze_traffic(name, user, host, latencies):
    packets = rdpcap(f"{name}.pcap")
    total_bytes = sum(len(pkt) for pkt in packets)
    duration = packets[-1].time - packets[0].time
    bandwidth = total_bytes / duration if duration > 0 else 0

    # latencies = []
    requests = {}

    for packet in packets:
        if "IP" in packet and "TCP" in packet:
            ip_src = packet["IP"].src
            ip_dst = packet["IP"].dst
            tcp_payload = bytes(packet["TCP"].payload).decode(errors='ignore')

            json_payload = look_for_json(tcp_payload)
            if json_payload:
                try:
                    message_id = json_payload.get("id")

                    if ip_src == user and ip_dst == host:
                        requests[message_id] = packet.time
                    
                    if ip_src == host and ip_dst == user:
                        if message_id in requests:
                            # latency = packet.time - requests[message_id]
                            # print(f"Latência[{message_id}]: {latency:.4f} segundos")
                            # latencies.append(latency)
                            del requests[message_id]
                except json.JSONDecodeError:
                    print(f"Erro ao decodificar JSON: {tcp_payload}")
    if latencies:
        avg_latency = mean(latencies)
        med_latency = median(latencies)
        stddev_latency = stdev(latencies)
        num_packets = len(packets)
    
        print(f"\n📊 Análise de tráfego MQTT:")
        print(f"Mensagens capturadas: {len(packets)}")
        print(f"Total de bytes: {total_bytes}")
        print(f"Duração: {duration:.2f} s")
        print(f"Throughput: {bandwidth:.2f} bytes/s")
        print(f"Latência média: {avg_latency:.4f} s")
        print(f"Latência mediana: {med_latency:.4f} s")
        print(f"Desvio padrão da latência: {stddev_latency:.4f} s")

        data = {
            "latency": {
                "average": avg_latency,
                "median": med_latency,
                "stddev": stddev_latency,
                "latencies": latencies
            },
            "bandwidth": {
                "total_bytes": total_bytes,
                "duration": duration,
                "throughput": bandwidth,
                "num_packets": num_packets,
            }
        }

        export_results(name, data)

def export_results(name, data):
    import csv

    os.makedirs("results", exist_ok=True)
    with open(f"results/mqtt_{name}.csv", "w", newline="") as csvfile:
        writer = csv.writer(csvfile)
        writer.writerow(["metric", "value"])
        for key, value in data.items():
            if isinstance(value, dict):
                for sub_key, sub_value in value.items():
                    writer.writerow([f"{key}_{sub_key}", sub_value])
            else:
                writer.writerow([key, value])
        print(f"Resultados exportados para results/mqtt_{name}.csv")