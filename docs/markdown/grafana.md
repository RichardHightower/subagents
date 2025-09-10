# Integration Workflow Engine: Grafana Monitoring and Observability Strategy

## Executive Summary

This document outlines our comprehensive monitoring and observability strategy for the Integration Workflow Engine (IWE).
We are implementing a phased approach that establishes Grafana and AWS TimeStream as our interim monitoring solution
while preparing for an eventual migration to Splunk. Our architecture leverages OpenTelemetry as the core instrumentation
framework, ensuring flexibility and vendor neutrality as we evolve our monitoring capabilities.

### Current State

We currently collect job statistics, logs, and metrics through our IWE services and store them in AWS TimeStream and
CloudWatch. However, we lack unified dashboards and visualization capabilities, making it difficult to gain insights into system performance, identify bottlenecks, and proactively address issues.

### Strategic Vision

Our monitoring strategy follows a three-phase approach:

**Important Note:** Alerting is explicitly out of scope for this initial phase. The primary focus is on establishing comprehensive dashboards for visibility and analysis. Alert configuration will be addressed in subsequent phases once dashboard requirements are validated and understood.

1. **Phase 1 (September - November 2025)**: Deploy Grafana with TimeStream integration for immediate visibility through dashboards while creating discovery spikes for OpenTelemetry and Splunk
2. **Phase 2 (November 2025 - December 2026)**: Enhance with OpenTelemetry for distributed tracing and standardized telemetry
3. **Phase 3 (June 2026 onwards)**: Migrate to Splunk as the enterprise standard platform

This phased approach allows us to deliver immediate value while maintaining flexibility for future platform decisions.

---

## Table of Contents

1. [Current State Analysis](#1-current-state-analysis)
   - 1.1 [Existing Data Collection Infrastructure](#11-existing-data-collection-infrastructure)
   - 1.2 [Current Storage Architecture](#12-current-storage-architecture)
   - 1.3 [Current Challenges and Pain Points](#13-current-challenges-and-pain-points)
2. [Monitoring Requirements and Objectives](#2-monitoring-requirements-and-objectives)
   - 2.1 [Business Requirements](#21-business-requirements)
   - 2.2 [Technical Requirements](#22-technical-requirements)
   - 2.3 [Key Metrics to Monitor](#23-key-metrics-to-monitor)
3. [Interim Solution: Grafana Implementation](#3-interim-solution-grafana-implementation)
   - 3.1 [Why Grafana as the Interim Solution](#31-why-grafana-as-the-interim-solution)
   - 3.2 [Grafana Architecture Overview](#32-grafana-architecture-overview)
   - 3.3 [Grafana Deployment Configuration](#33-grafana-deployment-configuration)
   - 3.4 [Security Configuration](#34-security-configuration)
4. [Dashboard Design and Implementation](#4-dashboard-design-and-implementation)
   - 4.1 [Dashboard Strategy](#41-dashboard-strategy)
   - 4.2 [Job Performance Dashboard](#42-job-performance-dashboard)
5. [Dashboard Design and Implementation (continued)](#5-dashboard-design-and-implementation)
   - 5.1 [Dashboard Strategy](#51-dashboard-strategy)
   - 5.2 [Job Performance Dashboard](#52-job-performance-dashboard)
   - 5.3 [System Health Dashboard](#53-system-health-dashboard)
   - 5.4 [Alert Configuration](#54-alert-configuration)
6. [Network Architecture](#712-network-architecture)
7. [Implementation Timeline and Resources](#8-implementation-timeline-and-resources)
   - 8.1 [Project Phases](#81-project-phases)
   - 8.2 [Resource Requirements](#82-resource-requirements)
   - 8.3 [Success Metrics](#83-success-metrics)
   - 8.4 [Risk Management](#84-risk-management)
8. [Conclusion](#conclusion)

---

## 1. Current State Analysis

### 1.1 Existing Data Collection Infrastructure

Our Integration Workflow Engine currently generates three primary types of telemetry data, each serving specific monitoring needs:

### 1.1.1 Job Status Events

Job status events track the lifecycle of data processing jobs through the platform. These events are generated at key transition points and contain critical metadata for performance analysis and troubleshooting.

**Current Implementation (simulated code):**

The following code demonstrates how our IWE services currently emit job status events. This function serves as the primary telemetry generation point, capturing critical job lifecycle information at key transitions throughout the processing pipeline:

```python
# Example of current job status event generation in IWE services
def emit_job_status(job_id, status, component, tenant_id, duration_ms=None):
    """
    Emits a job status event to our monitoring infrastructure.
    This function is called at key points in the job lifecycle:
    - When a job is initiated
    - During processing phase transitions
    - Upon completion or failure
    - During retry attempts
    """
    event = {
        'timestamp': datetime.utcnow().isoformat(),
        'job_id': job_id,
        'tenant_id': tenant_id,
        'component': component,  # 'ingestion', 'processing', 'export'
        'status': status,  # 'INITIATED', 'PROCESSING', 'COMPLETED', 'FAILED', 'RETRYING'
        'duration_ms': duration_ms,
        'retry_count': get_retry_count(job_id),
        'error_message': get_error_message(job_id) if status == 'FAILED' else None,
        'metadata': {
            'data_volume_bytes': get_data_volume(job_id),
            'record_count': get_record_count(job_id),
            'partition_key': get_partition_key(job_id)
        }
    }

    # Events are published to Kafka for consumption by monitoring services
    kafka_producer.send('iwe-stats-job', event)

```

**Step-by-Step Process of Job Status Event Generation:**

1. **Event Construction**: The function builds a comprehensive event dictionary containing:
   - A UTC timestamp marking when the event occurred
   - Unique job and tenant identifiers for tracking and multi-tenancy
   - Component name indicating which part of the pipeline (ingestion, processing, or export) generated the event
   - Current job status (INITIATED, PROCESSING, COMPLETED, FAILED, or RETRYING)
   - Processing duration in milliseconds for completed jobs
   - Retry count to track resilience patterns

2. **Error Handling**: For failed jobs, the function captures:
   - Detailed error messages for debugging
   - Stack traces when available
   - Retry attempt history

3. **Metadata Enrichment**: Additional context is added including:
   - Data volume in bytes to track throughput
   - Record count for batch size analysis
   - Partition key for data distribution tracking

4. **Event Publishing**: The constructed event is published to the 'pdr-stats-job' Kafka topic where it becomes available for downstream consumers to process, aggregate, and store in TimeStream for monitoring and analysis.

**Data Flow:** IWE Services → Kafka (MSK) → Event Consumers → TimeStream/CloudWatch

### 1.1.2 Log Events

Log events capture detailed operational information, errors, and debugging data from all PDR components. These are essential for troubleshooting and understanding system behavior.

**Current Logging Architecture (simulated code):**

Our logging implementation uses structured logging with the structlog library to ensure consistent, machine-readable log output across all IWE components. This centralized logging wrapper provides standardized log formatting that facilitates efficient querying and analysis in our monitoring systems:

```python
# Structured logging implementation
import structlog

logger = structlog.get_logger()

class IWELogger:
    """
    Centralized logging wrapper that ensures consistent
    structured logging across all IWE components.
    """

    def log_operation(self, operation_type, context):
        """
        Logs operational events with full context.
        Used for tracking normal system operations.
        """
        logger.info(
            "iwe.operation",
            operation=operation_type,
            job_id=context.get('job_id'),
            tenant_id=context.get('tenant_id'),
            component=context.get('component'),
            duration_ms=context.get('duration_ms'),
            **context
        )

    def log_error(self, error, context):
        """
        Logs errors with full stack traces and context.
        Critical for debugging production issues.
        """
        logger.error(
            "iwe.error",
            error_type=type(error).__name__,
            error_message=str(error),
            stack_trace=traceback.format_exc(),
            job_id=context.get('job_id'),
            **context
        )

```

**Step-by-Step Process of Structured Logging Implementation:**

1. **Logger Initialization**: The code uses structlog to create a structured logger instance that ensures all log entries follow a consistent format with proper field extraction for downstream processing.

2. **Operational Logging (log_operation method)**:
   - Captures routine operational events with the prefix "pdr.operation"
   - Includes essential context fields: operation type, job ID, tenant ID, and component name
   - Records performance metrics like duration in milliseconds
   - Accepts additional context via kwargs for flexibility
   - Logs at INFO level for normal operational visibility

3. **Error Logging (log_error method)**:
   - Specifically designed for error scenarios with the prefix "pdr.error"
   - Captures the error type using Python's type introspection
   - Converts error objects to string messages for readability
   - Includes full stack traces using traceback.format_exc() for debugging
   - Preserves job context to correlate errors with specific processing jobs
   - Logs at ERROR level to ensure proper alerting and visibility

4. **Context Preservation**: Both methods maintain job and tenant context throughout the logging process, enabling:
   - Multi-tenant log filtering and analysis
   - End-to-end job tracing across components
   - Performance analysis per tenant or job type

5. **Structured Output**: All logs are emitted as structured JSON, making them easily parseable by log aggregation systems and enabling efficient querying in TimeStream or CloudWatch.

### 1.1.3 System Metrics

System metrics provide real-time insights into resource utilization, throughput, and performance characteristics of the PDR infrastructure.

**Metrics Collection Points:**

**Throughput Metrics:**

- **events_per_second**: Rate of events processed
- **bytes_per_second**: Data throughput rate
- **records_per_batch**: Batch processing efficiency

**Latency Metrics:**

- **end_to_end_latency_ms**: Total processing time
- **component_latency_ms**: Per-component processing time
- **queue_wait_time_ms**: Time spent in queues

**Resource Metrics:**

- **cpu_utilization_percent**: CPU usage per container
- **memory_utilization_percent**: Memory usage per container
- **network_io_bytes**: Network traffic volume

**Kafka Metrics:**

- **consumer_lag_records**: Kafka consumer lag
- **partition_offset_delta**: Partition processing progress
- **rebalance_events**: Consumer group rebalances

### 1.2 Current Storage Architecture

Our telemetry data is stored in AWS TimeStream, our primary time-series database optimized for metrics and structured events:

### 1.2.1 AWS TimeStream Database

TimeStream serves as our primary time-series database for metrics and structured events. We maintain separate tables for different data types to optimize query performance and manage retention policies effectively.

**Database Schema Design (approximation):**

```sql
-- TimeStream database structure with detailed field descriptions
-- This schema is designed to support efficient time-series queries
-- while maintaining data consistency across components

-- Job Status Table: Tracks job lifecycle events
CREATE TABLE platform_job_status (
    time TIMESTAMP,           -- Event timestamp (automatic)
    job_id VARCHAR,           -- Unique job identifier (UUID)
    tenant_id VARCHAR,        -- Multi-tenant isolation
    status VARCHAR,           -- Job state: INITIATED, PROCESSING, COMPLETED, FAILED
    component VARCHAR,        -- Processing component: ingestion, processing, export
    duration_ms BIGINT,       -- Processing duration in milliseconds
    retry_count INT,          -- Number of retry attempts
    error_message VARCHAR,    -- Error details for failed jobs
    metadata JSON            -- Additional flexible metadata
)
WITH (
    -- Memory store retains recent data for fast queries
    MemoryStoreRetentionPeriodInHours = 1,
    -- Magnetic store for long-term retention
    MagneticStoreRetentionPeriodInDays = 365
);

-- Log Events Table: Centralized structured logging
CREATE TABLE platform_log_events (
    time TIMESTAMP,
    log_id VARCHAR,           -- Unique log entry identifier
    job_id VARCHAR,           -- Associated job (if applicable)
    tenant_id VARCHAR,
    log_level VARCHAR,        -- INFO, WARN, ERROR, DEBUG
    component VARCHAR,
    message VARCHAR,          -- Log message
    stack_trace VARCHAR,      -- Full stack trace for errors
    context JSON             -- Additional context data
)
WITH (
    MemoryStoreRetentionPeriodInHours = 1,
    MagneticStoreRetentionPeriodInDays = 30  -- Shorter retention for logs
);

-- System Metrics Table: Performance and resource metrics
CREATE TABLE platform_system_stats (
    time TIMESTAMP,
    metric_name VARCHAR,      -- Metric identifier
    metric_value DOUBLE,      -- Numeric value
    unit VARCHAR,            -- Unit of measurement
    component VARCHAR,
    tenant_id VARCHAR,
    dimensions JSON          -- Additional metric dimensions
)
WITH (
    MemoryStoreRetentionPeriodInHours = 1,
    MagneticStoreRetentionPeriodInDays = 90
);

```

### 1.2.2 Data Retention Strategy

**TimeStream Retention Policies:**

| Data Type | Memory Store | Magnetic Store | Total Retention |
| --- | --- | --- | --- |
| Job Status | 1 hour | 365 days | 1 year |
| Log Events | 1 hour | 30 days | 30 days |
| System Metrics | 1 hour | 90 days | 90 days |

### 1.3 Current Challenges and Pain Points

Our current monitoring infrastructure faces several challenges that this strategy addresses:

1. **Lack of Unified Visualization**: No centralized dashboards for comprehensive system overview
2. **Limited Correlation Capabilities**: Difficulty correlating events across different data sources
3. **Manual Investigation Required**: No automated alerting or anomaly detection
4. **Scalability Concerns**: The Current approach doesn't scale well with increasing data volume
5. **Vendor Lock-in Risk**: Heavy dependence on AWS-specific services limits flexibility

---

## 2. Monitoring Requirements and Objectives

### 2.1 Business Requirements

Our monitoring solution must support critical business objectives and operational needs:

### 2.1.1 Real-time Operational Visibility

- **Requirement**: Sub-minute latency for critical metrics
- **Rationale**: Enable rapid response to production issues
- **Success Criteria**: Dashboard refresh rate ≤ 30 seconds

### 2.1.2 Multi-tenant Isolation

- **Requirement**: Complete data segregation between tenants
- **Rationale**: Ensure data privacy and enable per-tenant analytics
- **Success Criteria**: Role-based access control with tenant filtering

### 2.1.3 Cost Attribution

- **Requirement**: Track resource consumption per tenant
- **Rationale**: Enable accurate cost allocation and capacity planning
- **Success Criteria**: Monthly cost reports with <5% variance

### 2.2 Technical Requirements

### 2.2.1 Performance Requirements

**Query Response Time:**

| Percentile | Target |
| --- | --- |
| P50 | < 1 second |
| P95 | < 5 seconds |
| P99 | < 10 seconds |

**Data Ingestion:**

- **Throughput**: > 100,000 events/second
- **Latency**: < 5 seconds end-to-end

**Dashboard Performance:**

- **Initial Load**: < 3 seconds
- **Refresh**: < 1 second

**Data Retention:**

- **High Resolution**: 24 hours
- **Standard Resolution**: 30 days
- **Archived**: 1 year

### 2.2.2 Scalability Requirements

- Support 10x growth in data volume over 2 years
- Horizontal scaling without service disruption
- Automatic resource provisioning based on load

### 2.2.3 Reliability Requirements

- 99.99% availability for dashboard access
- Zero data loss for critical metrics
- Automated backup and disaster recovery

### 2.3 Key Metrics to Monitor

Our monitoring strategy focuses on critical system health metrics to ensure infrastructure stability and performance:

### 2.3.1 System Health Metrics

System health metrics ensure infrastructure stability and performance:

**Kafka Metrics:**

| Metric | Description | Threshold | Alert Condition |
| --- | --- | --- | --- |
| Consumer Lag | Lag between producer and consumer | < 1000 messages | Lag > threshold for 5 minutes |
| Partition Balance | Distribution of partitions across consumers | < 20% deviation from average | Imbalance detected |

**Resource Utilization:**

| Resource | Warning Threshold | Critical Threshold | Scaling Trigger | Additional Settings |
| --- | --- | --- | --- | --- |
| CPU Utilization | 70% | 90% | 80% | Auto-scale enabled |
| Memory Utilization | 75% | 85% | N/A | OOM prevention enabled |
| Network Throughput | N/A | 1 Gbps (in/out) | N/A | 2x burst capacity |

---

## 3. Interim Solution: Grafana Implementation

### 3.1 Why Grafana as the Interim Solution

Grafana serves as our interim monitoring solution for several strategic reasons:

### 3.1.1 Immediate Value Delivery

Grafana can be deployed quickly with minimal infrastructure changes, providing immediate visibility into our systems while we plan the longer-term Splunk migration. This approach follows the principle of delivering incremental value rather than waiting for a perfect solution.

### 3.1.2 Native TimeStream Integration

Grafana's official TimeStream plugin provides seamless integration with our existing data storage, eliminating the need for complex data migration or ETL processes during the interim period.

### 3.1.3 Cost-Effective Transition

Using Grafana allows us to defer significant licensing costs while we evaluate our exact Splunk requirements and negotiate enterprise agreements. The open-source nature of Grafana means we can invest in dashboards and queries that will inform our Splunk implementation.

### 3.1.4 Learning and Iteration

The Grafana implementation serves as a learning platform where we can:

- Refine our monitoring requirements
- Identify the most valuable metrics and visualizations
- Train the team on observability best practices
- Build institutional knowledge that will transfer to Splunk

### 3.2 Grafana Architecture Overview

Our Grafana deployment uses AWS Fargate for a cost-effective, serverless container deployment optimized for low traffic:

```mermaid
graph TB
    subgraph "User Access Layer"
        Users[Dashboard Users]
        API[API Consumers]
    end

    subgraph "AWS Infrastructure"
        subgraph "Network Layer"
            ALB[Application Load Balancer<br/>with SSL Termination]
            WAF[AWS WAF<br/>Security Rules]
        end

        subgraph "AWS Fargate"
            subgraph "Grafana Deployment"
                GT[Grafana Task<br/>Single Instance]
            end
        end

        subgraph "Supporting Services"
            Cache[ElastiCache Redis<br/>Query Results & Sessions]
            RDS[RDS PostgreSQL<br/>Grafana Configuration]
        end

        subgraph "Data Sources"
            TS[(TimeStream<br/>Time-series Data)]
            S3[S3 Bucket<br/>Dashboard Backups]
        end

        subgraph "Authentication"
            OIDC[OIDC Provider<br/>SSO Integration]
            IAM[IAM Roles<br/>Task Execution]
        end
    end

    Users --> WAF
    API --> WAF
    WAF --> ALB
    ALB --> GT

    GT --> Cache
    GT --> RDS
    GT --> TS
    GT --> S3

    OIDC --> GT
    IAM --> TS
    IAM --> S3

    style Users fill:#e1f5fe,color:black
    style TS fill:#ffcdd2,color:black
    style GT fill:#c8e6c9,color:black

```

### 3.3 Grafana Deployment Configuration

### 3.3.1 AWS Fargate Deployment

Our Grafana deployment uses AWS Fargate for serverless container orchestration, optimized for low traffic with cost efficiency (simulated deployment):

```json
{
  "family": "grafana-task",
  "taskRoleArn": "arn:aws:iam::123456789012:role/GrafanaTaskRole",
  "executionRoleArn": "arn:aws:iam::123456789012:role/GrafanaExecutionRole",
  "networkMode": "awsvpc",
  "requiresCompatibilities": ["FARGATE"],
  "cpu": "1024",
  "memory": "2048",
  "containerDefinitions": [
    {
      "name": "grafana",
      "image": "grafana/grafana:10.4.1",
      "essential": true,
      "portMappings": [
        {
          "containerPort": 3000,
          "protocol": "tcp"
        }
      ],
      "environment": [
        {
          "name": "GF_INSTALL_PLUGINS",
          "value": "grafana-timestream-datasource,grafana-piechart-panel"
        },
        {
          "name": "AWS_REGION",
          "value": "us-east-1"
        },
        {
          "name": "GF_DATABASE_TYPE",
          "value": "postgres"
        },
        {
          "name": "GF_DATABASE_HOST",
          "value": "grafana-db.rds.amazonaws.com"
        },
        {
          "name": "GF_DATABASE_PORT",
          "value": "5432"
        },
        {
          "name": "GF_REMOTE_CACHE_TYPE",
          "value": "redis"
        },
        {
          "name": "GF_REMOTE_CACHE_CONNSTR",
          "value": "addr=grafana-redis.cache.amazonaws.com:6379,pool_size=50"
        }
      ],
      "secrets": [
        {
          "name": "GF_DATABASE_USER",
          "valueFrom": "arn:aws:secretsmanager:us-east-1:123456789012:secret:grafana/db-username"
        },
        {
          "name": "GF_DATABASE_PASSWORD",
          "valueFrom": "arn:aws:secretsmanager:us-east-1:123456789012:secret:grafana/db-password"
        }
      ],
      "healthCheck": {
        "command": ["CMD-SHELL", "curl -f <http://localhost:3000/api/health> || exit 1"],
        "interval": 30,
        "timeout": 5,
        "retries": 3,
        "startPeriod": 60
      },
      "logConfiguration": {
        "logDriver": "awslogs",
        "options": {
          "awslogs-group": "/fargate/grafana",
          "awslogs-region": "us-east-1",
          "awslogs-stream-prefix": "grafana"
        }
      },
      "mountPoints": [
        {
          "sourceVolume": "grafana-storage",
          "containerPath": "/var/lib/grafana"
        }
      ]
    }
  ],
  "volumes": [
    {
      "name": "grafana-storage",
      "efsVolumeConfiguration": {
        "fileSystemId": "fs-12345678",
        "rootDirectory": "/grafana",
        "transitEncryption": "ENABLED",
        "authorizationConfig": {
          "accessPointId": "fsap-12345678",
          "iam": "ENABLED"
        }
      }
    }
  ]
}

```

### 3.3.2 TimeStream Data Source Configuration

The TimeStream data source is configured to optimize query performance and manage costs:

**Data Source Settings:**

| Setting | Value | Purpose |
| --- | --- | --- |
| **Connection** |  |  |
| Name | AWS TimeStream - Primary | Primary data source identifier |
| Type | grafana-timestream-datasource | Official TimeStream plugin |
| Access | Proxy | Server-side data access |
| Default | Yes | Default data source for panels |
| **Authentication** |  |  |
| Auth Type | IAM Role | Secure role-based access |
| Region | us-east-1 | Primary AWS region |
| IAM Role ARN | arn:aws:iam::123456789012:role/GrafanaTimeStreamReadOnly | Read-only access role |
| External ID | grafana-timestream-access | Additional security validation |
| **Database Configuration** |  |  |
| Default Database | platform_metrics | Primary metrics database |
| Default Table | platform_job_status | Main status table |
| Default Measure | job_metrics | Default metric measure |
| **Query Optimization** |  |  |
| Query Timeout | 30 seconds | Maximum query execution time |
| Max Concurrent Queries | 10 | Prevent resource exhaustion |
| Cache Timeout | 5 minutes | Result caching duration |
| Max Rows Per Query | 10,000 | Limit result set size |
| Query Inspector | Enabled | Monitor query costs |

### 3.4 Security Configuration

Security is paramount in our monitoring infrastructure. We implement multiple layers of security controls:

### 3.4.1 Authentication and Authorization

**Authentication Strategy:**

**Primary Authentication (OIDC/SSO):**

- **Provider**: Corporate SSO
- **Protocol**: OpenID Connect
- **Scopes**: openid, profile, email
- **Auto-provisioning**: Enabled
- **Default Role**: Viewer

**Role Mapping:**

| SSO Group | Grafana Role | Permissions |
| --- | --- | --- |
| platform-admin | Admin | Full system access |
| platform-developer | Editor | Create/edit dashboards |
| platform-viewer | Viewer | Read-only access |
| Default (no group) | Viewer | Read-only access |

**API Authentication:**

- **API Keys**: Enabled for automation
- **Max Keys per User**: 5
- **Key Expiration**: 90 days
- **Use Cases**: CI/CD pipelines, monitoring scripts

**Session Management:**

- **Session Provider**: Redis (ElastiCache)
- **Session Duration**: 24 hours
- **Cookie Security**: Secure, SameSite=Strict
- **Idle Timeout**: 2 hours

### 3.4.2 Network Security

**Security Group Configuration (Fargate):**

| Rule Type | Protocol | Port | Source/Destination | Description |
| --- | --- | --- | --- | --- |
| **Ingress Rules** |  |  |  |  |
| HTTPS | TCP | 443 | ALB Security Group | Dashboard access via ALB |
| Health Check | TCP | 3000 | ALB Security Group | ALB health checks |
| **Egress Rules** |  |  |  |  |
| TimeStream | TCP | 443 | VPC Endpoint | TimeStream API access |
| Redis | TCP | 6379 | ElastiCache SG | Session cache |
| PostgreSQL | TCP | 5432 | RDS Security Group | Grafana database |
| HTTPS | TCP | 443 | 0.0.0.0/0 | Plugin downloads |

**VPC Endpoints:**

- com.amazonaws.region.timestream.query
- com.amazonaws.region.timestream.write
- com.amazonaws.region.s3 (for backup/restore)

**WAF Rules (Application Load Balancer):**

- Rate limiting: 1000 requests/minute per IP
- Geo-blocking: Allow only from approved regions
- SQL injection protection: Enabled
- XSS protection: Enabled

---

## 4. Dashboard Design and Implementation

### 4.1 Dashboard Strategy

Our dashboard design follows a hierarchical approach, providing different levels of detail for various stakeholders:

1. **Executive Dashboard**: High-level KPIs and business metrics
2. **Operational Dashboard**: Real-time system health and performance
3. **Engineering Dashboard**: Detailed technical metrics and debugging tools
4. **Tenant Dashboard**: Per-tenant usage and performance metrics

### 4.2 Job Performance Dashboard

The Job Performance Dashboard provides comprehensive visibility into data processing pipeline efficiency:

```mermaid
graph TB

  subgraph "Application Layer"
    App1[IWE Handler A]
    App2[IWE Handler B]
    App3[IWE Handler C]
  end

  subgraph "Stats Client Layer"
    StatsClient[IWE Stats Client Python - Kotlin - TypeScript]
  end

  subgraph "Messaging Layer"
    Kafka[Kafka MSK]
  end

  subgraph "Consumption Layer"
    Consumers[Event Consumers]
  end

  subgraph "Export Layer"
    TSExport[TimeStream Exporter]
  end

  subgraph "Storage & Visualization"
    TimeStream[TimeStream]
    Grafana[Grafana Dashboards]
  end

  App1 --> StatsClient
  App2 --> StatsClient
  App3 --> StatsClient

  StatsClient --> Kafka
  Kafka --> Consumers
  Consumers --> TSExport
  TSExport --> TimeStream
  TimeStream --> Grafana

  style App1 fill:#e1f5fe,color:black
  style App2 fill:#e1f5fe,color:black
  style App3 fill:#e1f5fe,color:black
  style Grafana fill:#c8e6c9,color:black
```

---

The diagram illustrates the complete data flow architecture of our Integration Workflow Engine (IWE) monitoring system. Here's a breakdown of each component:

### Diagram Components:

- **Application Layer:** Shows three IWE Handler services (A, B, C) that generate the metrics and logs we want to monitor.
- **Stats Client Layer:** A multi-language client library (available in Python, Kotlin, and TypeScript) that standardizes how our applications collect and format metrics.
- **Messaging Layer:** Uses Amazon MSK (Managed Streaming for Kafka) to buffer and reliably transport the collected metrics.
- **Consumption Layer:** Event Consumers process the metrics from Kafka, performing any necessary transformations or aggregations.
- **Export Layer:** The TimeStream Exporter formats and writes the processed metrics to our TimeStream database.
- **Storage & Visualization:** Shows how metrics stored in TimeStream are visualized through our Grafana dashboards.

This architecture ensures that metrics flow reliably from our applications to our dashboards, with appropriate buffering, transformation, and storage along the way. The design prioritizes reliability and scalability by using managed services (MSK, TimeStream) and decoupling components via the Kafka messaging layer.

## 5. Dashboard Design and Implementation

### 5.1 Dashboard Strategy

Our dashboard design follows a hierarchical approach, providing different levels of detail for various stakeholders:

1. **Executive Dashboard**: High-level KPIs and business metrics
2. **Operational Dashboard**: Real-time system health and performance
3. **Engineering Dashboard**: Detailed technical metrics and debugging tools
4. **Tenant Dashboard**: Per-tenant usage and performance metrics

### 5.2 Job Performance Dashboard

The Job Performance Dashboard provides comprehensive visibility into data processing pipeline efficiency:

```json
{
  "dashboard": {
    "title": "IWE Job Performance Monitoring",
    "description": "Real-time monitoring of job processing pipeline performance",
    "tags": ["iwe", "jobs", "performance"],
    "timezone": "browser",
    "editable": true,
    "refresh": "30s",

    "templating": {
      "list": [
        {
          "name": "tenant_id",
          "label": "Tenant",
          "type": "query",
          "datasource": "AWS TimeStream",
          "query": "SELECT DISTINCT tenant_id FROM platform_metrics.platform_job_status WHERE time > ago(24h) ORDER BY tenant_id",
          "multi": true,
          "includeAll": true,
          "allValue": ".*"
        },
        {
          "name": "time_range",
          "label": "Time Range",
          "type": "interval",
          "options": [
            {"text": "Last 5 minutes", "value": "5m"},
            {"text": "Last 15 minutes", "value": "15m"},
            {"text": "Last 1 hour", "value": "1h"},
            {"text": "Last 6 hours", "value": "6h"},
            {"text": "Last 24 hours", "value": "24h"}
          ],
          "current": {
            "text": "Last 1 hour",
            "value": "1h"
          }
        }
      ]
    },

    "panels": [
      {
        "title": "Job Success Rate",
        "description": "Percentage of successfully completed jobs",
        "type": "stat",
        "gridPos": {"x": 0, "y": 0, "w": 6, "h": 4},
        "datasource": "AWS TimeStream",
        "targets": [
          {
            "query": "WITH job_stats AS (SELECT COUNT(CASE WHEN status = 'COMPLETED' THEN 1 END) as completed, COUNT(*) as total FROM platform_metrics.platform_job_status WHERE time > ago($time_range) AND tenant_id REGEXP '${tenant_id}') SELECT ROUND((completed * 100.0) / NULLIF(total, 0), 2) as success_rate FROM job_stats",
            "refId": "A"
          }
        ],
        "fieldConfig": {
          "defaults": {
            "unit": "percent",
            "decimals": 2,
            "thresholds": {
              "mode": "absolute",
              "steps": [
                {"color": "red", "value": null},
                {"color": "orange", "value": 95},
                {"color": "green", "value": 99}
              ]
            }
          }
        }
      },

      {
        "title": "Job Processing Throughput",
        "description": "Jobs processed per minute over time",
        "type": "timeseries",
        "gridPos": {"x": 6, "y": 0, "w": 12, "h": 8},
        "datasource": "AWS TimeStream",
        "targets": [
          {
            "query": "SELECT BIN(time, 1m) as time_bucket, COUNT(*) as jobs_per_minute, component FROM platform_metrics.platform_job_status WHERE time > ago($time_range) AND tenant_id REGEXP '${tenant_id}' GROUP BY BIN(time, 1m), component ORDER BY time_bucket",
            "refId": "A"
          }
        ],
        "fieldConfig": {
          "defaults": {
            "unit": "short",
            "custom": {
              "lineInterpolation": "smooth",
              "lineWidth": 2,
              "fillOpacity": 10,
              "gradientMode": "opacity",
              "spanNulls": false,
              "showPoints": "never",
              "pointSize": 5,
              "stacking": {
                "mode": "none",
                "group": "A"
              }
            }
          }
        }
      },

      {
        "title": "Processing Latency Distribution",
        "description": "Job processing time percentiles",
        "type": "bargauge",
        "gridPos": {"x": 18, "y": 0, "w": 6, "h": 8},
        "datasource": "AWS TimeStream",
        "targets": [
          {
            "query": "SELECT APPROX_PERCENTILE(duration_ms, 0.50) as p50, APPROX_PERCENTILE(duration_ms, 0.95) as p95, APPROX_PERCENTILE(duration_ms, 0.99) as p99 FROM platform_metrics.platform_job_status WHERE time > ago($time_range) AND status = 'COMPLETED' AND tenant_id REGEXP '${tenant_id}'",
            "refId": "A"
          }
        ],
        "options": {
          "orientation": "horizontal",
          "displayMode": "gradient",
          "showUnfilled": true
        },
        "fieldConfig": {
          "defaults": {
            "unit": "ms",
            "thresholds": {
              "mode": "absolute",
              "steps": [
                {"color": "green", "value": null},
                {"color": "yellow", "value": 5000},
                {"color": "red", "value": 10000}
              ]
            }
          }
        }
      },

      {
        "title": "Error Rate by Component",
        "description": "Percentage of failed jobs per component",
        "type": "piechart",
        "gridPos": {"x": 0, "y": 8, "w": 8, "h": 8},
        "datasource": "AWS TimeStream",
        "targets": [
          {
            "query": "SELECT component, COUNT(CASE WHEN status = 'FAILED' THEN 1 END) as failures FROM platform_metrics.platform_job_status WHERE time > ago($time_range) AND tenant_id REGEXP '${tenant_id}' GROUP BY component",
            "refId": "A"
          }
        ],
        "options": {
          "pieType": "donut",
          "tooltipDisplayMode": "single",
          "legendDisplayMode": "table",
          "legendPlacement": "right",
          "legendValues": ["value", "percent"]
        }
      },

      {
        "title": "Recent Failed Jobs",
        "description": "Details of recently failed jobs for investigation",
        "type": "table",
        "gridPos": {"x": 8, "y": 8, "w": 16, "h": 8},
        "datasource": "AWS TimeStream",
        "targets": [
          {
            "query": "SELECT time, job_id, tenant_id, component, error_message, retry_count FROM platform_metrics.platform_job_status WHERE time > ago($time_range) AND status = 'FAILED' AND tenant_id REGEXP '${tenant_id}' ORDER BY time DESC LIMIT 20",
            "refId": "A"
          }
        ],
        "options": {
          "showHeader": true,
          "sortBy": [
            {
              "displayName": "time",
              "desc": true
            }
          ]
        },
        "fieldConfig": {
          "overrides": [
            {
              "matcher": {"id": "byName", "options": "error_message"},
              "properties": [
                {
                  "id": "custom.width",
                  "value": 400
                }
              ]
            }
          ]
        }
      }
    ]
  }
}

```

### 5.3 System Health Dashboard

The System Health Dashboard monitors infrastructure and resource utilization (this might be duplicated as it is probably the case that ops/infra will provide this):

```yaml
# system-health-dashboard.yaml
# Configuration for infrastructure monitoring dashboard

dashboard:
  title: "IWE System Health Monitoring"
  uid: "iwe-system-health"

  panels:
    - kafka_consumer_lag:
        title: "Kafka Consumer Lag"
        type: "graph"
        description: "Monitor consumer lag to ensure timely processing"
        query: |
          SELECT
            BIN(time, 1m) as time_bucket,
            AVG(consumer_lag) as avg_lag,
            MAX(consumer_lag) as max_lag,
            consumer_group
          FROM platform_metrics.kafka_metrics
          WHERE time > ago(1h)
          GROUP BY BIN(time, 1m), consumer_group
          ORDER BY time_bucket

        thresholds:
          - value: 1000
            color: "yellow"
            label: "Warning"
          - value: 5000
            color: "red"
            label: "Critical"

    - resource_utilization:
        title: "Container Resource Utilization"
        type: "heatmap"
        description: "CPU and memory usage across IWE containers"
        query: |
          SELECT
            container_name,
            AVG(cpu_utilization) as cpu_percent,
            AVG(memory_utilization) as memory_percent
          FROM platform_metrics.container_metrics
          WHERE time > ago(15m)
          GROUP BY container_name

        color_scheme: "Oranges"
        data_format: "timeseries"

    - network_throughput:
        title: "Network I/O"
        type: "timeseries"
        description: "Network traffic in and out of IWE services"
        queries:
          - name: "Ingress"
            query: |
              SELECT
                BIN(time, 1m) as time_bucket,
                SUM(bytes_in) / 1024 / 1024 as mb_in
              FROM platform_metrics.network_metrics
              WHERE time > ago(1h)
              GROUP BY BIN(time, 1m)

          - name: "Egress"
            query: |
              SELECT
                BIN(time, 1m) as time_bucket,
                SUM(bytes_out) / 1024 / 1024 as mb_out
              FROM platform_metrics.network_metrics
              WHERE time > ago(1h)
              GROUP BY BIN(time, 1m)

        unit: "MBps"
        stack: false

    - database_performance:
        title: "TimeStream Query Performance"
        type: "stat"
        description: "Monitor database query performance"
        query: |
          SELECT
            AVG(query_duration_ms) as avg_duration,
            MAX(query_duration_ms) as max_duration,
            COUNT(*) as query_count
          FROM platform_metrics.timestream_metrics
          WHERE time > ago(5m)

        unit: "ms"
        sparkline: true

```

The plan would be for Ops/Infra to provide system-level dashboards; however, if they are unable to do so or lack the necessary bandwidth, it is likely critical for someone to figure this out and plan accordingly.

### 5.4 Alert Configuration

Proactive alerting ensures rapid response to issues:

```yaml
# alert-rules.yaml
# Comprehensive alert rules for IWE monitoring

groups:
  - name: job_performance_alerts
    interval: 30s
    rules:
      - alert: HighJobFailureRate
        expr: |
          (
            sum(rate(iwe_jobs_failed[5m])) /
            sum(rate(iwe_jobs_total[5m]))
          ) > 0.05
        for: 5m
        labels:
          severity: critical
          team: engineering
        annotations:
          summary: "High job failure rate detected"
          description: "Job failure rate is {{ $value | humanizePercentage }} over the last 5 minutes"
          runbook_url: "<https://wiki.company.com/runbooks/iwe-job-failures>"

      - alert: JobProcessingLatency
        expr: |
          histogram_quantile(0.99,
            rate(iwe_job_duration_seconds_bucket[5m])
          ) > 300
        for: 10m
        labels:
          severity: warning
          team: engineering
        annotations:
          summary: "High job processing latency"
          description: "P99 latency is {{ $value }}s, exceeding 5-minute threshold"

  - name: infrastructure_alerts
    interval: 30s
    rules:
      - alert: KafkaConsumerLag
        expr: |
          kafka_consumer_lag > 10000
        for: 5m
        labels:
          severity: warning
          team: engineering
        annotations:
          summary: "Kafka consumer lag is high"
          description: "Consumer group {{ $labels.consumer_group }} has lag of {{ $value }} messages"

      - alert: ContainerMemoryPressure
        expr: |
          (
            container_memory_usage_bytes /
            container_spec_memory_limit_bytes
          ) > 0.85
        for: 5m
        labels:
          severity: warning
          team: engineering
        annotations:
          summary: "Container memory usage is high"
          description: "Container {{ $labels.container }} is using {{ $value | humanizePercentage }} of memory limit"

      - alert: TimeStreamQueryTimeout
        expr: |
          rate(timestream_query_timeouts[5m]) > 0.1
        for: 5m
        labels:
          severity: critical
          team: engineering
        annotations:
          summary: "TimeStream queries are timing out"
          description: "{{ $value }} queries per second are timing out"

```

While we wait for Splunk, alerts will need to be configured in Grafana or AWS CloudWatch and are out of scope for first phase which is really about defining dashboards from Grafana to Timestream.

---

### 7.1.2 Network Architecture

### Network Requirements

### Load Balancing

| Type | Application Load Balancer |
| --- | --- |
| SSL Termination | Yes |
| Health Check Path | /api/health |
| Health Check Interval | 30 seconds |
| Health Check Timeout | 5 seconds |

### Security Groups - Grafana

**Ingress Rules:**

- Port 443 from Corporate VPN
- Port 3000 from Fargate Cluster

**Egress Rules:**

- Port 443 to TimeStream Endpoints
- Port 6379 to Redis Cache

### VPC Endpoints

- com.amazonaws.region.timestream.query
- com.amazonaws.region.timestream.write
- com.amazonaws.region.monitoring

## 8. Implementation Timeline and Resources

### 8.1 Project Phases

### Phase 1: Foundation (September 2-15, 2025)

**Objective**: Establish basic monitoring infrastructure

**Activities**:

- Deploy Grafana in development environment
- Configure TimeStream data sources
- Set up basic authentication
- Create proof-of-concept dashboard

**Resources Required**:

- 1 DevOps Engineer Role (100%)
- 1 Platform Engineer (50%)
- AWS Credits: $500

**Deliverables**:

- Running Grafana instance
- Connected TimeStream data source
- Basic job status dashboard

### Phase 2: Dashboard Development (September 16 - October 6, 2025)

**Objective**: Create comprehensive monitoring dashboards

**Activities**:

- Develop job performance dashboards
- Create system health dashboards
- Implement tenant-specific views
- Configure alert rules

**Resources Required**:

- 1 Platform Engineer (100%)
- 1 Data Analyst (50%)
- 1 UI/UX Designer (25%)

**Deliverables**:

- 5-10 production-ready dashboards
- Alert rule configuration
- Dashboard documentation

### 8.2 Resource Requirements

### 8.2.1 Team Composition

| Role | Allocation | Duration | Responsibilities |
| --- | --- | --- | --- |
| Project Lead | 50% | 10 weeks | Overall coordination and stakeholder management |
| DevOps Engineer | 100% | 6 weeks | Infrastructure setup and deployment |
| Platform Engineers (2) | 100% | 8 weeks | Implementation and integration |
| SRE | 50% | 4 weeks | Operational procedures and monitoring |
| Data Analyst | 50% | 3 weeks | Dashboard design and query optimization |
| Technical Writer | 50% | 2 weeks | Documentation and training materials |

### 8.3 Success Metrics

### 8.3.1 Technical Success Criteria

1. **Performance Metrics**
    - Dashboard load time < 3 seconds
    - Query response time p95 < 5 seconds
    - System availability > 99.9%
2. **Coverage Metrics**
    - 100% of critical services monitored
    - 100% of key business metrics tracked
    - 95% of alerts actionable
3. **Operational Metrics**
    - Mean time to detect (MTTD) < 5 minutes
    - Mean time to resolve (MTTR) < 30 minutes
    - False positive rate < 5%

### 8.3.2 Business Success Criteria

1. **Cost Efficiency**
    - 30% reduction in incident investigation time
    - 50% reduction in unplanned downtime
    - ROI positive within 6 months
2. **User Adoption**
    - 95% of platform team using dashboards daily
    - 80% user satisfaction score
    - < 2 hours training per user
3. **Compliance**
    - 100% audit trail coverage
    - Automated compliance reporting
    - Zero security violations

### 8.4 Risk Management

### 8.4.1 Risk Matrix

| Risk | Probability | Impact | Mitigation Strategy |
| --- | --- | --- | --- |
| TimeStream cost overrun | Medium | High | Implement query optimization and caching |
| Delayed Splunk migration | High | Medium | Ensure Grafana solution is production-ready |
| Performance issues at scale | Medium | High | Load testing and capacity planning |
| Team skill gaps | Medium | Medium | Comprehensive training program |
| Integration complexity | Low | High | Phased rollout with extensive testing |

### 8.4.2 Contingency Plans

1. **Cost Overrun**: Implement aggressive data retention policies and query optimization
2. **Performance Issues**: Scale infrastructure horizontally, implement caching layer
3. **Integration Failures**: Maintain parallel monitoring systems during transition
4. **Resource Constraints**: Prioritize critical dashboards and defer nice-to-have features

---

## Conclusion

This comprehensive monitoring and observability strategy provides a clear path forward for the Integration Workflow Engine. By implementing Grafana as our interim solution while preparing for Splunk, we achieve immediate visibility into our systems while maintaining flexibility for future evolution.

The use of OpenTelemetry as our instrumentation framework ensures that our telemetry collection remains vendor-neutral and future-proof. This approach minimizes technical debt and enables a smooth transition to Splunk when the time is right.

Key benefits of this strategy include:

1. **Immediate Value**: Grafana deployment provides instant visibility
2. **Future Flexibility**: OpenTelemetry enables seamless platform migration
3. **Cost Optimization**: Phased approach defers major licensing costs
4. **Risk Mitigation**: Parallel systems during transition ensure continuity
5. **Team Enablement**: Gradual learning curve and comprehensive training

By following this strategy, we transform our monitoring capabilities from reactive to proactive, enabling the engineering team to maintain high system reliability while supporting business growth.

---

**Document Information**

- Version: 2.0
- Last Updated: 2025-08-26
- Owner: Engineering Team
- Review Cycle: Quarterly
- Next Review: 2025-11-26