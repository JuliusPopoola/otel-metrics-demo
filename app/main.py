import os
import random
import time
from typing import Iterable

from opentelemetry.sdk.resources import Resource
from opentelemetry.metrics import set_meter_provider, get_meter
from opentelemetry.sdk.metrics import MeterProvider
from opentelemetry.sdk.metrics.export import PeriodicExportingMetricReader
from opentelemetry.exporter.otlp.proto.grpc.metric_exporter import OTLPMetricExporter

SERVICE_NAME = os.getenv("SERVICE_NAME", "py-metrics-demo")
OTLP_ENDPOINT = os.getenv("OTEL_EXPORTER_OTLP_ENDPOINT", "http://otel-collector:4317")
OTLP_INSECURE = os.getenv("OTEL_EXPORTER_OTLP_INSECURE", "true").lower() == "true"

def build_provider() -> MeterProvider:
    # Minimal, version-safe resource (avoids semconv import churn)
    resource = Resource.create({
        "service.name": SERVICE_NAME,
        "service.instance.id": os.getenv("HOSTNAME", "local"),
        "service.version": "0.1.0",
        "deployment.environment": "dev"
    })

    exporter = OTLPMetricExporter(
        endpoint=OTLP_ENDPOINT,
        insecure=OTLP_INSECURE,
        # headers=...  # add if you need auth in other scenarios
    )

    reader = PeriodicExportingMetricReader(
        exporter=exporter,
        export_interval_millis=5000
    )

    return MeterProvider(resource=resource, metric_readers=[reader])

def main():
    provider = build_provider()
    set_meter_provider(provider)
    meter = get_meter(SERVICE_NAME)

    # Instruments
    requests_counter = meter.create_counter(
        name="app_requests_total",
        unit="1",
        description="Total number of processed requests"
    )

    latency_hist = meter.create_histogram(
        name="request_latency_ms",
        unit="ms",
        description="Simulated request latency"
    )

    # Observable gauge for queue depth
    queue_depth = 0
    def observe_queue_depth(options) -> Iterable:
        # It will be called by the SDK on collection; return a sequence of measurements
        from opentelemetry.metrics import Observation
        return [Observation(queue_depth, attributes={"queue": "default"})]

    meter.create_observable_gauge(
        name="queue_depth",
        callbacks=[observe_queue_depth],
        unit="items",
        description="Items waiting to be processed"
    )

    routes = ["/", "/health", "/orders", "/search"]
    statuses = [200, 200, 200, 500, 404]

    print(f"Sending OTLP metrics to {OTLP_ENDPOINT} (insecure={OTLP_INSECURE}) as {SERVICE_NAME}")

    # Generate traffic forever
    while True:
        route = random.choice(routes)
        status = random.choice(statuses)
        # increment counter
        requests_counter.add(1, attributes={"route": route, "http.status_code": status})

        # record histogram (simulate 10–500 ms latencies)
        latency_ms = random.randint(10, 500)
        latency_hist.record(latency_ms, attributes={"route": route, "http.status_code": status})

        # nudge queue depth randomly
        # (this affects the observable gauge the next time the reader collects)
        nonlocal_queue_depth = locals().get("queue_depth", 0)
        nonlocal_queue_depth = max(0, nonlocal_queue_depth + random.randint(-2, 3))
        locals()["queue_depth"] = nonlocal_queue_depth  # keep it simple in a single file

        time.sleep(0.5)

if __name__ == "__main__":
    main()
