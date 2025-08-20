import time
import threading
import json
import paho.mqtt.client as mqtt

global_id = 1
id_lock = threading.Lock()

publish_topic = "tcc/data"

def get_next_id():
    global global_id
    with id_lock:
        current_id = global_id
        global_id += 1
    return current_id

def test_latency_worker(client, interval, duration):
    send_times = {}
    print(f"Testando latência com intervalo de {interval} segundos por {duration} segundos...")
    end_time = time.time() + duration
    while time.time() < end_time:
        payload = {
            "sender": "test_latency",
            "id": get_next_id(),
            "value": 255
        }
        send_time = time.time()
        client.publish(publish_topic, json.dumps(payload))
        send_times[payload["id"]] = send_time
        time.sleep(interval)
    return send_times

def test_larger_payload_worker(client, interval, duration, payload_size):
    send_times = {}
    print(f"Testando payload maior de {payload_size} bytes com intervalo de {interval} segundos por {duration} segundos...")
    end_time = time.time() + duration
    while time.time() < end_time:
        payload = {
            "sender": "test_larger_payload",
            "id": get_next_id(),
            "value": "X" * payload_size
        }
        send_time = time.time()
        client.publish(publish_topic, json.dumps(payload))
        send_times[payload["id"]] = send_time
        time.sleep(interval)
    return send_times

def latency_worker_wraper(client, interval, duration, results, thread_id, lock):
    send_times = test_latency_worker(client, interval, duration)
    with lock:
        results[thread_id] = send_times
    return send_times

def test_scalability_worker(client, initial_rps, final_rps, step, duration):
    num_threads = 5
    combined_send_times = {}
    print(f"Testando escalabilidade de {initial_rps} a {final_rps} RPS com passo de {step} por {duration} segundos...")
    for rpm in range(initial_rps, final_rps + 1, step):
        print(f"Testando {rpm} RPS...")
        threads = []
        results = {}
        lock = threading.Lock()

        per_thread_rps = rpm // num_threads
        per_thread_interval = 1 / per_thread_rps if per_thread_rps > 0 else 0

        for i in range(num_threads):
            thread = threading.Thread(
                target=latency_worker_wraper,
                args=(client, per_thread_interval, duration, results, i, lock)
            )
            threads.append(thread)
            thread.start()

        for thread in threads:
            thread.join()
        
        for result in results.values():
            combined_send_times.update(result)
    return combined_send_times
        
