# Architecture Documentation

**GenAI-Powered Self-Healing Data Pipeline Framework**
**Version:** 1.0
**Author:** Data Platform Architecture Team
**Last Updated:** 2026-03-12

---

## 1. Design Philosophy

This system is built on three architectural principles:

1. **Metadata as the control plane** — Pipeline logic is data (JSON/XML), not compiled code. This enables runtime modification without redeployment.
2. **Closed-loop autonomy** — Detection, diagnosis, remediation, and verification form a continuous feedback loop.
3. **Graceful degradation** — Every component has a fallback. LLM unavailable? Rule-based engine. Low confidence? Human escalation. Unknown failure? Quarantine and alert.

---

## 2. System Architecture

### 2.1 Layered Architecture

```mermaid
flowchart TB
    subgraph PRESENTATION["Presentation Layer"]
        CLI["CLI Interface<br/>(demo.py)"]
        API_OUT["REST API<br/>(Hop Server)"]
        LOGS_OUT["Audit Dashboard<br/>(JSON-Lines → BI Tool)"]
    end

    subgraph ORCHESTRATION["Orchestration Layer"]
        DEMO["Demo Orchestrator<br/>(demo.py)"]
        WF["HOP Workflow Engine<br/>(Error Routing)"]
    end

    subgraph INTELLIGENCE["Intelligence Layer"]
        AGENT["HOPHealingAgent<br/>(ai_agent.py)"]
        LLM_CLIENT["LLM Client<br/>(OpenAI SDK)"]
        FALLBACK["Rule-Based<br/>Fallback Engine"]
        VALIDATOR["Response<br/>Schema Validator"]
    end

    subgraph EXECUTION["Execution Layer"]
        HOP_PL["HOP Pipeline Engine<br/>(Parallel Transforms)"]
        META_INJ["ETL Metadata<br/>Injection"]
        HEALER["Data Healer<br/>(Transform Application)"]
    end

    subgraph DATA["Data Layer"]
        SRC[("Source Data")]
        DIAG[("Diagnostic<br/>Packets")]
        AUDIT[("Audit Logs")]
        OUTPUT[("Healed<br/>Output")]
    end

    CLI --> DEMO
    DEMO --> WF
    WF -->|"failure hop"| AGENT
    AGENT --> LLM_CLIENT
    AGENT -.->|"fallback"| FALLBACK
    LLM_CLIENT --> VALIDATOR
    FALLBACK --> VALIDATOR
    VALIDATOR --> AGENT
    AGENT -->|"MODIFY_PIPELINE"| META_INJ
    META_INJ --> HOP_PL
    HOP_PL --> HEALER
    SRC --> HOP_PL
    WF --> DIAG
    AGENT --> AUDIT
    HEALER --> OUTPUT
    AUDIT --> LOGS_OUT

    style PRESENTATION fill:#e8f4f8,stroke:#2c3e50
    style ORCHESTRATION fill:#fdf2e9,stroke:#d35400
    style INTELLIGENCE fill:#eafaf1,stroke:#27ae60
    style EXECUTION fill:#fdedec,stroke:#c0392b
    style DATA fill:#f4ecf7,stroke:#8e44ad
```

### 2.2 Data Flow Architecture

```mermaid
flowchart LR
    subgraph INGEST["Ingestion"]
        RAW["Raw Data<br/>(CSV/JSON/API)"]
    end

    subgraph PROCESS["Processing"]
        PIPELINE["HOP Pipeline<br/>(Transform Chain)"]
    end

    subgraph DETECT["Detection"]
        ERR{"Error?"}
        PASS["Pass-Through"]
        FAIL["Failure Captured"]
    end

    subgraph DIAGNOSE["Diagnosis"]
        PKT["Diagnostic Packet"]
        GPT["GPT-4 Analysis"]
    end

    subgraph ACT["Action"]
        MOD["Modify Pipeline"]
        QUAR["Quarantine"]
        RETRY["Retry"]
        ALERT["Alert Human"]
    end

    subgraph VERIFY["Verification"]
        RERUN["Re-execute Pipeline"]
        CHECK{"Success?"}
        OK(["✅ Resolved"])
        ESC(["⚠️ Escalate"])
    end

    RAW --> PIPELINE --> ERR
    ERR -->|"No"| PASS
    ERR -->|"Yes"| FAIL --> PKT --> GPT
    GPT --> MOD & QUAR & RETRY & ALERT
    MOD --> RERUN --> CHECK
    RETRY --> RERUN
    CHECK -->|"Yes"| OK
    CHECK -->|"No"| ESC

    style INGEST fill:#dfe6e9
    style DETECT fill:#ffeaa7
    style DIAGNOSE fill:#55efc4
    style ACT fill:#fab1a0
    style VERIFY fill:#81ecec
```

---

## 3. Component Specifications

### 3.1 GenAI Healing Agent

**File:** `ai_agent.py`
**Class:** `HOPHealingAgent`

```mermaid
classDiagram
    class HOPHealingAgent {
        -system_prompt: str
        +__init__()
        +analyze_failure(diagnostic_packet: Dict) Dict
        +process_healing_request(diagnostic_packet: Dict) Dict
        -_call_gpt4(prompt: str) str
        -_parse_response(raw: str) Dict
        -_fallback_analysis(packet: Dict) Dict
        -_validate_response(diagnosis: Dict) bool
        -_write_audit_log(entry: Dict) void
    }

    class DiagnosticPacket {
        +failure_context: FailureContext
        +error_log: str
        +pipeline_metadata: PipelineMetadata
        +sample_failed_data: str
    }

    class FailureContext {
        +pipeline_name: str
        +failed_transform: str
        +timestamp: str
        +logChannelId: str
    }

    class HealingRecommendation {
        +root_cause: str
        +action: ActionType
        +confidence: float
        +remediation: Dict
        +agent_info: AgentInfo
    }

    class ActionType {
        <<enumeration>>
        MODIFY_PIPELINE
        QUARANTINE
        RETRY_WITH_BACKOFF
        ALERT_HUMAN
    }

    HOPHealingAgent --> DiagnosticPacket : receives
    HOPHealingAgent --> HealingRecommendation : produces
    DiagnosticPacket --> FailureContext : contains
    HealingRecommendation --> ActionType : classifies
```

### 3.2 LLM Integration Design

**Why GPT-4-Turbo?**
- Structured JSON output capability
- Large context window (128K tokens) for verbose error logs
- Strong reasoning for novel failure patterns
- Low temperature (0.1) provides deterministic outputs

**Prompt Engineering Strategy:**

```mermaid
flowchart TB
    subgraph SYSTEM["System Prompt"]
        ROLE["Role: Apache HOP pipeline diagnostics expert"]
        EXPERTISE["Expertise: Schema drift, data quality, ETL"]
        FORMAT["Output: Strict JSON schema"]
        ACTS["Actions: MODIFY | QUARANTINE | RETRY | ALERT"]
    end

    subgraph USER["User Prompt (per request)"]
        FC["Failure Context<br/>(pipeline, transform, time)"]
        EL["Error Log<br/>(raw error message)"]
        ES["Expected Schema<br/>(field to type mapping)"]
        SD["Sample Failed Data<br/>(actual failing records)"]
    end

    subgraph RESPONSE["Response Contract"]
        JSON["root_cause: string<br/>action: ActionType<br/>confidence: 0.0-1.0<br/>remediation: object"]
    end

    SYSTEM --> USER --> RESPONSE

    style SYSTEM fill:#d5f5e3,stroke:#27ae60
    style USER fill:#d6eaf8,stroke:#2980b9
    style RESPONSE fill:#fdebd0,stroke:#e67e22
```

### 3.3 Fallback Strategy

```mermaid
flowchart TD
    REQ["Diagnostic Request"] --> TRY_LLM["Call GPT-4-Turbo"]

    TRY_LLM -->|"Success"| PARSE["Parse JSON Response"]
    TRY_LLM -->|"API Error / Timeout"| FALLBACK["Rule-Based Engine"]

    PARSE -->|"Valid JSON"| VALIDATE["Validate Schema"]
    PARSE -->|"Invalid JSON"| FALLBACK

    VALIDATE -->|"All fields present"| RETURN["Return Recommendation"]
    VALIDATE -->|"Missing fields"| FALLBACK

    FALLBACK --> PATTERN{"Match Error Pattern?"}
    PATTERN -->|"Currency symbols"| FIX_SCHEMA["MODIFY_PIPELINE<br/>confidence: 0.85"]
    PATTERN -->|"No match"| ESCALATE["ALERT_HUMAN<br/>confidence: 0.10"]

    FIX_SCHEMA --> RETURN
    ESCALATE --> RETURN

    style TRY_LLM fill:#27ae60,color:#fff
    style FALLBACK fill:#e67e22,color:#fff
    style ESCALATE fill:#c0392b,color:#fff
```

---

## 4. Deployment Architecture

### 4.1 Local Development

```mermaid
flowchart TB
    subgraph DEV["Developer Machine"]
        subgraph PY["Python 3.10+ (.venv)"]
            AGENT["ai_agent.py"]
            DEMO["demo.py"]
        end
        subgraph JAVA["Java 17 (JAVA_HOME)"]
            HOP["Apache HOP 2.x"]
        end
        ENV[".env (API keys)"]
        LOGS["logs/ (audit trail)"]
    end

    DEMO --> AGENT
    AGENT --> HOP
    AGENT --> LOGS
    AGENT --> ENV

    style DEV fill:#f8f9fa,stroke:#333
    style PY fill:#d6eaf8,stroke:#2980b9
    style JAVA fill:#fdebd0,stroke:#e67e22
```

### 4.2 Production Deployment (Target State)

```mermaid
flowchart TB
    subgraph VPC["Production VPC"]
        subgraph COMPUTE["Compute"]
            K8S["Kubernetes Cluster"]
            AGENT_POD["Agent Pod<br/>(ai_agent.py)"]
            HOP_POD["HOP Server Pod<br/>(hop-server.sh)"]
        end

        subgraph STORAGE["Storage"]
            S3["Object Store<br/>(Pipeline Metadata)"]
            PG["PostgreSQL<br/>(Audit Logs)"]
            REDIS["Redis<br/>(Agent State Cache)"]
        end

        subgraph MONITOR["Monitoring"]
            PROM["Prometheus<br/>(Metrics)"]
            GRAF["Grafana<br/>(Dashboards)"]
            PD["PagerDuty<br/>(Alerting)"]
        end
    end

    subgraph EXTERNAL["External Services"]
        OPENAI["OpenAI API<br/>(GPT-4-Turbo)"]
        VAULT["HashiCorp Vault<br/>(Secrets)"]
    end

    K8S --> AGENT_POD & HOP_POD
    AGENT_POD --> OPENAI
    AGENT_POD --> PG
    AGENT_POD --> REDIS
    HOP_POD --> S3
    AGENT_POD --> PROM
    HOP_POD --> PROM
    PROM --> GRAF
    PROM --> PD
    VAULT --> AGENT_POD
    VAULT --> HOP_POD

    style VPC fill:#f0f0f0,stroke:#333
    style EXTERNAL fill:#fff3e6,stroke:#e67e22
```

---

## 5. Security Architecture

### 5.1 Data Classification

| Data Type | Classification | Handling |
|-----------|---------------|----------|
| API Keys | Secret | `.env` file, never in git |
| Error Logs | Internal | May contain PII — sanitize before LLM |
| Diagnostic Packets | Internal | Contains sample data — treat as sensitive |
| Healing Recommendations | Internal | Audit trail — immutable |
| Pipeline Metadata | Internal | Version controlled |

### 5.2 Trust Boundaries

```mermaid
flowchart TB
    subgraph INTERNAL["Trust Boundary: Internal System"]
        HOP["HOP Engine<br/>(trusted)"]
        AGENT["Healing Agent<br/>(trusted, audited)"]
        HOP --> AGENT
    end

    subgraph EXTERNAL["Trust Boundary: External API"]
        OPENAI["OpenAI API<br/>(untrusted output)<br/>All responses validated"]
    end

    AGENT -->|"API call"| OPENAI
    OPENAI -->|"response"| AGENT

    style INTERNAL fill:#eafaf1,stroke:#27ae60,stroke-width:3px
    style EXTERNAL fill:#fdedec,stroke:#e74c3c,stroke-width:3px,stroke-dasharray: 5 5
```

**Key Principle:** LLM output is always treated as untrusted. Every response is:
1. Parsed as JSON (reject if malformed)
2. Validated against required field schema
3. Confidence-gated before any autonomous action
4. Logged for audit before execution

---

## 6. Performance Characteristics

| Operation | Latency (P50) | Latency (P95) | Throughput |
|-----------|--------------|--------------|------------|
| Diagnostic packet assembly | 10ms | 50ms | N/A |
| GPT-4-Turbo analysis | 1.5s | 3.0s | ~20 req/min |
| Rule-based fallback | 1ms | 5ms | ~1000 req/s |
| Pipeline metadata injection | 100ms | 500ms | N/A |
| Healed pipeline execution | 2s | 10s | Depends on data volume |
| Audit log write | 1ms | 10ms | N/A |
| **End-to-end healing** | **4s** | **15s** | N/A |

---

## 7. Future Architecture Considerations

### Multi-Model Strategy
- Add Claude and local Ollama models as fallback tiers
- Implement model routing based on failure type complexity
- A/B test models on historical failure data

### Real-Time Streaming
- Replace batch healing with streaming detection via Kafka consumers
- Sub-second failure detection with Apache Flink integration

### Feedback Loop
- Capture human corrections to agent recommendations
- Fine-tune prompts based on correction patterns
- Build failure-type-specific few-shot example libraries

### Distributed Tracing
- Correlate healing events across pipeline DAGs using `logChannelId`
- Implement OpenTelemetry spans for end-to-end visibility

---

*This document is maintained alongside the codebase and should be updated with every architectural change.*
