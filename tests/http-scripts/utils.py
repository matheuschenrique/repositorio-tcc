import threading
import subprocess
from statistics import mean, median, stdev
from scapy.all import rdpcap
import os

def begin_tcpdump(name, host):
    print(f"Capturando tráfego TCP para {name}.pcap...")
    return subprocess.Popen(
        ["tcpdump", "-i", "any", "-w", f"{name}.pcap", "tcp and host " + host],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL
    )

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

            if ip_src == user and ip_dst == host and "POST /send" in tcp_payload:
                request_id = packet["TCP"].sport
                requests[request_id] = packet.time

            if ip_src == host and ip_dst == user and "HTTP/1.1 200 OK" in tcp_payload:
                response_id = packet["TCP"].dport
                if response_id in requests:
                    # latency = packet.time - requests[response_id]
                    # print(f"Latência[{response_id}]: {latency:.4f} segundos")
                    # latencies.append(latency)
                    del requests[response_id]
    if latencies:
        avg_latency = mean(latencies)
        med_latency = median(latencies)
        stddev_latency = stdev(latencies)
        num_packets = len(packets)
    
        print(f"\n📊 Análise de tráfego HTTP:")
        print(f"Mensagens capturadas: {num_packets}")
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
            "throughput": {
                "total_bytes": total_bytes,
                "duration": duration,
                "throughput": bandwidth,
                "num_packets": num_packets
            }
        }

        export_results(name, data)

def export_results(name, data):
    import csv

    os.makedirs("results", exist_ok=True)
    with open(f"results/http_{name}.csv", "w", newline="") as csvfile:
        writer = csv.writer(csvfile)
        writer.writerow(["metric", "value"])
        for key, value in data.items():
            if isinstance(value, dict):
                for subkey, subvalue in value.items():
                    writer.writerow([f"{key}_{subkey}", subvalue])
            else:
                writer.writerow([key, value])
        print(f"Resultados exportados para results/http_{name}.csv")