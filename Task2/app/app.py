# Task2/app/app.py
from flask import Flask, Response
import os
import prometheus_client

app = Flask(__name__)

# Метрика для подсчёта запросов
request_counter = prometheus_client.Counter(
    'http_requests_total',
    'Total number of HTTP requests',
    ['method', 'endpoint']
)

@app.route('/')
def index():
    # Инкрементируем метрику
    request_counter.labels(method='GET', endpoint='/').inc()
    # Возвращаем имя пода (хоста)
    pod_name = os.getenv('HOSTNAME', 'unknown')
    return f'pod: {pod_name}\n'

@app.route('/metrics')
def metrics():
    # Возвращаем метрики в формате Prometheus
    return Response(
        prometheus_client.generate_latest(),
        mimetype='text/plain; version=0.0.4; charset=utf-8'
    )

if __name__ == '__main__':
    # Запускаем на порту 8080
    app.run(host='0.0.0.0', port=8080)