from opentelemetry import metrics, trace
from opentelemetry.sdk.metrics import MeterProvider
from opentelemetry.exporter.prometheus import PrometheusMetricReader
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor, ConsoleSpanExporter
from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor

meter = None
inference_counter = None
inference_duration_histogram = None
active_models_gauge = None
model_switch_counter = None
degradation_counter = None
tracer = None

def init_observability(app, service_name="omniyolo"):
    global meter, inference_counter, inference_duration_histogram, active_models_gauge, model_switch_counter, degradation_counter, tracer

    reader = PrometheusMetricReader()
    meter_provider = MeterProvider(metric_readers=[reader])
    metrics.set_meter_provider(meter_provider)
    meter = metrics.get_meter(__name__)

    inference_counter = meter.create_counter(
        name="inference.total",
        description="Total inference requests",
        unit="1"
    )
    inference_duration_histogram = meter.create_histogram(
        name="inference.duration",
        description="Inference duration in milliseconds",
        unit="ms"
    )
    active_models_gauge = meter.create_up_down_counter(
        name="inference.active_models",
        description="Number of models currently loaded",
        unit="1"
    )
    model_switch_counter = meter.create_counter(
        name="inference.model_switch",
        description="Model switch events",
        unit="1"
    )
    degradation_counter = meter.create_counter(
        name="inference.degradation",
        description="Number of backend degradation events",
        unit="1"
    )

    tracer_provider = TracerProvider()
    console_processor = BatchSpanProcessor(ConsoleSpanExporter())
    tracer_provider.add_span_processor(console_processor)
    trace.set_tracer_provider(tracer_provider)
    tracer = trace.get_tracer(__name__)

    FastAPIInstrumentor.instrument_app(
        app,
        tracer_provider=tracer_provider,
        meter_provider=meter_provider
    )

    print("[Observability] 初始化完成 (Metrics + Tracing + Degradation)")