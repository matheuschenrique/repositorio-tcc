# MQTT como protocolo mais eficiente que HTTP em aplicações de Internet das Coisas

Este repositório contém o código-fonte desenvolvido para o Trabalho de Conclusão de Curso do MBA em Engenharia de Software da USP/Esalq, que investiga a eficiência do protocolo MQTT comparado ao HTTP em aplicações de Internet das Coisas.

Autor: Matheus Campos Henrique

## Objetivo

Comparar experimentalmente o desempenho dos protocolos MQTT e HTTP em dispositivos ESP32, avaliando métricas como latência, largura de banda e eficiência energética em cenários típicos de IoT.

## Estrutura do repositório

```
esp32/                  # Implementações para o ESP32 utilizando PlatformIO e o framework Arduino
    ├── http/           # Implementações do protocolo HTTP
    └── mqtt/           # Implementações do protocolo MQTT
tests/                  # Scripts de teste para ambos os protocolos
    ├── http-scripts/   # Scripts de teste para o protocolo HTTP
    └── mqtt-scripts/   # Scripts de teste para o protocolo MQTT
```

## Requisitos

- ESP32 com suporte a Wi-Fi
- [PlatformIO](https://platformio.org/) para desenvolvimento com ESP32
- [Python 3.x](https://www.python.org/downloads/) para executar os scripts

### Dependências Python
```bash
pip install requests paho-mqtt
```

## Instruções para execução

1. **Configuração do ESP32**:
   - Acesse a pasta `esp32/http` ou `esp32/mqtt` dependendo do protocolo que deseja testar.
    - Abra o projeto no PlatformIO.
    - Configure as credenciais de rede Wi-Fi no arquivo `src/main.cpp`.
    - Compile e faça o upload do código para o ESP32 utilizando a extensão PlatformIO no VSCode.

2. **Execução dos scripts de teste**:
   - Navegue até a pasta correspondente ao protocolo desejado:
     ```bash
     cd tests/http-scripts  # Para testes HTTP
     # ou
     cd tests/mqtt-scripts  # Para testes MQTT
     ```
   - Execute o script principal:
     ```bash
     python main.py
     ```
   - **Nota**: Os cenários podem ser configurados editando o arquivo `main.py`.

## Resultados

Os testes geram arquivos de resultado que podem ser encontrados em:
- `tests/http-scripts/results_http.txt` - Métricas detalhadas do protocolo HTTP
- `tests/mqtt-scripts/results_mqtt.txt` - Métricas detalhadas do protocolo MQTT

## Licença

Este projeto está licenciado sob GPL v3. Consulte o arquivo `LICENSE` para detalhes.

## Considerações

Este trabalho foi desenvolvido exclusivamente para fins acadêmicos. Os resultados obtidos são específicos para o ambiente de teste utilizado e podem variar em diferentes configurações.