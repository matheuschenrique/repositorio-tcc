import requests
import threading
import subprocess
import time
import concurrent.futures
from collections import deque

global_id = 1
id_lock = threading.Lock()

failed_requests = 0

def test_latency_with_threads(url, headers, interval, duration, max_concurrent=50):
    """
    Implementação com threads para manter o intervalo desejado independente do tempo de resposta
    
    Args:
        url: URL de destino
        headers: Cabeçalhos HTTP
        interval: Intervalo entre requisições (segundos)
        duration: Duração total do teste (segundos)
        max_concurrent: Número máximo de threads concorrentes
    
    Returns:
        Lista de latências medidas
    """
    latencies = []
    latencies_lock = threading.Lock()
    send_count = 0
    expected_count = int(duration / interval)
    
    # Para rastrear o horário programado de cada requisição
    send_schedule = []
    
    print(f"Testando latência com intervalo de {interval}s por {duration}s (esperando ~{expected_count} mensagens)...")
    
    # Usar um executor de threads para gerenciar o pool
    with concurrent.futures.ThreadPoolExecutor(max_workers=max_concurrent) as executor:
        start_time = time.time()
        end_time = start_time + duration
        next_send_time = start_time
        
        futures = deque()  # Usar deque para rastrear futuros em andamento
        
        # Agendar as requisições em intervalos precisos
        while next_send_time < end_time:
            current_time = time.time()
            
            # Se chegou a hora de enviar a próxima requisição
            if current_time >= next_send_time:
                send_count += 1
                payload = {
                    "sender": "test_latency", 
                    "id": get_next_id(), 
                    "value": 255
                }
                
                # Programar o tempo exato desta mensagem
                scheduled_time = next_send_time
                send_schedule.append(scheduled_time)
                
                # Enviar em uma nova thread e registrar o tempo exato
                future = executor.submit(
                    send_with_timing, 
                    url, 
                    payload, 
                    headers, 
                    scheduled_time, 
                    latencies, 
                    latencies_lock
                )
                futures.append(future)
                
                # Calcular próximo momento de envio baseado no intervalo fixo
                next_send_time += interval
                
                # Limitar deque para não crescer infinitamente
                if len(futures) > max_concurrent:
                    done, not_done = concurrent.futures.wait(
                        list(futures),
                        timeout=0.1,
                        return_when=concurrent.futures.FIRST_COMPLETED
                    )
                    for completed in done:
                        if completed in futures:
                            futures.remove(completed)
                            try:
                                completed.result(timeout=0.1)
                            except Exception as e:
                                print(f"Erro ao processar requisição: {e}")
                    
                    if len(not_done) > max_concurrent:
                        time.sleep(0.1)  # Esperar um pouco antes de continuar
            else:
                # Dormir por um tempo pequeno para evitar uso excessivo de CPU
                time.sleep(min(0.001, next_send_time - current_time))
            
            # Limpar futures concluídos
            while futures and futures[0].done():
                futures.popleft().result()
        
        # Aguardar todas as requisições terminarem
        for future in list(futures):
            # future.result()
            try:
                future.result(timeout=5)
            except concurrent.futures.TimeoutError:
                print("Timeout ao esperar pela requisição.")
            except Exception as e:
                print(f"Erro ao processar requisição: {e}")
            
    actual_duration = time.time() - start_time
    actual_rate = send_count / actual_duration if actual_duration > 0 else 0
    
    print(f"\nResultados:")
    print(f"- Mensagens programadas: {expected_count}")
    print(f"- Mensagens enviadas: {send_count} ({send_count/expected_count*100:.1f}%)")
    print(f"- Taxa efetiva: {actual_rate:.2f} msg/s")
    
    return latencies

def send_with_timing(url, payload, headers, scheduled_time, latencies, latencies_lock):
    """Envia uma requisição e registra sua latência com base no tempo programado"""
    global failed_requests
    send_time = time.time()
    
    # Calcular primeiro o desvio do tempo programado
    schedule_deviation = send_time - scheduled_time
    
    try:
        # Adicionar timeout de 3 segundos para evitar bloqueio indefinido
        response = requests.post(url, json=payload, headers=headers, timeout=5.0)
        end_time = time.time()
        latency = end_time - send_time
        
        with latencies_lock:
            latencies.append(latency)
            
        print(f"ID: {payload['id']}, Latência: {latency:.4f}s, Desvio de agenda: {schedule_deviation:.4f}s")
        
        if response.status_code != 200:
            print(f"Erro: {response.status_code}")
            with id_lock:
                failed_requests += 1
                
    except requests.exceptions.RequestException as e:
        # print(f"Erro ao enviar requisição {payload['id']}: {e}")
        with id_lock:
            failed_requests += 1

def get_next_id():
    global global_id
    with id_lock:
        current_id = global_id
        global_id += 1
    return current_id

def send_request(url, payload, headers):
    try:
        response = requests.post(url, json=payload, headers=headers)
        if response.status_code == 200:
            return response.json()
        else:
            print(f"Erro: {response.status_code}")
            global failed_requests
            failed_requests += 1
    except requests.exceptions.RequestException as e:
        print(f"Erro ao enviar requisição: {e}")
    return None

def test_latency_worker(url, headers, interval, duration):
    latencies = []
    print(f"Testando latência com intervalo de {interval} segundos por {duration} segundos...")
    end_time = time.time() + duration
    while time.time() < end_time:
        payload = {
            "sender": "test_latency", 
            "id": get_next_id(), 
            "value": 255
        }
        send_time = time.time()
        send_request(url, payload, headers)
        elapsed = time.time() - send_time
        latencies.append(elapsed)
        print(f"Mensagem ID: {payload['id']}, Latência: {elapsed:.4f} segundos")
        time.sleep(max(0, interval - elapsed))
    return latencies

def test_larger_payload_worker(url, headers, interval, duration, payload_size):
    latencies = []
    print(f"Testando payload maior de {payload_size} bytes com intervalo de {interval} segundos por {duration} segundos...")
    end_time = time.time() + duration
    while time.time() < end_time:
        payload = {
            "sender": "test_larger_payload", 
            "id": get_next_id(), 
            "value": "X" * payload_size
        }
        send_time = time.time()
        send_request(url, payload, headers)
        elapsed = time.time() - send_time
        latencies.append(elapsed)
        time.sleep(max(0, interval - elapsed))
        print(f"Mensagem ID: {payload['id']}, Latência: {elapsed:.4f} segundos")
    return latencies

def test_scalability_worker(url, headers, initial_rps, final_rps, step, duration):
    num_threads = 5
    print(f"Testando escalabilidade de {initial_rps} a {final_rps} RPS com passo de {step} por {duration} segundos...")
    for rps in range(initial_rps, final_rps + 1, step):
        print(f"Testando com {rps} RPS...")
        threads = []
        per_thread_rps = rps // num_threads
        per_thread_interval = 1 / per_thread_rps if per_thread_rps > 0 else 0
        for _ in range(num_threads):
            thread = threading.Thread(target=test_latency_with_threads, args=(url, headers, per_thread_interval, duration))
            threads.append(thread)
            thread.start()
        for thread in threads:
            thread.join()

def get_failed_requests():
    return failed_requests