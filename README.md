# otel-metrics-demo

This project demonstrates how to collect, export, and visualize metrics from a Python application using OpenTelemetry, Prometheus, and Grafana.

## Architecture

The stack consists of:
- **Python App**: Generates synthetic metrics (request count, latency, queue depth) using OpenTelemetry SDK.
- **OpenTelemetry Collector**: Receives metrics from the app via OTLP, processes them, and exposes them in Prometheus format.
- **Prometheus**: Scrapes metrics from the Collector and stores them.
- **Grafana**: Visualizes metrics from Prometheus.

All components are orchestrated using Docker Compose.

## How It Works
1. The Python app (`app/main.py`) emits metrics using OpenTelemetry.
2. Metrics are sent to the OpenTelemetry Collector (`otel-collector.yaml`).
3. The Collector exports metrics in Prometheus format.
4. Prometheus scrapes the Collector's metrics endpoint.
5. Grafana is pre-configured to use Prometheus as a data source for visualization.

## Getting Started

1. **Clone the repository**
	```sh
	git clone https://github.com/JuliusPopoola/otel-metrics-demo.git
	cd otel-metrics-demo
	```

2. **Start the stack**
	```sh
	docker-compose up --build
	```

3. **Access Grafana**
	- Open [http://localhost:3000](http://localhost:3000) in your browser.
	- Login with username `admin` and password `admin`.
	- Add dashboards to visualize metrics from Prometheus.

## Files and Configuration
- `app/main.py`: Python app emitting metrics.
- `otel-collector.yaml`: OpenTelemetry Collector configuration.
- `prometheus/prometheus.yml`: Prometheus scrape configuration.
- `grafana/provisioning/datasources/datasource.yml`: Grafana data source config.
- `docker-compose.yml`: Orchestrates all services.

## Requirements
- Docker and Docker Compose installed.

## License
MIT
