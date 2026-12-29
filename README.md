# Pipeline DevOps & Observabilidad — `api-clima` (CoderHouse)

Proyecto final de DevOps, seguridad y automatización que integra CI/CD mediante GitHub Actions, pruebas unitarias y SAST (Bandit), construcción y escaneo de imágenes Docker (`mauri103/api-clima` con Trivy), validación de infraestructura con Terraform, despliegue en Kubernetes (`k3s` en el host `rapinfo` mediante runner `self-hosted`), análisis DAST (OWASP ZAP Baseline) y monitoreo con Prometheus y Grafana.

## Arquitectura y componentes

- **Aplicación (`app/`):** API `api-clima` desplegada en el namespace `api-clima` con 2 réplicas iniciales, `Service` (`ClusterIP` en `80/TCP`), `Ingress` (`nginx`, host `api-clima.local`) y `HPA` (entre 2 y 5 réplicas, objetivo de CPU del 70%).
- **CI/CD (`.github/workflows/ci.yml`):** pipeline de 5 etapas en `Mauri103/pipelineCoderHouse`:
  1. **Build, Test & SAST (Bandit):** ejecuta `pytest` y `Bandit`, y sube el artefacto.
  2. **Docker Build, Scan & Push:** construye la imagen, realiza el escaneo con Trivy en formato JSON y publica en Docker Hub.
  3. **Terraform fmt, validate & plan:** ejecuta `fmt`, `init -backend=false` y `validate`.
  4. **Deploy to Kubernetes:** utiliza un runner `self-hosted` con etiquetas `[self-hosted, k3s]`, valida los manifiestos con `kubeconform`, aplica primero `namespace.yaml` y luego los manifiestos de `k8s/` y `k8s/monitoring/`.
  5. **DAST (OWASP ZAP Baseline):** análisis dinámico de seguridad de la aplicación.
- **Observabilidad (`k8s/monitoring/`):** Prometheus (`9090/TCP`) y Grafana (`3000/TCP`) desplegados en el namespace `monitoring`, con datasource de Prometheus aprovisionado (`http://prometheus.monitoring.svc.cluster.local:9090`).

## Ejecución local

### 1. Prerrequisitos

- Python 3.12+ (o el entorno configurado en el proyecto).
- `pip`.
- `pytest`.
- `bandit`.
- Docker (opcional, para probar la construcción local de la imagen).

### 2. Tests y SAST en local

```bash
cd app

python -m pip install --upgrade pip
pip install -r requirements.txt pytest bandit

python -m pytest -v

bandit -r . -ll -x "./.venv,./venv,./tests" -f txt -o bandit-report.txt || true
```

### 3. Levantar la API en local

```bash
python -m uvicorn main:app --reload --host 127.0.0.1 --port 8000
```

**Verificación:** acceder a `http://127.0.0.1:8000` y comprobar que la API responde sin errores de arranque.

## Ejecución en entorno de pruebas (`k3s` + runner `self-hosted`)

1. **Host y kernel:** el clúster `k3s` corre en `rapinfo`, con jerarquía `cgroup2fs` activa y servicio `k3s` en estado `active`.
2. **Runner de GitHub Actions:** configurado con el usuario `ghrunner`, etiquetas `[self-hosted, k3s]` y variable `KUBECONFIG=/home/ghrunner/.kube/config`.
3. **Disparo del pipeline:** se ejecuta automáticamente mediante `push` a `main`, `pull_request` o manualmente mediante `workflow_dispatch` en `Mauri103/pipelineCoderHouse`.

## Validación de despliegues y monitoreo

### Estado de recursos en el clúster

```bash
sudo kubectl get pods -n api-clima

sudo kubectl get svc,ingress,hpa -n api-clima -o wide

sudo kubectl get pods,svc -n monitoring -o wide
```

### Consumo real y FinOps (`kubectl top`)

```bash
sudo kubectl top nodes

sudo kubectl top pods -n api-clima

sudo kubectl top pods -n monitoring
```

### Acceso a Grafana y Prometheus (sin exponer puertos externos)

1. En `rapinfo`, abrir un reenvío local hacia Grafana:

   ```bash
   sudo kubectl port-forward -n monitoring --address 127.0.0.1 svc/grafana 3000:3000
   ```

2. Si se accede desde otra PC mediante SSH, abrir un túnel local utilizando `-L 3000:127.0.0.1:3000` y entrar a `http://localhost:3000`.

3. En Grafana, acceder a **Connections → Data sources** y verificar que `Prometheus` esté configurado como datasource `default`.

4. En **Explore** o **Dashboards → Api Clima**, validar las siguientes métricas:

   - `up` (valor `1` para `prometheus` y `api-clima`).
   - `process_resident_memory_bytes`.
   - `prometheus_http_requests_total`.

## Evidencias

### Repositorio y pipeline

Repositorio: [https://github.com/Mauri103/pipelineCoderHouse](https://github.com/Mauri103/pipelineCoderHouse)

Última ejecución documentada: workflow **#13**, `"organizo orden de los manifest para aplicarlos"`, con los 5 jobs aprobados.

### Capturas incluidas en la entrega

| Archivo | Descripción |
|---|---|
| `imagen_3.png` | Último workflow de GitHub Actions con los 5 jobs aprobados. Incluye una anotación informativa sobre la deprecación de Node.js 20. |
| `k3sFunciona.png` | Pods de `api-clima` (`2/2` `Running`, `0` restarts), `Service`, `Ingress`, `HPA` (`cpu: 3%/70%`) y pods/servicios de `monitoring`. |
| `consumoReal.png` | Resultado de `kubectl top nodes` (`1107m` / `55%` CPU, `5166Mi` / `67%` RAM) y consumo de los pods (`api-clima`: ~3–4m / 35Mi; `grafana`: 15m / 246Mi; `prometheus`: 5m / 46Mi). |
| `grafanaConectadoaPrometheus.png` | Datasource `Prometheus` configurado como `default` en Grafana (`localhost:3000`). |
| `up.jpg` | Serie `up` en valor `1` para `prometheus` y `api-clima`. |
| `residentMemory.jpg` | Métrica `process_resident_memory_bytes` representada en gráfico y valores crudos. |
| `httpRequest.jpg` | Contadores acumulados `prometheus_http_requests_total` (`code="200"`). |
| `imagen.jpg` | Dashboard `Api Clima` guardado con paneles de *Disponibilidad*, *Memoria residente* (en bytes) y *Total HTTP Request internas acumuladas*. |

## Notas operativas

- La columna `ADDRESS` del `Ingress` aparece vacía porque el entorno local no tiene una IP externa asignada.
- Ante cortes intermitentes de `kubectl port-forward` hacia Grafana (`connection refused` / `lost connection to pod`), reintentar apuntando directamente al pod que se encuentre en estado `Ready` o reiniciar el `Deployment` en el namespace `monitoring`.

---

**Proyecto:** Pipeline DevOps & Observabilidad — API Clima  
**Repositorio:** [Mauri103/pipelineCoderHouse](https://github.com/Mauri103/pipelineCoderHouse)  
**Tecnologías:** GitHub Actions · Docker · Trivy · Terraform · Kubernetes · k3s · kubeconform · OWASP ZAP · Bandit · Pytest · Prometheus · Grafana