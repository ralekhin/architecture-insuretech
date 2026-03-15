## ВАЖНО:

Образ тестового приложения на arm не завелся, поэтому тестовое приложение в [app](app)

## Структура

* deployment.yaml - Тестовое приложение с лимитом памяти 30Mi
* service.yaml - ClusterIP Service для внутренней маршрутизации
* hpa-memory.yaml - HPA: target 80% memory utilization, max 10 реплик
* hpa-rps.yaml - HPA: target 10 RPS per pod (через custom metric)
* locustfile.py - Сценарий нагрузочного тестирования
* app/ - Исходный код тестового приложения
* prometheus/ - Конфигурация мониторинга

## Скриншоты - [screenshots](screenshots)

### 1. Скриншот HPA с увеличенным количеством реплик:

kubectl get hpa insuretech-test-app-memory-hpa -o yaml > Task2/screenshots/hpa-memory-status.yaml
[hpa-memory-status.yaml](screenshots/hpa-memory-status.yaml)

### 2. Список подов после масштабирования:

kubectl get pods -l app=insuretech-test-app -o wide > Task2/screenshots/pods-after-load.txt
[pods-after-load.txt](screenshots/pods-after-load.txt)

### 3. Скриншот терминала с kubectl top:

kubectl top pods -l app=insuretech-test-app > Task2/screenshots/memory-usage.txt
[memory-usage.txt](screenshots/memory-usage.txt)

### 4. Маштабирование HPA

kubectl describe hpa insuretech-test-app-memory-hpa > Task2/screenshots/insuretech-test-app-memory-hpa.txt
[insuretech-test-app-memory-hpa.txt](screenshots/insuretech-test-app-memory-hpa.txt)

### 5. locust

![locust.png](screenshots/locust.png)

### 6. Метрика http_requests_total в prometheus

![prometheus.png](screenshots/prometheus.png)

### 7. pods/http_requests_per_second

![http_requests_per_second.png](screenshots/http_requests_per_second.png)

### 8. Метрика rate http_requests_total в prometheus

![prometheus2.png](screenshots/prometheus2.png)

## Как воспроизвести

### 1. Подготовить кластер

```bash
minikube start --cpus=4 --memory=6g
minikube addons enable metrics-server
```

### 2. Собрать и задеплоить приложение

```bash
eval $(minikube docker-env)
docker build -t insuretech-test-app:local Task2/app/
eval $(minikube docker-env -u)

kubectl apply -f Task2/deployment.yaml
kubectl apply -f Task2/service.yaml
```

### 3. Настроить HPA по памяти

```bash
kubectl apply -f Task2/hpa-memory.yaml
```

### 4. Установить Prometheus и Adapter

```bash
kubectl create namespace monitoring
kubectl apply -f Task2/prometheus/

helm repo add prometheus-community https://prometheus-community.github.io/helm-charts
helm install prometheus-adapter prometheus-community/prometheus-adapter \
  --namespace monitoring -f Task2/prometheus/adapter-values.yaml
```

### 5. Настроить HPA по RPS

```bash
# Применить манифест HPA для масштабирования по RPS
kubectl apply -f Task2/hpa-rps.yaml

# Проверить статус (целевая метрика: http_requests_per_second)
kubectl get hpa insuretech-test-app-rps-hpa
```

### 6. Протестировать масштабирование

```bash
# Запустить нагрузку
locust --headless -u 50 -r 5 --run-time 3m --host http://localhost:8080

# Наблюдать за масштабированием
kubectl get hpa --watch
kubectl get pods -l app=insuretech-test-app --watch
```
