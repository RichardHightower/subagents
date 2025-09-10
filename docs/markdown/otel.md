# OpenTelemetry Integration Analysis for Integration Workflow Engine

## Executive Summary

This document provides a comprehensive analysis of migrating Integration Workflow Engine (IWE) consumers from direct AWS TimeStream/CloudWatch writes to an OpenTelemetry (OTEL) based architecture. The analysis covers current state assessment,
proposed OTEL architecture, implementation strategy, and migration roadmap.

**Strategic Alignment**: This OpenTelemetry integration aligns with the overall monitoring strategy where:

- **Phase 1 (September-November 2025)**: Focus on Grafana dashboards with existing TimeStream data (no OTEL yet other than Spikes)
- **Phase 2 (November 2025-Dec 2026)**: Begin OTEL implementation starting with stats collector consumer
- **Phase 3 (June 2026 onwards)**: Complete migration to Splunk leveraging OTEL architecture

**Updated Strategy (August 2025)**: Based on team discussions, we will adopt a phased approach, starting with OTEL implementation in the Stats Collector consumers only. This provides a single point of change rather than modifying three separate clients in different languages, allowing us to learn OTEL in one place first while getting the biggest bang for our buck. Implementation will begin in Phase 2 (November 2025) after establishing Grafana dashboards in Phase 1.

**Important Note**: Alerting is outside the scope of the initial phases. The focus is on establishing telemetry collection and dashboards first.

## 1. Current Consumer Architecture Analysis

### 1.1 Existing Data Flow Architecture

The current IWE system operates three main consumer types that process Kafka events and write directly to AWS services:

### Job Consumer (`JobEventConsumer`)

- **Source**: `services/status/collector/src/main/kotlin/com/example/iwe/status/jobs/JobEventConsumer.kt`
- **Data Flow**: Kafka Topic → JobEventConsumer → JobStatusTimestreamEventWriter → AWS TimeStream
- **Data Type**: Job status events (STARTED, COMPLETED, FAILED, etc.)
- **Destination**: TimeStream table `job_status_events`
- **Batch Size**: Configurable (default: 100 records)
- **Processing**: Batch processing with individual fallback
- Note this is a conceptual class, the actual classes are more complex.

### Stat Consumer (`StatEventConsumer`)

- **Data Flow**: Kafka Topic → StatEventConsumer → StatEventTimestreamWriter → AWS TimeStream + CloudWatch
- **Data Type**: Application metrics and statistics (with Avro schema def)
- **Destinations**: TimeStream + CloudWatch Metrics
- **Batch Size**: Configurable (default: 100 records)
- **Processing**: Dual-write to both TimeStream and CloudWatch
- Note that this is a conceptual class; the actual classes are more complex.

### Log Consumer (`LogEventConsumer`)

- **Source**: `services/status/collector/src/main/kotlin/com/example/iwe/status/logs/LogEventConsumer.kt`
- **Data Flow**: Kafka Topic → LogEventConsumer → LogEventTimestreamWriter → TimeStream + CloudWatch Logs
- **Data Type**: Structured application logs
- **Destinations**: TimeStream + CloudWatch Logs
- **Batch Size**: Configurable (default: 100 records)
- **Processing**: Dual-write to both destinations
- Note that this is a conceptual class; the actual classes are more complex.

### 1.2 Current Direct Write Points in Code

1. **TimeStream Writes**: `JobStatusTimestreamEventWriter` - Direct AWS SDK calls
2. **CloudWatch Metrics**: `StatEventCloudWatchWriterConsumer` - Direct CloudWatch SDK
3. **CloudWatch Logs**: `LogEventCloudWatchWriterConsumer` - Direct CloudWatch Logs SDK

### 1.3 Current Dependencies (from `build.gradle.kts`)

```kotlin
// AWS SDK Dependencies
implementation("software.amazon.awssdk:timestreamwrite:2.28.12")
implementation("software.amazon.awssdk:cloudwatch:2.28.12")
implementation("software.amazon.awssdk:cloudwatchlogs:2.28.12")

// Kafka Dependencies
implementation("org.apache.kafka:kafka-clients:3.9.1")

```

## 2. OpenTelemetry Architecture Design

### 2.1 IWE Telemetry to OTEL Signal Mapping

| IWE Data Type | OTEL Signal | Mapping Strategy | Rationale |
| --- | --- | --- | --- |
| **Job Status Events** | **Traces + Metrics** | • Job lifecycle → Spans with status transitions<br/>• Job counts/durations → Metrics | Traces capture complete job execution flow; Metrics provide aggregatable data |
| **Statistics Events** | **Metrics** | • Direct mapping to OTEL Metrics<br/>• Preserve existing metric semantics | Natural fit for numeric data aggregation |
| **Log Events** | **Logs** | • Direct mapping to OTEL Logs<br/>• Maintain log levels and context | Structured logging with correlation |

### 2.2 Trace Context Propagation Strategy

```mermaid
sequenceDiagram
    participant Producer as Kafka Producer
    participant Kafka as Kafka Broker
    participant Consumer as OTEL Consumer
    participant Collector as OTEL Collector

    Producer->>Kafka: Message + Trace Context (Headers)
    Kafka->>Consumer: Message + Headers
    Consumer->>Consumer: Extract Trace Context
    Consumer->>Consumer: Create Child Span
    Consumer->>Collector: OTLP Export (Traces/Metrics/Logs)

```

**Implementation Details**:

- Inject trace context into Kafka message headers using W3C Trace Context format
- Extract trace context in consumers to maintain causality
- Create child spans for processing operations
- Correlate metrics and logs with active trace context

### 2.3 OTEL SDK Integration Points

### Job Consumer OTEL Integration

```kotlin
// Conceptual integration - spans for job lifecycle
tracer.spanBuilder("job.process")
    .setAttribute("job.id", jobStatus.metadata.jobId)
    .setAttribute("job.status", jobStatus.status.toString())
    .setAttribute("tenant.id", jobStatus.metadata.tenantId)
    .startSpan()

```

### Stat Consumer OTEL Integration

```kotlin
// Conceptual integration - metrics for statistics
val counter = meter.counterBuilder("iwe.stats.${statEvent.metricName}")
    .setDescription("IWE statistic: ${statEvent.metricName}")
    .build()
counter.add(statEvent.value,
    Attributes.of(
        AttributeKey.stringKey("tenant.id"), statEvent.metadata.tenantId,
        AttributeKey.stringKey("namespace"), statEvent.metadata.namespace
    ))

```

## 3. OTEL Collector Configuration Design

### 3.1 Collector Pipeline Architecture

```yaml
# otel-collector-config.yaml
receivers:
  otlp:
    protocols:
      grpc:
        endpoint: 0.0.0.0:4317
      http:
        endpoint: 0.0.0.0:4318

processors:
  batch:
    timeout: 1s
    send_batch_size: 1024
    send_batch_max_size: 2048

  memory_limiter:
    limit_mib: 512
    spike_limit_mib: 128

  attributes:
    actions:
      - key: service.name
        value: "iwe-consumer"
        action: upsert
      - key: service.version
        from_attribute: "app.version"
        action: insert

exporters:
  awscloudwatch:
    region: us-east-1
    namespace: "IWE/Metrics"

  awsxray:
    region: us-east-1

  awscloudwatchlogs:
    region: us-east-1
    log_group_name: "/iwe/otel-logs"

  # Custom TimeStream exporter or CloudWatch bridge
  prometheusremotewrite:
    endpoint: "<https://timestream-proxy.internal/write>"

service:
  pipelines:
    traces:
      receivers: [otlp]
      processors: [memory_limiter, batch, attributes]
      exporters: [awsxray]

    metrics:
      receivers: [otlp]
      processors: [memory_limiter, batch, attributes]
      exporters: [awscloudwatch, prometheusremotewrite]

    logs:
      receivers: [otlp]
      processors: [memory_limiter, batch, attributes]
      exporters: [awscloudwatchlogs]

```

There needs to be a consumer for log messages, stats messages and later trace messages. The above flow would be the same, but the consumption of the message type would vary. 

```mermaid
classDiagram
    class OtelBaseConsumer {
        +OpenTelemetry openTelemetry
        +Tracer tracer
        +Meter meter
        +processRecord(record)
        +createSpanFromRecord(record, operationName)
    }
    
    class OtelJobEventConsumer {
        +Counter jobProcessingCounter
        +Histogram jobDurationHistogram
        +processJobEvent(record)
    }
    
    class OtelStatEventConsumer {
        +Map<String, Counter> statMetrics
        +processStatEvent(record)
        +getOrCreateMetric(statName)
    }
    
    class OtelLogEventConsumer {
        +Counter logCounter
        +processLogEvent(record)
    }
    
    OtelBaseConsumer <|-- OtelJobEventConsumer
    OtelBaseConsumer <|-- OtelStatEventConsumer
    OtelBaseConsumer <|-- OtelLogEventConsumer
    
    note for OtelBaseConsumer "Abstract base class with common OTEL functionality"
    note for OtelJobEventConsumer "Processes job status events from Kafka"
    note for OtelStatEventConsumer "Processes statistics events from Kafka"
    note for OtelLogEventConsumer "Processes log events from Kafka"

```

The diagram above illustrates the conceptual class hierarchy for OpenTelemetry consumers. The `OtelBaseConsumer` serves as the abstract base class providing common OpenTelemetry functionality like trace context extraction and span creation (actual code may not have a base class this is just to understand the concepts). Three specialized implementations extend this base class to handle different message types:

1. `OtelJobEventConsumer`: Processes job status events and creates appropriate spans and metrics
2. `OtelStatEventConsumer`: Handles statistics events and maps them to OTEL metrics
3. `OtelLogEventConsumer`: Processes log events and exports them as OTEL logs

Each consumer implementation maintains its specific instrumentation while leveraging the common OTEL infrastructure provided by the base class. This approach ensures consistency in telemetry collection while accommodating the unique requirements of each message type.

### 3.2 Collector Deployment Architecture Options

### Option 1: Sidecar Deployment (Recommended for AWS Fargate)

- OTEL Collector deployed as sidecar container in Fargate task
- Low latency, isolated failures
- Resource sharing per service instance
- Currently we deploy to K8s/EKS but we do plan on doing a switchover, we may decided to deploy to Fargate (which is the future state for this type of work) or stick with EKS for consistency.

### Option 2: Gateway Deployment

- Centralized OTEL Collector service
- Reduced resource overhead
- Single point of configuration management

## 4. Consumer Migration Requirements Analysis

### 4.1 Required Dependencies for OTEL Integration

Add to `services/status/collector/build.gradle.kts`:

```kotlin
dependencies {
    // ===== OpenTelemetry Dependencies =====
    implementation("io.opentelemetry:opentelemetry-sdk:1.43.0")
    implementation("io.opentelemetry:opentelemetry-sdk-extension-autoconfigure:1.43.0")
    implementation("io.opentelemetry:opentelemetry-exporter-otlp:1.43.0")
    implementation("io.opentelemetry:opentelemetry-semconv:1.43.0-alpha")

    // OTEL Instrumentation
    implementation("io.opentelemetry.instrumentation:opentelemetry-kafka-clients-2.6:1.43.0-alpha")
    implementation("io.opentelemetry.instrumentation:opentelemetry-logback-appender-1.0:1.43.0-alpha")

    // Existing dependencies...
}

```

### 4.2 Code Changes Required

### New OTEL Consumer Base Class

```kotlin
abstract class OtelBaseConsumer<T>(
    private val kafkaConsumer: KafkaConsumer<String, T>,
    private val openTelemetry: OpenTelemetry,
    private val configUtil: ConfigUtil = ConfigUtil
) {
    protected val tracer = openTelemetry.getTracer("iwe-consumer")
    protected val meter = openTelemetry.getMeter("iwe-consumer")

    protected fun createSpanFromRecord(record: ConsumerRecord<String, T>, operationName: String): Span {
        // Extract trace context from Kafka headers
        val context = openTelemetry.propagators.textMapPropagator
            .extract(Context.current(), record.headers(), KafkaHeaderGetter)

        return tracer.spanBuilder(operationName)
            .setParent(context)
            .startSpan()
    }
}

```

### OTEL Job Consumer Implementation

```kotlin
class OtelJobEventConsumer(
    kafkaConsumer: KafkaConsumer<String, JobStatus>,
    openTelemetry: OpenTelemetry,
    private val enableOtelExport: Boolean = ConfigUtil.getConfigOrDefault("OTEL_EXPORT_ENABLED", "false").toBoolean()
) : OtelBaseConsumer<JobStatus>(kafkaConsumer, openTelemetry) {

    private val jobProcessingCounter = meter.counterBuilder("iwe.job.processed")
        .setDescription("Number of job events processed")
        .build()

    private val jobDurationHistogram = meter.histogramBuilder("iwe.job.duration")
        .setDescription("Job processing duration")
        .setUnit("ms")
        .build()

    fun processJobEvent(record: ConsumerRecord<String, JobStatus>) {
        val span = createSpanFromRecord(record, "job.process")
        span.use { currentSpan ->
            val jobStatus = record.value()

            // Add span attributes
            currentSpan.setAttributes(
                Attributes.of(
                    AttributeKey.stringKey("job.id"), jobStatus.metadata.jobId,
                    AttributeKey.stringKey("job.status"), jobStatus.status.toString(),
                    AttributeKey.stringKey("tenant.id"), jobStatus.metadata.tenantId
                )
            )

            // Record metrics
            jobProcessingCounter.add(1,
                Attributes.of(
                    AttributeKey.stringKey("job.status"), jobStatus.status.toString()
                ))

            // Dual write during migration
            if (enableOtelExport) {
                // Data is automatically sent via OTEL SDK to collector
                logger.info("Processed job via OTEL: ${jobStatus.metadata.jobId}")
            } else {
                // Fallback to original TimeStream writer
                originalJobStatusEventWriter.insertJobStatusEvent(jobStatus)
            }
        }
    }
}

```

## 5. POC Implementation Plan

### 5.0 Updated Implementation Priority (September 2025)

Based on team alignment, we are modifying the implementation approach:

### Stats Collector First Approach

1. **Start with Stats Collector Consumer**
    - Single codebase modification
    - Add OTEL as another destination alongside existing CloudWatch/TimeStream writes
    - Learn OTEL patterns in controlled environment
    - No client modifications required initially
2. **Implementation Steps**
    
    ```kotlin
    // Modified StatEventConsumer with OTEL integration
    class StatEventConsumer {
        // Existing: Write to CloudWatch Metrics
        // Existing: Write to TimeStream
        // NEW: Write to OTEL Collector
        private fun processWithOtel(statEvent: StatEvent) {
            // Dual-write mode: maintain existing writes
            writeToCloudWatch(statEvent)  // Keep for break-glass
            writeToTimeStream(statEvent)   // Keep for local debugging
    
            // Add OTEL export
            if (otelEnabled) {
                exportToOtel(statEvent)
            }
        }
    }
    
    ```
    
3. **Benefits of This Approach**
    - Single point of change vs. 3 clients in 3 languages
    - Faster learning curve for team
    - Maintains all existing monitoring during transition
    - Can validate OTEL before broader rollout

### 

### 5.1 Phase 1: Stats Consumer POC (November 2025 - Weeks 1-2)

### Implementation Steps:

1. **Create OtelJobEventConsumer**
    - Implement OTEL instrumentation
    - Add trace context extraction
    - Implement dual-write capability
2. **Configure OTEL SDK**
    
    ```kotlin
    val openTelemetry = AutoConfiguredOpenTelemetrySdk.initialize()
        .addTracerProviderCustomizer { builder, config ->
            builder.addSpanProcessor(
                BatchSpanProcessor.builder(
                    OtlpGrpcSpanExporter.builder()
                        .setEndpoint("<http://otel-collector:4317>")
                        .build()
                ).build()
            )
        }
        .getOpenTelemetrySdk()
    
    ```
    
3. **Testing and Validation**
    - Unit tests for OTEL instrumentation
    - Integration tests with collector
    - Performance impact assessment

### 5.3 Phase 2: Job Consumer POC (November 2025 - Week 2-3)

### Implementation Steps:

1. **Create OtelStatEventConsumer**
    - Map statistics to OTEL metrics
    - Implement custom metric types (counters, histograms)
    - Add metric attributes for filtering/aggregation
2. **Metric Configuration**
    
    ```kotlin
    private val statMetrics = mutableMapOf<String, LongCounter>()
    
    private fun getOrCreateMetric(statName: String): LongCounter {
        return statMetrics.computeIfAbsent(statName) {
            meter.counterBuilder("iwe.stat.$statName")
                .setDescription("PDR statistic: $statName")
                .build()
        }
    }
    
    ```
    

### 5.4 Phase 3: Integration and Performance Testing (Week 3 - 4)

### Validation Criteria:

- **Functional**: Data consistency between old and new pipelines
- **Performance**: <10% latency increase, <5% resource overhead
- **Reliability**: 99.9% successful export rate
- **Observability**: Full trace correlation, metric accuracy

## 6. Migration Strategy

### 6.1 Feature Flag Implementation

```kotlin
class MigrationFlags {
    companion object {
        private val config = ConfigUtil

        val OTEL_TRACES_ENABLED = config.getConfigOrDefault("OTEL_TRACES_ENABLED", "false").toBoolean()
        val OTEL_METRICS_ENABLED = config.getConfigOrDefault("OTEL_METRICS_ENABLED", "false").toBoolean()
        val OTEL_LOGS_ENABLED = config.getConfigOrDefault("OTEL_LOGS_ENABLED", "false").toBoolean()
        val DUAL_WRITE_ENABLED = config.getConfigOrDefault("DUAL_WRITE_ENABLED", "true").toBoolean()
    }
}

```

### 6.2 Rollout Strategy

### 

### Phase 1: Canary Deployment (December 2025 - Weeks 1 - 2)

- Enable OTEL for stats collector consumer first (single point of change)
- Dual-write mode: send to both old and new systems
- Monitor for data consistency and performance
- Decommission Consumers that write direct to Timestream/Cloudwatch

### Phase 3: Gradual Rollout (December 2025 - Weeks 3-4)

- Extend OTEL to job and log consumers
- Continue dual-write validation
- Monitor system health and rollback if needed

### Phase 4: Full Migration (Future 2026 after Splunk adoption)

- Update monitoring dashboards for full OTEL integration to Splunk

### 6.3 Rollback Procedures

1. **Immediate Rollback**: Set `OTEL_*_ENABLED=false` via environment variables
2. **Service Restart**: Restart consumers to revert to legacy writers
3. **Infrastructure Rollback**: Disable OTEL Collector if causing issues
4. **Data Recovery**: Use dual-write data to backfill if needed
5. Use existing consumers that write to timestream and cloudwatch.

## 7. Benefits and Trade-offs Analysis

### 7.1 Benefits

### Operational Benefits

- **Vendor Agnostic**: Easy to change backends without code changes
- **Unified Pipeline**: Single collector for all telemetry signals
- **Better Correlation**: Automatic trace/metric/log correlation
- **Standards Compliance**: Industry-standard instrumentation

### Technical Benefits

- **Reduced Code Complexity**: SDK handles batching, retry, circuit breakers
- **Better Performance**: Built-in batching and compression
- **Flexible Routing**: Route different signals to different backends
- **Enhanced Observability**: Rich context propagation and sampling

### Future-Proofing Benefits

- **Multi-Backend Support**: Send to Splunk, Datadog, etc. simultaneously
- **Cost Optimization**: Better sampling and filtering capabilities
- **Ecosystem Integration**: Compatible with OTEL-native tools

### 7.2 Trade-offs and Considerations

### Implementation Complexity

- **Learning Curve**: Team needs OTEL expertise
- **Migration Effort**: Significant refactoring required
- **Testing Overhead**: Dual-write validation complexity

### Operational Overhead

- **Additional Infrastructure**: OTEL Collector deployment and monitoring
- **Resource Usage**: SDK and collector resource consumption
- **Dependency Management**: Additional external dependencies

### Risk Factors

- **Data Loss Risk**: During migration if dual-write fails
- **Performance Impact**: Potential latency increase during transition
- **Troubleshooting Complexity**: Additional layer in data pipeline

## 8. Implementation Timeline and Milestones

### 8.1 Detailed Timeline

| Timeline | Phase | Deliverables | Success Criteria |
| --- | --- | --- | --- |
| Nov 2025 (Weeks 1-2) | Infrastructure Setup | • OTEL Collector deployed on Fargate<br/>• Dashboard configuration<br/>• Dependencies added | • Collector healthy<br/>• Test data flowing |
| Nov 2025 (Weeks 2-3) | Stats Consumer POC | • OtelStatEventConsumer implemented<br/>• Metric validation<br/>• Performance testing | • Metric accuracy 100%<br/>• <10% performance impact |
| Nov 2025 (Weeks 3-4) | Job Consumer POC | • OtelJobEventConsumer implemented<br/>• Unit tests<br/>• Integration tests | • Functional parity<br/>• End-to-end traces working |
| December 2026 (Weeks 1-2) | Integration Testing | • Full system testing<br/>• Load testing<br/>• Documentation | • Production readiness<br/>• Runbooks complete |
| January 2026 (Weeks 9-12) | Production Rollout | • Canary deployment<br/>• Gradual rollout<br/>• Legacy cleanup | • 100% OTEL adoption<br/>• Zero data loss |

### 8.2 Resource Requirements

### Development Team

- **Senior Backend Engineer**: 1 FTE for 12 weeks
- **DevOps Engineer**: 0.5 FTE for infrastructure
- **QA Engineer**: 0.5 FTE for testing and validation (same person may fill multiple roles)

### Infrastructure

- **OTEL Collector**: AWS Fargate service deployment
- **Monitoring**: CloudWatch dashboards for OTEL metrics
- **Storage**: No additional storage (same backends)

## 9. Risk Mitigation and Contingency Planning

### 9.1 Technical Risks

| Risk | Probability | Impact | Mitigation Strategy |
| --- | --- | --- | --- |
| Performance Degradation | Medium | High | • Performance testing in each phase<br/>• Resource monitoring<br/>• Rollback plan |
| Data Loss | Low | Critical | • Dual-write during migration<br/>• Data validation scripts<br/>• Backup procedures |
| Integration Issues | Medium | Medium | • Extensive testing<br/>• Staging environment validation<br/>• Phased rollout |
| OTEL Collector Failures | Low | High | • High availability deployment<br/>• Circuit breaker patterns<br/>• Fallback to direct writes |

### 9.2 Operational Risks

| Risk | Probability | Impact | Mitigation Strategy |
| --- | --- | --- | --- |
| Team Knowledge Gap | High | Medium | • Training sessions<br/>• Documentation<br/>• External consultation |
| Timeline Delays | Medium | Medium | • Buffer time built in<br/>• Parallel workstreams<br/>• MVP approach |
| Resource Constraints | Medium | Medium | • Early resource allocation<br/>• Cross-training<br/>• Vendor support |

## 10. Success Metrics and KPIs

### 10.1 Technical Metrics

- **Data Consistency**: >99.9% between old and new pipelines
- **Performance Impact**: <10% increase in processing latency
- **Export Success Rate**: >99.9% successful OTEL exports
- **Resource Overhead**: <15% increase in CPU/memory usage
- **Trace Completeness**: >95% of traces have all expected spans

### 10.2 Operational Metrics

- **Migration Progress**: % of consumers migrated per week
- **Incident Count**: Zero critical incidents during migration
- **Rollback Events**: <2 rollbacks during entire migration
- **Documentation Coverage**: 100% of new components documented
- **Team Proficiency**: All team members trained on OTEL basics

### 10.3 Business Metrics

- **Zero Data Loss**: No business impact from telemetry migration
- **Improved Observability**: Better debugging capabilities
- **Future Flexibility**: Ability to onboard new backends easily
- **Cost Efficiency**: Potential cost savings from optimized exports

## 11. Platform Capabilities Analysis

### 11.1 Log Aggregation and Search

### Current State

- **CloudWatch Logs**: Direct writes from LogEventConsumer to CloudWatch Logs
- **TimeStream**: Structured log data stored in time-series format
- **Search**: Basic CloudWatch Logs Insights queries
- **Retention**: Configurable per log group (7-365 days)

### OTEL Enhanced Capabilities

```yaml
# Enhanced log aggregation with OTEL
processors:
  attributes:
    actions:
      - key: log.source
        value: "iwe-consumer"
        action: upsert
      - key: trace.id
        from_context: true
        action: insert

  transform:
    log_statements:
      - context: log
        statements:
          - set(severity_text, "ERROR") where severity_number >= 17
          - set(body, Concat([body, " [", attributes["tenant.id"], "]"]))

exporters:
  awscloudwatchlogs:
    log_group_name: "/iwe/otel-logs"
    log_stream_name: "{service.name}-{service.version}"

  # Optional: Send to multiple backends
  splunk_hec:
    endpoint: "<https://splunk.internal.com:8088/services/collector>"
    token: "${SPLUNK_HEC_TOKEN}"

```

**Enhanced Search Capabilities**:

- **Trace Correlation**: Automatic linking of logs to distributed traces
- **Structured Attributes**: Rich metadata for filtering (tenant_id, service, version)
- **Multi-Backend Support**: Send to CloudWatch + Splunk/ELK simultaneously
- **Context Enrichment**: Automatic trace context injection

### Log Search Examples

```sql
-- CloudWatch Logs Insights with trace correlation
fields @timestamp, @message, trace_id, span_id, tenant_id
| filter @message like /ERROR/
| filter tenant_id = "customer-123"
| sort @timestamp desc
| limit 100

-- Correlated traces and logs
fields @timestamp, @message, trace_id
| filter trace_id = "4bf92f3577b34da6a3ce929d0e0e4736"
| sort @timestamp asc

```

### 11.2 Metrics Visualization

### Current State

- **CloudWatch Metrics**: Direct metric publishing from StatEventConsumer
- **Dashboards**: Manual CloudWatch dashboard creation
- **Custom Metrics**: Limited namespace organization
- **Aggregation**: Basic CloudWatch math functions

### OTEL Enhanced Capabilities

```kotlin
// Enhanced metrics with OTEL semantic conventions
private val jobDurationHistogram = meter.histogramBuilder("iwe.job.duration")
    .setDescription("Job processing duration in milliseconds")
    .setUnit("ms")
    .build()

private val consumerLagGauge = meter.gaugeBuilder("pdr.consumer.lag")
    .setDescription("Kafka consumer lag")
    .setUnit("messages")
    .build()

// Rich attribute dimensions
jobDurationHistogram.record(
    duration,
    Attributes.of(
        SEMCONV.SERVICE_NAME, "iwe-consumer",
        SEMCONV.SERVICE_VERSION, "2.1.0",
        AttributeKey.stringKey("job.type"), jobType,
        AttributeKey.stringKey("tenant.id"), tenantId,
        AttributeKey.stringKey("environment"), environment
    )
)

```

### Enhanced Visualization Options

**CloudWatch Dashboards**:

```json
{
  "widgets": [
    {
      "type": "metric",
      "properties": {
        "metrics": [
          ["PDR/OTEL", "iwe.job.duration", "service.name", "iwe-consumer"],
          [".", "pdr.consumer.lag", ".", "."],
          [".", "iwe.job.processed", ".", ".", {"stat": "Sum"}]
        ],
        "period": 300,
        "stat": "Average",
        "region": "us-east-1",
        "title": "PDR Consumer Metrics",
        "annotations": {
          "horizontal": [
            {"label": "SLA Threshold", "value": 5000}
          ]
        }
      }
    }
  ]
}

```

**Grafana Integration** (Future):

```yaml
# OTEL Collector Prometheus exporter
exporters:
  prometheus:
    endpoint: "0.0.0.0:8889"
    namespace: "pdr"

  prometheusremotewrite:
    endpoint: "<https://grafana-cloud.com/api/prom/push>"
    headers:
      Authorization: "Bearer ${GRAFANA_TOKEN}"

```

**Key Visualization Enhancements**:

- **Semantic Conventions**: Standardized metric names and attributes
- **Multi-Dimensional Analysis**: Rich filtering by service, version, tenant
- **Cross-Platform Support**: Same data in CloudWatch, Grafana, Datadog
- **SLI/SLO Dashboards**: Built-in service level indicator tracking

### 11.3 Distributed Tracing Support

### Current State

- **No Distributed Tracing**: Each consumer operates independently
- **Limited Context**: Job/trace correlation via metadata fields only
- **Debugging Challenges**: Difficult to trace requests across services

### OTEL Distributed Tracing Implementation

```kotlin
// Trace context propagation through Kafka
class OtelKafkaProducer<K, V>(
    private val producer: KafkaProducer<K, V>,
    private val tracer: Tracer
) {
    fun send(record: ProducerRecord<K, V>): Future<RecordMetadata> {
        val span = tracer.spanBuilder("kafka.send")
            .setSpanKind(SpanKind.PRODUCER)
            .setAttribute("messaging.system", "kafka")
            .setAttribute("messaging.destination", record.topic())
            .startSpan()

        // Inject trace context into headers
        GlobalOpenTelemetry.getPropagators().getTextMapPropagator()
            .inject(Context.current().with(span), record.headers(), KafkaHeaderSetter)

        return span.makeCurrent().use {
            producer.send(record)
        }
    }
}

// Consumer extracts and continues trace
class OtelJobEventConsumer {
    private fun processWithTracing(record: ConsumerRecord<String, JobStatus>) {
        // Extract parent context from Kafka headers
        val parentContext = GlobalOpenTelemetry.getPropagators()
            .getTextMapPropagator()
            .extract(Context.current(), record.headers(), KafkaHeaderGetter)

        val span = tracer.spanBuilder("job.process")
            .setParent(parentContext)
            .setSpanKind(SpanKind.CONSUMER)
            .setAttribute("job.id", record.value().metadata.jobId)
            .setAttribute("tenant.id", record.value().metadata.tenantId)
            .startSpan()

        span.makeCurrent().use {
            // Process job with full trace context
            processJobEvent(record.value())
        }
    }
}

```

### Trace Visualization Capabilities

**AWS X-Ray Integration**:

```yaml
# OTEL Collector X-Ray exporter
exporters:
  awsxray:
    region: us-east-1
    no_verify_ssl: false
    local_mode: false

service:
  pipelines:
    traces:
      receivers: [otlp]
      processors: [batch, attributes]
      exporters: [awsxray]

```

**Trace Analysis Examples**:

- **End-to-End Job Flow**: Producer → Kafka → Consumer → DB Write → Notification
- **Performance Bottlenecks**: Identify slow spans in job processing pipeline
- **Error Root Cause**: Trace error propagation across service boundaries
- **Dependency Mapping**: Visualize service interactions and dependencies

### 11.4 Alerting Capabilities

**Important Note:** Alerting is explicitly out of scope for the initial Phase 1 (September-November 2025). The primary focus is on establishing comprehensive dashboards and telemetry collection. Alert configuration will be addressed in subsequent phases once dashboard requirements are validated and understood.

### Current State

- **CloudWatch Alarms**: Manual threshold-based alerts
- **Limited Context**: Basic metric alerts without trace correlation
- **Static Thresholds**: No dynamic or ML-based alerting

### Future OTEL Enhanced Alerting (Phase 3+)

```yaml
# Enhanced alerting with OTEL metrics
CloudWatch_Alarms:
  JobProcessingFailures:
    MetricName: "iwe.job.processed"
    Namespace: "PDR/OTEL"
    Statistic: "Sum"
    Dimensions:
      - Name: "job.status"
        Value: "FAILED"
      - Name: "service.name"
        Value: "iwe-consumer"
    Threshold: 10
    ComparisonOperator: "GreaterThanThreshold"
    EvaluationPeriods: 2
    TreatMissingData: "notBreaching"

  ConsumerLagAlert:
    MetricName: "pdr.consumer.lag"
    Namespace: "PDR/OTEL"
    Threshold: 1000
    ComparisonOperator: "GreaterThanThreshold"
    AlarmActions:
      - "arn:aws:sns:us-east-1:123456789012:pdr-alerts"

```

### Smart Alerting Features

**Trace-Based Alerting**:

```kotlin
// Custom span attributes for alerting
span.setAttributes(
    Attributes.of(
        AttributeKey.stringKey("alert.severity"), "critical",
        AttributeKey.stringKey("alert.category"), "job_processing",
        AttributeKey.longKey("job.retry_count"), retryCount,
        AttributeKey.booleanKey("alert.suppress"), shouldSuppress
    )
)

// Conditional alerting based on business logic
if (jobStatus == JobStatus.FAILED && retryCount > 3) {
    span.setStatus(StatusCode.ERROR, "Job failed after max retries")
    span.setAttribute("alert.trigger", "max_retries_exceeded")
}

```

**Advanced Alerting Scenarios**:

- **SLO-Based Alerts**: Alert when error rate exceeds 1% over 5 minutes
- **Anomaly Detection**: ML-based alerting for unusual patterns
- **Trace-Correlated Alerts**: Include trace ID in alert notifications
- **Multi-Signal Correlation**: Alert when metrics, logs, and traces show issues

### 11.5 API and Automation Features

### Current State

- **Limited APIs**: Basic Kafka producer APIs for event submission
- **Manual Operations**: Consumer deployment and scaling
- **Static Configuration**: Environment variable-based configuration

### OTEL Enhanced API and Automation

### Telemetry API Integration

```kotlin
// Enhanced PDR Client with OTEL instrumentation
class PDRTelemetryClient(
    private val kafkaProducer: KafkaProducer<String, Any>,
    private val openTelemetry: OpenTelemetry
) {
    private val tracer = openTelemetry.getTracer("pdr-client")
    private val meter = openTelemetry.getMeter("pdr-client")

    private val eventsPublished = meter.counterBuilder("pdr.events.published")
        .setDescription("Number of events published to PDR")
        .build()

    fun publishJobEvent(jobEvent: JobStatus): Future<RecordMetadata> {
        val span = tracer.spanBuilder("pdr.publish.job")
            .setAttribute("job.id", jobEvent.metadata.jobId)
            .setAttribute("tenant.id", jobEvent.metadata.tenantId)
            .startSpan()

        return span.makeCurrent().use {
            eventsPublished.add(1,
                Attributes.of(AttributeKey.stringKey("event.type"), "job"))

            kafkaProducer.send(ProducerRecord("job-events", jobEvent))
                .also { span.setStatus(StatusCode.OK) }
        }
    }

    // Real-time telemetry query API
    fun getJobMetrics(jobId: String, timeRange: Duration): JobMetrics {
        return telemetryQuery.queryMetrics(
            "iwe.job.duration",
            mapOf("job.id" to jobId),
            timeRange
        )
    }
}

```

### Configuration Management API

```kotlin
// Dynamic OTEL configuration via API
@RestController
@RequestMapping("/api/v1/telemetry")
class TelemetryConfigurationController {

    @PostMapping("/sampling/update")
    fun updateSamplingRate(
        @RequestBody request: SamplingConfigRequest
    ): ResponseEntity<ConfigResponse> {
        val newConfig = SamplingConfig(
            tracesSampleRate = request.sampleRate,
            applicableServices = request.services
        )

        otelConfigManager.updateSampling(newConfig)

        return ResponseEntity.ok(ConfigResponse("Sampling updated successfully"))
    }

    @GetMapping("/metrics/export/{service}")
    fun getExportedMetrics(
        @PathVariable service: String,
        @RequestParam since: Instant
    ): List<MetricDataPoint> {
        return metricsExportService.getMetrics(service, since)
    }
}

```

### Infrastructure Automation

```json
// AWS Fargate Task Definition for OTEL Collector
{
  "family": "pdr-otel-collector",
  "taskRoleArn": "arn:aws:iam::123456789012:role/OtelCollectorTaskRole",
  "executionRoleArn": "arn:aws:iam::123456789012:role/OtelCollectorExecutionRole",
  "networkMode": "awsvpc",
  "requiresCompatibilities": ["FARGATE"],
  "cpu": "1024",
  "memory": "2048",
  "containerDefinitions": [
    {
      "name": "otel-collector",
      "image": "otel/opentelemetry-collector-contrib:latest",
      "essential": true,
      "portMappings": [
        {
          "containerPort": 4317,
          "protocol": "tcp"
        },
        {
          "containerPort": 4318,
          "protocol": "tcp"
        }
      ],
      "environment": [
        {
          "name": "AWS_REGION",
          "value": "us-east-1"
        },
        {
          "name": "OTEL_CONFIG",
          "value": "/etc/otel/config.yaml"
        }
      ],
      "logConfiguration": {
        "logDriver": "awslogs",
        "options": {
          "awslogs-group": "/fargate/otel-collector",
          "awslogs-region": "us-east-1",
          "awslogs-stream-prefix": "otel"
        }
      }
    }
  ]
}

```

### Automation Features

**1. Auto-Discovery and Configuration**

```kotlin
// Service mesh integration for auto-discovery
@Component
class ServiceDiscoveryIntegration {

    @EventListener
    fun onServiceRegistered(event: ServiceRegisteredEvent) {
        val otelConfig = generateOtelConfig(event.service)
        otelConfigurationService.updateConfig(event.service.name, otelConfig)

        // Auto-create dashboards and alerts
        dashboardService.createServiceDashboard(event.service)
        alertingService.createDefaultAlerts(event.service)
    }
}

```

**2. Automated Testing and Validation**

```kotlin
// Automated telemetry validation
@Test
class TelemetryValidationSuite {

    @Test
    fun validateTraceCompleteness() {
        val jobId = publishTestJob()

        eventually(Duration.ofMinutes(2)) {
            val traces = xrayClient.getTraces(jobId)
            assertThat(traces).hasSpanCount(expectedSpanCount)
            assertThat(traces.rootSpan).hasAttribute("job.id", jobId)
        }
    }

    @Test
    fun validateMetricAccuracy() {
        val beforeCount = getMetricValue("iwe.job.processed")
        publishTestJobs(10)

        eventually(Duration.ofMinutes(1)) {
            val afterCount = getMetricValue("iwe.job.processed")
            assertThat(afterCount - beforeCount).isEqualTo(10)
        }
    }
}

```

**3. Performance Optimization Automation**

```python
# Automated performance tuning
def optimize_collector_config():
    current_metrics = get_collector_metrics()

    if current_metrics.cpu_usage > 80:
        increase_batch_size()
        increase_replicas()

    if current_metrics.memory_usage > 85:
        enable_memory_limiter()
        adjust_batch_timeout()

    if current_metrics.export_errors > 1:
        enable_retry_on_failure()
        add_circuit_breaker()

```

### API Integration Examples

**GraphQL API for Telemetry Queries**:

```graphql
type Query {
  jobTrace(jobId: String!): Trace
  jobMetrics(jobId: String!, timeRange: TimeRange!): [MetricPoint]
  serviceHealth(serviceName: String!): HealthStatus

  # Cross-service correlation
  relatedTraces(traceId: String!): [Trace]
  downstreamImpact(serviceFailure: ServiceFailure!): [ImpactedService]
}

type Trace {
  traceId: String!
  spans: [Span!]!
  duration: Duration!
  status: TraceStatus!

  # Business context
  jobId: String
  tenantId: String
  errorDetails: String
}

```

**Webhook Integration for Real-time Alerts**:

```kotlin
// Webhook notifications with trace context
@Component
class AlertWebhookService {

    fun sendAlert(alert: Alert, traceContext: TraceContext) {
        val webhook = WebhookPayload(
            alertId = alert.id,
            severity = alert.severity,
            message = alert.message,
            traceId = traceContext.traceId,
            spanId = traceContext.spanId,
            links = AlertLinks(
                xrayTrace = "<https://console.aws.amazon.com/xray/trace/${traceContext.traceId}>",
                cloudwatchLogs = generateLogUrl(traceContext),
                grafanaDashboard = generateDashboardUrl(alert.service)
            )
        )

        webhookClient.send(webhook)
    }
}

```

## 12. Conclusion and Recommendations

### 11.1 Recommendation

**Proceed with OpenTelemetry migration** based on the following factors:

1. **Strategic Value**: Aligns with industry standards and future-proofs telemetry
2. **Technical Benefits**: Improved observability and operational flexibility
3. **Manageable Risk**: Well-defined migration strategy with rollback options
4. **ROI Positive**: Long-term benefits outweigh implementation costs

### 11.2 Critical Success Factors

1. **Team Training**: Invest in OTEL education and best practices
2. **Phased Approach**: Gradual rollout with validation at each stage
3. **Dual-Write Strategy**: Maintain data consistency during migration
4. **Monitoring**: Comprehensive monitoring of migration progress
5. **Documentation**: Thorough documentation for operations team

### 11.3 Next Steps

1. **Approve Resource Allocation**: Assign dedicated team members
2. **Set Up Development Environment**: Configure OTEL collector in dev/staging
3. **Begin Phase 1**: Start with infrastructure setup and team training
4. **Weekly Reviews**: Establish weekly migration progress reviews
5. **Risk Assessment**: Weekly risk assessment and mitigation updates

---

*This document serves as the foundation for PDR's OpenTelemetry migration initiative and should be updated as implementation progresses and new insights are gained.*