# IWE Stats Collector Migration to Splunk via OpenTelemetry

## Executive Summary

This document outlines how Integration Workflow Engine (IWE) Stats Collector will migrate from CloudWatch/TimeStream to Splunk when triggered by organizational standardization. SecOps and Operations teams have adopted Splunk as the enterprise monitoring platform. To maintain flexibility while aligning with this standard, PDR will use OpenTelemetry (OTEL) as an abstraction layer between our data collection and backend storage.

## Organizational Context

### Why Splunk

The migration to Splunk is driven by organizational needs:

- SecOps, Security, and Operations teams have standardized on Splunk
- Maintaining multiple monitoring platforms (CloudWatch, TimeStream, Grafana, and Splunk) creates operational overhead
- Consolidating to a single platform reduces complexity and improves cross-team collaboration

This is not a technical choice by IWE team, but an organizational alignment requirement.

### Why OpenTelemetry

Using OTEL as our telemetry pipeline provides:

- **Vendor Independence**: Ability to change backends without modifying IWE client libraries
- **Single Change Point**: Modify OTEL collectors rather than TypeScript, Python, and Kotlin clients
- **Gradual Migration**: Support dual-write during transition periods
- **Future Flexibility**: If organizational standards change, IWE can adapt quickly

## IWE Stats Collector Architecture

### Current State

IWE Stats Collector consists of:

1. **Multi-Language Clients** (TypeScript, Python, Kotlin)
    - Provide abstraction over Kafka and Avro
    - Manage job IDs and span IDs automatically
    - Send structured events to Kafka topics
2. **Avro Event Types**
    - **JobStatus**: Tracks job lifecycle (START, PROCESS_STEP_START/END, JOB_END, JOB_END_EXCEPTION)
    - **LogEvent**: Structured logs with severity levels (DEBUG, INFO, WARN, ERROR, FATAL)
    - **Stat**: Metrics with type (LEVEL, COUNT, TIMING) and units
    - **Common Fields**: tenant_id, job_id, trace_id, span_id, timestamp
3. **Kafka Topics**
    - `iwe-stats-job`: Job status transitions
    - `iwe-stats-log`: Application logs
    - `iwe-stats-stat`: Metrics and statistics
4. **Current Consumers**
    - Read from Kafka topics
    - Write to CloudWatch Logs and TimeStream

### Migration Phases

```mermaid
graph LR
    subgraph "Phase 1: Current"
        K1[Kafka] --> C1[Consumers]
        C1 --> CW[CloudWatch]
        C1 --> TS[TimeStream]
        TS --> G[Grafana]
    end

    subgraph "Phase 2: OTEL Introduction"
        K2[Kafka] --> C2[Consumers]
        C2 --> OT[OTEL Collector]
        OT --> CW2[CloudWatch]
        OT --> TS2[TimeStream]
        OT -.-> SP[Splunk HEC]
    end

    subgraph "Phase 3: Splunk Primary"
        K3[Kafka] --> C3[Consumers]
        C3 --> OT2[OTEL Collector]
        OT2 --> SP2[Splunk HEC]
        OT2 -.-> CW3[CloudWatch - break-glass]
    end

    style SP stroke-dasharray: 5 5
    style CW3 stroke-dasharray: 5 5

```

In Phase 2, we will gradually replace consumers that connect directly to TimeStream, CloudWatch Logs, and CloudWatch Metrics with OTEL. The OTEL collector will then write to TimeStream and CloudWatch. When we need to switch to Splunk, we'll simply reconfigure the OTEL output to point to Splunk HEC.

## OTEL Integration Strategy

### Implementation Approach

OTEL will be introduced at the consumer level, not in the client libraries:

- Minimizes changes to existing IWE clients
- Single point of modification (stats collector consumers)
- Allows team to learn OTEL in controlled environment
- Preserves existing Kafka-based architecture

### OTEL to Splunk HEC Data Flow

```mermaid
graph TB
    subgraph "IWE Stats Events"
        E1[JobStatus Events]
        E2[LogEvent Events]
        E3[Stat Events]
    end

    subgraph "OTEL Collector Pipeline"
        R[Kafka Receiver<br/>w/ Avro Deserialization]
        P[Processors<br/>- Extract metadata<br/>- Map to OTEL format<br/>- Batch events]
        E[Splunk HEC Exporter]
    end

    subgraph "Splunk"
        HEC[HTTP Event Collector<br/>:8088]
        I1[iwe_logs index]
        I2[iwe_metrics index]
        I3[iwe_traces index]
    end

    E1 --> R
    E2 --> R
    E3 --> R

    R --> P
    P --> E
    E --> HEC

    HEC --> I1
    HEC --> I2
    HEC --> I3

```

### Key OTEL Components

1. **Kafka Receiver**
    - Connects to existing Kafka topics
    - Integrates with Schema Registry for Avro deserialization
    - Maintains consumer group for reliability
2. **Processors**
    - Extract PDR metadata (tenant_id, job_id, trace_id, span_id)
    - Transform Avro events to OTEL semantic conventions
    - Batch events for efficient transmission
3. **Splunk HEC Exporter**
    - Send logs to `pdr_logs` index
    - Send metrics to `pdr_metrics` index
    - Send traces to `pdr_traces` index

## Splunk Integration Details

### Index Structure

IWE will use three primary indexes:

- **iwe_logs**: All LogEvent data with job correlation
- **iwe_metrics**: Stat events converted to Splunk metrics
- **iwe_traces**: Job execution traces built from trace_id/span_id

### Data Mapping

| IWE Event Type | Splunk Destination | Key Fields Preserved |
| --- | --- | --- |
| JobStatus | iwe_logs (events) | job_id, status, trace_id, timestamp |
| LogEvent | iwe_logs | job_id, level, message, trace_id |
| Stat | iwe_metrics | metric_name, value, unit, dimensions |

### Multi-Tenant Considerations

- Tenant isolation via `tenant_id` field
- Search-time field extraction for flexibility
- Role-based access control configured by Ops team

## Implementation Considerations

### Break-Glass Monitoring

Even after Splunk migration:

- Maintain minimal CloudWatch writes for operational continuity
- Local AWS account isolation for emergency access
- Critical metrics duplicated locally

### Risks and Mitigations

| Risk | Mitigation |
| --- | --- |
| Data loss during migration | Dual-write period with validation |
| OTEL collector failure | Maintain Kafka persistence, consumer replay |
| Schema evolution issues | Avro backward compatibility, gradual rollout |
| Performance degradation | Load testing, gradual traffic shifting |

### Success Criteria

- Zero data loss during migration
- Query performance comparable to current solution
- All PDR dashboards replicated in Splunk
- Successful correlation by job_id across all data types

## Benefits of This Approach

1. **Minimal Application Changes**: IWE clients remain unchanged
2. **Gradual Migration**: Phase approach reduces risk
3. **Vendor Flexibility**: OTEL prevents lock-in to Splunk
4. **Operational Continuity**: Break-glass monitoring preserved
5. **Team Learning**: Controlled OTEL adoption path

## Next Steps

When Splunk migration is triggered:

1. **Preparation Phase** (4-6 weeks)
    - Deploy OTEL collectors in development
    - Validate Avro deserialization with Schema Registry
    - Create Splunk indexes and HEC tokens
    - Performance testing with production-like loads
2. **Dual-Write Phase** (8-12 weeks)
    - Enable OTEL collectors in production
    - Write to both TimeStream/CloudWatch and Splunk
    - Daily validation of data completeness
    - Replicate critical dashboards in Splunk
3. **Cutover Phase** (2-4 weeks)
    - Switch primary monitoring to Splunk
    - Maintain CloudWatch for break-glass only
    - Decommission TimeStream writes
    - Archive historical data
4. **Optimization Phase** (Ongoing)
    - Tune Splunk queries for PDR use cases
    - Implement advanced correlations
    - Reduce CloudWatch footprint to minimum

The migration of IWE Stats Collector to Splunk represents organizational alignment rather than technical preference. By using OpenTelemetry as an abstraction layer, IWE maintains flexibility while meeting enterprise standards. The phased approach, with OTEL implementation at the consumer level, minimizes risk and provides a clear path forward when the migration trigger occurs.

---

# Using Splunk for IWE Integration Handler Monitoring

This section outlines how the Engineering team will leverage Splunk to monitor and troubleshoot IWE integration handlers. Integration handlers are the workhorses of IWE, executing ETL jobs for data ingestion and event processing. With Splunk adoption, we can provide better visibility into handler execution, performance, and errors.

## Integration Handler Overview

IWE integration handlers are responsible for:

- Executing scheduled and triggered ETL jobs
- Processing data from various sources (APIs, databases, files)
- Transforming and routing data to target systems
- Managing job state and error handling

Each handler execution generates telemetry data including job status transitions, logs, and performance metrics - all correlated by job_id.

## Monitoring Requirements for Handlers

### Key Questions We Need to Answer

1. **Job Execution**
    - Which jobs are currently running?
    - What is the success/failure rate by handler type?
    - How long are jobs taking compared to SLA?
2. **Error Analysis**
    - What are the most common failure patterns?
    - Which handlers are experiencing issues?
    - Are failures related to source systems or handler logic?
3. **Performance Monitoring**
    - Which handlers consume the most resources?
    - Are there performance degradations over time?
    - What is the throughput by handler type?
4. **Business Impact**
    - Which tenants are affected by failures?
    - What is the data processing backlog?
    - Are we meeting data freshness requirements?

## Splunk Implementation for Handlers

### Data Model

```mermaid
graph TD
    subgraph "Handler Telemetry"
        H[Handler Execution]
        H --> JS[JobStatus Events]
        H --> LE[LogEvents]
        H --> ST[Stats/Metrics]
    end

    subgraph "Splunk Indexes"
        JS --> I1[iwe_logs<br/>Job lifecycle events]
        LE --> I1
        ST --> I2[iwe_metrics<br/>Performance data]
    end

    subgraph "Correlations"
        I1 --> JID[job_id]
        I2 --> JID
        JID --> UV[Unified View]
    end

```

### Using Existing IWE Fields for Handler Monitoring

IWE's Avro schema already provides the fields needed for handler monitoring:

| Field | Purpose | Handler Example |
| --- | --- | --- |
| namespace | Handler/integration type | "com.example.iwe.salesforce", "com.example.iwe.s3import" |
| job_id | Unique execution identifier | "550e8400-e29b-41d4-a716-446655440000" |
| handler_arn | Lambda ARN (when applicable) | "arn:aws:lambda:us-east-1:123:function:iwe-salesforce-sync" |
| details | Handler-specific context | {"source": "crm_prod", "records": "5000"} |
| error_detail | Structured error information | {"error_type": "API_LIMIT", "retry_after": "300"} |
| originating_event | Trigger information | S3 event, schedule, or API call that started the job |

### Key Splunk Searches for Handlers

### Handler Health Dashboard

```
# Handler success rate by namespace (last 24h)
index=iwe_logs status="JOB_END" OR status="JOB_END_EXCEPTION"
| eval handler=replace(namespace, "com.example.iwe.", "")
| eval success=if(status="JOB_END",1,0)
| stats count as total, sum(success) as successful by handler
| eval success_rate=round((successful/total)*100,2)
| sort -success_rate

# Currently running handlers
index=iwe_logs status="JOB_START"
| join type=left job_id [
    search index=iwe_logs status="JOB_END*"
    | stats latest(_time) as end_time by job_id
]
| where isnull(end_time)
| eval handler=replace(namespace, "com.example.iwe.", "")
| table job_id, handler, tenant_id, handler_arn, _time as start_time
| eval duration=now()-start_time

# Handler execution duration trends
index=iwe_logs status="JOB_START" OR status="JOB_END"
| transaction job_id startswith="JOB_START" endswith="JOB_END"
| eval handler=replace(namespace, "com.example.iwe.", "")
| timechart span=1h avg(duration) as avg_duration by handler

```

### Error Analysis

```
# Top handler errors by namespace
index=iwe_logs level="ERROR" namespace="com.example.iwe.*"
| eval handler=replace(namespace, "com.example.iwe.", "")
| rex field=message "(?<error_type>[A-Z_]+_ERROR)"
| stats count by handler, error_type, error_detail
| sort -count

# Handler failure patterns
index=iwe_logs status="JOB_END_EXCEPTION"
| eval handler=replace(namespace, "com.example.iwe.", "")
| bucket _time span=1h
| stats count by _time, handler, error_detail
| where count > 5

# Tenant impact analysis
index=iwe_logs status="JOB_END_EXCEPTION"
| eval handler=replace(namespace, "com.example.iwe.", "")
| stats dc(job_id) as failed_jobs by tenant_id, handler
| sort -failed_jobs

```

### Performance Monitoring

```
# Handler resource utilization by namespace
index=iwe_metrics metric_name="memory.used" OR metric_name="cpu.percent"
| eval handler=replace(namespace, "com.example.iwe.", "")
| timechart span=5m avg(value) by metric_name, handler

# Data processing throughput
index=iwe_metrics metric_name="records.processed" stat_type="COUNT"
| eval handler=replace(namespace, "com.example.iwe.", "")
| timechart span=1h sum(value) as records by handler

# Handler execution frequency by namespace
index=iwe_logs status="JOB_START"
| eval handler=replace(namespace, "com.example.iwe.", "")
| timechart span=1h count by handler

# Lambda-specific handler monitoring
index=iwe_logs handler_arn=* status="JOB_START" OR status="JOB_END"
| rex field=handler_arn "function:(?<lambda_name>[^:]+)"
| transaction job_id startswith="JOB_START" endswith="JOB_END"
| stats avg(duration) as avg_duration, count by lambda_name

```

### Alerting Strategy

Critical alerts for handler operations:

1. **Handler Failure Spike**
    - Condition: Failure rate > 10% over 15 minutes
    - Action: Page on-call engineer
2. **Long Running Handler**
    - Condition: Handler running > 2x expected duration
    - Action: Notify handler team
3. **Handler Starvation**
    - Condition: No executions in expected interval
    - Action: Check scheduler health
4. **Resource Exhaustion**
    - Condition: Memory/CPU > 90% sustained
    - Action: Scale or investigate

## Integration with Handler Development

### Local Development Support

Developers can query Splunk to understand handler behavior:

```
# Debug specific job execution
index=iwe_logs job_id="12345-abcd-6789"
| sort _time
| table _time, status, level, message, span_id

# Compare dev vs prod handler performance
index=iwe_metrics handler_version="2.3.1-dev" OR handler_version="2.3.0"
| stats avg(value) as avg_duration by handler_version
WHERE metric_name="handler.duration"

```

### Handler Testing Validation

Use Splunk to validate handler behavior during testing:

```
# Verify expected log patterns
index=iwe_logs namespace="com.example.iwe.*" tenant_id="test-*"
| stats count by status
| transpose

# Check metric emission
index=iwe_metrics namespace="com.example.iwe.*" tenant_id="test-*"
| stats dc(metric_name) as unique_metrics

# Validate job completion for specific namespace
index=iwe_logs namespace="com.example.iwe.salesforce"
| transaction job_id startswith="JOB_START" endswith="JOB_END*"
| table job_id, duration, eventcount, closed_txn
| where closed_txn=1

```

## Best Practices for Handler Observability

### Structured Logging with Existing Schema

Handlers emit structured logs that conform to PDR's Avro schemas:

```json
{
  "metadata": {
    "tenant_id": "acme-corp",
    "job_id": "550e8400-e29b-41d4-a716-446655440000",
    "namespace": "com.example.iwe.salesforce",
    "trace_id": "4bf92f3577b34da6a3ce929d0e0e4736",
    "span_id": "00f067aa0ba902b7",
    "timestamp": 1710504645123
  },
  "status": "PROCESS_STEP_START",
  "details": {
    "step": "fetch_records",
    "object": "Account",
    "expected_count": "5000"
  }
}

```

### Metric Naming Conventions

Use consistent metric names within the existing PDR structure:

- `memory.used` - Memory consumption
- `cpu.percent` - CPU utilization
- `duration.ms` - Execution time in milliseconds
- `records.processed` - Business metric with COUNT type
- `api.calls` - External service usage with COUNT type

### Using the Details Field

The JobStatus `details` field (map<string,string>) captures handler-specific context:

```json
{
  "metadata": {
    "namespace": "com.example.iwe.salesforce",
    "job_id": "550e8400-e29b-41d4-a716-446655440000",
    ...
  },
  "status": "PROCESS_STEP_START",
  "details": {
    "step": "fetch_records",
    "object": "Account",
    "batch_size": "5000",
    "api_version": "v58.0"
  }
}

```

### Trace Context

Always include trace context for distributed debugging:

- Propagate trace_id through all handler operations
- Create spans for significant operations
- Log span_id with each log entry

## Migration Considerations

When Splunk migration occurs:

1. **Historical Data**
    - Export critical handler metrics from TimeStream
    - Import recent job history for trend analysis
2. **Dashboard Recreation**
    - Replicate existing CloudWatch dashboards
    - Add new handler-specific visualizations
3. **Alert Migration**
    - Convert CloudWatch alarms to Splunk alerts
    - Enhance with Splunk's correlation capabilities

## Benefits for Handler Operations

1. **Unified Debugging** - Correlate logs, metrics, and traces in one place
2. **Historical Analysis** - Long-term trends for capacity planning
3. **Cross-Handler Insights** - Compare performance across integration types
4. **Faster Root Cause Analysis** - Rich query language for investigation
5. **Proactive Monitoring** - Detect patterns before they become incidents

Splunk provides the Engineering team with powerful capabilities for monitoring IWE integration handlers. By leveraging job correlation, structured logging, and consistent metrics, we can deliver better visibility into handler operations and faster issue resolution. The migration to Splunk will enhance our ability to support the growing number of integration handlers while maintaining high reliability standards.

---

# Why Direct Integration via OTEL Instead of CloudWatch

### The Performance Reality

IWE has invested in building a high-performance telemetry pipeline that delivers real-time visibility into handler execution. Routing this data through CloudWatch before sending to Splunk would be like buying a race car and then towing it behind a rusty minivan - it defeats the entire purpose.

### CloudWatch Limitations for Real-Time Operations

1. **Ingestion Delays**
    - CloudWatch Logs has documented delays of 5-30 seconds for log availability
    - CloudWatch Metrics can take 1-3 minutes to become queryable
    - These delays compound when using CloudWatch as an intermediary to Splunk
2. **Limited Query Capabilities**
    - CloudWatch Insights is constrained compared to SPL
    - No real-time correlation across logs, metrics, and traces
    - Basic statistical functions versus Splunk's ML capabilities
3. **Performance Bottlenecks**
    - API rate limits when pulling data from CloudWatch
    - Batch processing delays in CloudWatch-to-Splunk integrations
    - Additional latency from polling-based data collection

### Direct OTEL to Splunk HEC Benefits

```mermaid
graph LR
    subgraph "Anti-Pattern: Through CloudWatch"
        H1[Handlers] --> CW1[CloudWatch<br/>5-30s delay]
        CW1 --> P1[Polling/Kinesis<br/>1-5min delay]
        P1 --> S1[Splunk]
        style CW1 fill:#ffcccc,color:black
        style P1 fill:#ffcccc,color:black
    end

    subgraph "Recommended: Direct via OTEL"
        H2[Handlers] --> OT[OTEL Collector<br/><1s latency]
        OT --> HEC[Splunk HEC<br/>Real-time]
        style OT fill:#ccffcc,color:black
        style HEC fill:#ccffcc,color:black
    end

```

### Why OTEL Instead of Direct Splunk HEC Integration

While we could integrate directly with Splunk HEC from our handlers, using OTEL provides critical advantages:

1. **Vendor Independence**
    - No Splunk-specific code in handlers
    - Easy to switch or dual-write to other platforms
    - Protection against vendor lock-in
2. **Advanced Processing**
    - Batching and compression at collector level
    - Smart sampling and filtering
    - Enrichment with infrastructure metadata
3. **Operational Benefits**
    - Centralized configuration management
    - Buffer and retry logic outside application code
    - Graceful degradation if Splunk is unavailable
4. **Cost Control**
    - Filter and sample before data reaches Splunk
    - Route different data types to appropriate storage
    - Reduce Splunk license consumption

### The Investment Logic

Organizations adopting Splunk are paying premium prices for:

- Real-time search and correlation
- Advanced analytics and ML
- Sub-second query performance
- Enterprise-grade reliability

Routing data through CloudWatch first:

- Adds 30 seconds to 5 minutes of latency
- Loses trace correlation during transit
- Introduces additional failure points
- Negates Splunk's real-time capabilities

### Architectural Decision

IWE's architecture decision is clear:

- **For break-glass monitoring**: Minimal CloudWatch for AWS-native operational access
- **For primary observability**: Direct OTEL to Splunk HEC for performance
- **Never**: CloudWatch as an intermediary to Splunk

This approach ensures we fully utilize the capabilities we're paying for, rather than handicapping our expensive observability platform with unnecessary intermediaries.

When Splunk migration occurs:

1. **Historical Data**
    - Export critical handler metrics from TimeStream
    - Import recent job history for trend analysis
2. **Dashboard Recreation**
    - Replicate existing CloudWatch dashboards
    - Add new handler-specific visualizations
3. **Alert Migration**
    - Convert CloudWatch alarms to Splunk alerts
    - Enhance with Splunk's correlation capabilities

## Benefits for Handler Operations

1. **Unified Debugging** - Correlate logs, metrics, and traces in one place
2. **Historical Analysis** - Long-term trends for capacity planning
3. **Cross-Handler Insights** - Compare performance across integration types
4. **Faster Root Cause Analysis** - Rich query language for investigation
5. **Proactive Monitoring** - Detect patterns before they become incidents

## Conclusion

Splunk provides the Engineering team with powerful capabilities for monitoring IWE integration handlers. By leveraging job correlation, structured logging, and consistent metrics, we can deliver better visibility into handler operations and faster issue resolution. The migration to Splunk will enhance our ability to support the growing number of integration handlers while maintaining high reliability standards.