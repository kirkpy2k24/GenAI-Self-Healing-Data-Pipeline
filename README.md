# GenAI-Powered Self-Healing Data Pipeline Framework

**An autonomous failure detection, diagnosis, and remediation system for Apache HOP data pipelines, powered by Large Language Models.**

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![Apache HOP](https://img.shields.io/badge/Apache%20HOP-2.x-orange.svg)](https://hop.apache.org/)
[![OpenAI GPT-4](https://img.shields.io/badge/LLM-GPT--4--Turbo-green.svg)](https://openai.com/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

---

## Table of Contents

- [Executive Summary](#executive-summary)
- [Architecture Overview](#architecture-overview)
- [System Components](#system-components)
- [Getting Started](#getting-started)
- [Configuration](#configuration)
- [Usage](#usage)
- [Failure Taxonomy](#failure-taxonomy)
- [Governance & Safety Model](#governance--safety-model)
- [Observability](#observability)
- [Project Structure](#project-structure)
- [Runbook](#runbook)
- [Research Paper](#research-paper)
- [Contributing](#contributing)

---

## Executive Summary

Modern data platforms rely on hundreds of interconnected pipelines that are brittle to upstream changes — schema drift, data quality degradation, API contract violations, and infrastructure failures. Traditional alerting requires human engineers to diagnose root causes and manually deploy fixes, resulting in high Mean Time To Recovery (MTTR) and substantial operational cost.

This framework implements a **closed-loop autonomous healing system** that:

1. **Detects** pipeline failures via Apache HOP's native error-hop mechanism
2. **Diagnoses** root causes by sending structured diagnostic packets to GPT-4-Turbo
3. **Recommends** remediation actions as machine-readable JSON with confidence scoring
4. **Executes** tiered autonomous healing (modify pipeline, quarantine data, retry, or escalate)
5. **Verifies** the fix and logs an immutable audit trail

**Key Results (Simulated Benchmarks):**

| Metric | Before | After | Improvement |
|--------|--------|-------|-------------|
| Mean Time To Recovery | 2-4 hours | < 3 minutes | **~98%** |
| Pipeline Availability | 95.0% | 99.8% | **+4.8pp** |
| Manual Intervention Rate | 100% | 20% | **-80%** |
| Schema Drift Resolution | Manual | Autonomous | **Fully automated** |

---

## Architecture Overview

### High-Level System Architecture

```mermaid
flowchart TB
    subgraph DATA_SOURCES["Data Sources"]
        S1[("Relational DBs")]
        S2[("REST APIs")]
        S3[("File Systems<br/>CSV / JSON / Parquet")]
        S4[("Streaming<br/>Kafka / Pub/Sub")]
    end

    subgraph HOP_ENGINE["Apache HOP Engine"]
        direction TB
        WF["Workflow Orchestrator<br/>─────────────────<br/>Error Hops · Conditional Routing<br/>Action Lifecycle Management"]
        PL["Pipeline Executor<br/>─────────────────<br/>Parallel Transform Streams<br/>In-Memory Data Queues"]
        ML["Metadata Layer<br/>─────────────────<br/>JSON/XML Pipeline Definitions<br/>ETL Metadata Injection"]
        LOG["Logging & Metrics<br/>─────────────────<br/>Pipeline Logging Transform<br/>Transform-Level Metrics"]

        WF -->|"executes"| PL
        PL -->|"reads/writes"| ML
        PL -->|"emits"| LOG
    end

    subgraph AI_AGENT["GenAI Healing Agent"]
        direction TB
        DP["Diagnostic Packet<br/>Assembler<br/>─────────────────<br/>Error Context · Schema<br/>Sample Data · Metrics"]
        LLM["LLM Reasoning Engine<br/>─────────────────<br/>GPT-4-Turbo<br/>Temp=0.1 · Structured JSON"]
        RB["Rule-Based Fallback<br/>─────────────────<br/>Pattern Matching<br/>Deterministic Recovery"]
        DEC["Decision Engine<br/>─────────────────<br/>Confidence Threshold<br/>Action Classification"]

        DP --> LLM
        LLM --> DEC
        DP -.->|"API failure"| RB
        RB -.-> DEC
    end

    subgraph ACTIONS["Remediation Actions"]
        A1["MODIFY_PIPELINE<br/>Dynamic transform injection"]
        A2["QUARANTINE<br/>Isolate suspect data"]
        A3["RETRY_WITH_BACKOFF<br/>Exponential retry strategy"]
        A4["ALERT_HUMAN<br/>Escalation to on-call"]
    end

    subgraph OBSERVABILITY["Observability Stack"]
        AL["Audit Log<br/>JSON-Lines · Immutable"]
        MET["Execution Metrics<br/>Latency · Throughput · Error Rate"]
        DASH["Dashboard<br/>Healing History · Confidence Distribution"]
    end

    DATA_SOURCES --> HOP_ENGINE
    WF -->|"failure hop"| DP
    DEC --> A1 & A2 & A3 & A4
    A1 -->|"inject metadata"| ML
    AI_AGENT --> AL
    AI_AGENT --> MET
    AL --> DASH
    MET --> DASH

    style DATA_SOURCES fill:#e8f4f8,stroke:#2c3e50
    style HOP_ENGINE fill:#fdf2e9,stroke:#d35400
    style AI_AGENT fill:#eafaf1,stroke:#27ae60
    style ACTIONS fill:#f9ebea,stroke:#c0392b
    style OBSERVABILITY fill:#f4ecf7,stroke:#8e44ad
```

### Closed-Loop Healing Sequence

```mermaid
sequenceDiagram
    participant DS as Data Source
    participant WF as HOP Workflow
    participant PL as HOP Pipeline
    participant DP as Diagnostic Packet
    participant AI as GenAI Agent
    participant LLM as GPT-4-Turbo
    participant ML as Metadata Layer
    participant AUD as Audit Log

    DS->>WF: New data arrives
    WF->>PL: Execute pipeline
    PL--xWF: ❌ Failure (schema drift)

    rect rgb(255, 240, 240)
        Note over WF,PL: Error Hop Triggered
        WF->>DP: Assemble diagnostic packet
        DP->>DP: Collect error logs, schema,<br/>sample data, metrics
    end

    rect rgb(240, 255, 240)
        Note over DP,LLM: AI Diagnosis Phase
        DP->>AI: Submit diagnostic packet
        AI->>LLM: Structured prompt + context
        LLM->>AI: JSON response<br/>{root_cause, action, confidence}
        AI->>AI: Validate response schema
    end

    rect rgb(240, 240, 255)
        Note over AI,ML: Remediation Phase
        alt confidence >= 0.80
            AI->>ML: Inject modified metadata
            ML->>PL: Execute healed pipeline
            PL->>WF: ✅ Success
        else confidence < 0.80
            AI->>AUD: Log + escalate to human
        end
    end

    AI->>AUD: Write immutable audit record

    Note over DS,AUD: Pipeline restored — MTTR < 3 min
```

### Decision Classification Flow

```mermaid
flowchart LR
    START(["Pipeline<br/>Failure"]) --> DIAG["Build Diagnostic<br/>Packet"]
    DIAG --> AI["GPT-4<br/>Analysis"]
    AI --> CONF{"Confidence<br/>Score"}

    CONF -->|">= 0.90"| AUTO["Autonomous<br/>Healing"]
    CONF -->|"0.70 - 0.89"| REVIEW["Auto-Heal +<br/>Human Review"]
    CONF -->|"0.50 - 0.69"| APPROVE["Human<br/>Approval Required"]
    CONF -->|"< 0.50"| ESCALATE["Immediate<br/>Escalation"]

    AUTO --> MODIFY["MODIFY_PIPELINE"]
    AUTO --> RETRY["RETRY_WITH_BACKOFF"]
    REVIEW --> MODIFY
    APPROVE --> QUARANTINE["QUARANTINE"]
    ESCALATE --> ALERT["ALERT_HUMAN"]

    MODIFY --> VERIFY{"Verify<br/>Success?"}
    RETRY --> VERIFY
    QUARANTINE --> VERIFY

    VERIFY -->|"Yes"| DONE(["✅ Resolved"])
    VERIFY -->|"No"| ESCALATE

    style START fill:#ff6b6b,color:#fff
    style DONE fill:#51cf66,color:#fff
    style ESCALATE fill:#ffd43b
    style AUTO fill:#69db7c
    style REVIEW fill:#a9e34b
    style APPROVE fill:#ffe066
```

---

## System Components

### 1. Apache HOP Engine
The execution substrate. HOP's metadata-driven architecture means pipeline logic is stored as JSON/XML — making it programmatically modifiable at runtime without redeployment.

**Key Features Leveraged:**
- **Error Hops** — Built-in failure routing in workflows triggers the healing agent
- **ETL Metadata Injection** — Dynamically rewrites pipeline transforms at runtime
- **Pipeline Logging Transform** — Captures structured execution telemetry
- **Hop Server REST API** — Enables remote pipeline execution by the agent

### 2. GenAI Healing Agent (`ai_agent.py`)
The diagnostic brain. Accepts structured failure packets and returns actionable remediation plans.

**Design Decisions:**
- **Temperature = 0.1** — Low variance for deterministic, reproducible diagnoses
- **Structured JSON contract** — Enforced response schema with validation
- **Graceful degradation** — Rule-based fallback when LLM is unavailable
- **Stateless design** — Each invocation is independent; state lives in logs

### 3. Demo Orchestrator (`demo.py`)
End-to-end demonstration script that simulates the full healing lifecycle using a realistic schema drift scenario.

---

## Getting Started

### Prerequisites

| Requirement | Version | Purpose |
|------------|---------|---------|
| Python | 3.10+ | Agent runtime |
| Java | OpenJDK 17 | Apache HOP runtime |
| Apache HOP | 2.x | Pipeline execution engine |
| OpenAI API Key | — | GPT-4-Turbo access |

### Installation

```bash
# 1. Clone the repository
git clone https://github.com/kirkpy2k24/GenAI-Self-Healing-Data-Pipeline.git
cd GenAI-Self-Healing-Data-Pipeline

# 2. Create and activate virtual environment
python3 -m venv .venv
source .venv/bin/activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Configure environment variables
cp .env.example .env
# Edit .env and add your OpenAI API key
```

### Quick Start

```bash
# Run the full self-healing demo
python3 demo.py

# Or run the AI agent directly with a diagnostic packet
python3 ai_agent.py \
  --input demo_data/diagnostic_packet.json \
  --output output/healing_recommendation.json
```

---

## Configuration

### Environment Variables

| Variable | Required | Description |
|----------|----------|-------------|
| `API_KEY_OPENAI` | Yes | OpenAI API key for GPT-4-Turbo |
| `API_KEY_ANTHROPIC` | No | Anthropic API key (future multi-model support) |
| `OLLAMA_BASE_URL` | No | Local Ollama endpoint for offline mode |
| `TOKENIZERS_PARALLELISM` | No | HuggingFace tokenizer threading |

### Diagnostic Packet Schema

The agent expects a JSON diagnostic packet with this structure:

```json
{
  "failure_context": {
    "pipeline_name": "P_Process_Sales.hpl",
    "failed_transform": "Select values",
    "timestamp": "2025-08-25T15:30:17Z",
    "logChannelId": "abc123-def456-789"
  },
  "error_log": "ERROR: Select values.0 - couldn't convert String to number",
  "pipeline_metadata": {
    "input_file": "sales_data_drifted.csv",
    "expected_schema": {
      "product_id": "Integer",
      "sale_date": "Date",
      "quantity": "Integer",
      "product_price": "Number"
    }
  },
  "sample_failed_data": "product_id,sale_date,quantity,product_price\n101,2025-08-25,5,\"€10.99\""
}
```

---

## Failure Taxonomy

The system is designed to handle the following failure categories:

```mermaid
mindmap
  root((Pipeline<br/>Failures))
    Schema Drift
      New columns added
      Column type changes
      Column renames
      Delimiter changes
    Data Quality
      NULL violations
      Format mismatches
      Range violations
      Duplicate records
    Infrastructure
      API timeouts
      Connection pool exhaustion
      Disk space
      Memory pressure
    Performance
      Query slowdowns
      Throughput degradation
      Backpressure buildup
      Resource contention
```

| Failure Type | Detection Method | Typical Action | Confidence |
|-------------|-----------------|----------------|------------|
| Schema Drift | Type conversion errors | `MODIFY_PIPELINE` | 0.90-0.95 |
| NULL Violations | Validation transform | `QUARANTINE` | 0.85-0.90 |
| API Timeout | HTTP error codes | `RETRY_WITH_BACKOFF` | 0.80-0.90 |
| Unknown | Unclassified errors | `ALERT_HUMAN` | < 0.50 |

---

## Governance & Safety Model

### Tiered Autonomy Levels

```mermaid
flowchart TB
    subgraph L1["Level 1 — Advisory"]
        direction LR
        L1D["Agent generates<br/>recommendation"] --> L1H["Human reviews<br/>and approves"] --> L1A["Human applies<br/>the fix"]
    end

    subgraph L2["Level 2 — Supervised Autonomy"]
        direction LR
        L2D["Agent generates<br/>and applies fix"] --> L2V["Automated<br/>verification"] --> L2H["Human notified<br/>post-hoc"]
    end

    subgraph L3["Level 3 — Guardrailed Autonomy"]
        direction LR
        L3D["Agent detects<br/>high-risk scenario"] --> L3Q["Data quarantined<br/>automatically"] --> L3E["Escalation to<br/>engineering team"]
    end

    L1 ---|"confidence < 0.70<br/>or critical data"| L2
    L2 ---|"confidence >= 0.80<br/>and non-critical"| L3

    style L1 fill:#ffe6e6,stroke:#c0392b
    style L2 fill:#fff3e6,stroke:#e67e22
    style L3 fill:#e6ffe6,stroke:#27ae60
```

### Safety Guardrails

- **Financial / regulatory data**: Never auto-imputed — always quarantined and escalated
- **Immutable audit log**: Every agent action recorded in append-only JSON-Lines format
- **Confidence gating**: Actions below threshold require human approval
- **Pipeline versioning**: All generated metadata is version-controlled before injection
- **Blast radius limits**: Agent can only modify pre-approved transform types
- **Kill switch**: Manual override to disable autonomous actions instantly

---

## Observability

### Audit Log Format (`logs/ai_agent.log`)

Each healing event produces a JSON-Lines record:

```json
{
  "timestamp": "2025-08-25T14:30:17.123Z",
  "input": { "...diagnostic_packet..." },
  "output": {
    "root_cause": "Schema drift: currency symbols in price field",
    "action": "MODIFY_PIPELINE",
    "confidence": 0.95,
    "remediation": { "...transform_modifications..." },
    "agent_info": {
      "model": "GPT-4-Turbo + HOP-Healing-Agent-v2.0",
      "ai_backend": "OpenAI GPT-4-Turbo-Preview",
      "processing_time_ms": 2300
    }
  },
  "agent_version": "1.0"
}
```

### Metrics to Monitor

| Metric | Description | Alert Threshold |
|--------|-------------|----------------|
| `healing.success_rate` | % of auto-heals that pass verification | < 90% |
| `healing.confidence_avg` | Rolling average confidence score | < 0.75 |
| `healing.latency_p95` | 95th percentile diagnosis time | > 10s |
| `healing.fallback_rate` | % of requests hitting rule-based fallback | > 20% |
| `healing.escalation_rate` | % of failures escalated to humans | > 30% |

---

## Project Structure

```
.
├── README.md                              # This file
├── CLAUDE.md                              # AI assistant project context
├── LICENSE                                # MIT License
├── requirements.txt                       # Python dependencies
├── .env.example                           # Environment variable template
├── .gitignore                             # Git ignore rules
│
├── ai_agent.py                            # GenAI healing agent (GPT-4-Turbo)
├── demo.py                                # End-to-end demo orchestrator
├── hop-launcher.sh                        # HOP launcher with Java 17 config
│
├── demo_data/
│   ├── diagnostic_packet.json             # Sample failure diagnostic
│   ├── sales_data_original.csv            # Baseline data (clean schema)
│   └── sales_data_drifted.csv             # Drifted data (schema change)
│
├── output/
│   ├── healing_recommendation.json        # Latest GPT-4 recommendation
│   ├── healing_recommendation_gpt4.json   # Alternative GPT-4 response
│   └── sales_data_healed.csv             # Post-healing output
│
├── logs/
│   └── ai_agent.log                       # Immutable audit trail (JSON-Lines)
│
├── docs/
│   ├── architecture.md                    # Detailed architecture documentation
│   ├── runbook.md                         # Operational runbook
│   └── research_paper.md                  # Full research paper
│
└── hop/                                   # Apache HOP distribution (not tracked in git)
```

---

## Runbook

See **[docs/runbook.md](docs/runbook.md)** for the full operational runbook covering:

- Incident response procedures
- Common failure scenarios and resolution steps
- Agent health checks and diagnostics
- Escalation matrix
- Recovery procedures

---

## Research Paper

The full research paper is available at **[docs/research_paper.md](docs/research_paper.md)**:

> *"Architecting Autonomous Data Systems: A Framework for AI-Driven Monitoring and Self-Healing with Apache HOP"*

Covers the theoretical foundations, architectural decisions, and experimental results of this framework.

---

## Technology Stack

```mermaid
block-beta
    columns 3

    block:LAYER1:3
        columns 3
        A["Apache HOP 2.x"] B["OpenJDK 17"] C["Python 3.10+"]
    end

    block:LAYER2:3
        columns 3
        D["OpenAI GPT-4-Turbo"] E["python-dotenv"] F["JSON Schema"]
    end

    block:LAYER3:3
        columns 3
        G["JSON-Lines Logging"] H["REST API"] I["Metadata Injection"]
    end

    LAYER1 --> LAYER2
    LAYER2 --> LAYER3

    style A fill:#d35400,color:#fff
    style B fill:#2c3e50,color:#fff
    style C fill:#3498db,color:#fff
    style D fill:#27ae60,color:#fff
    style E fill:#8e44ad,color:#fff
    style F fill:#e74c3c,color:#fff
    style G fill:#16a085,color:#fff
    style H fill:#f39c12,color:#fff
    style I fill:#2980b9,color:#fff
```

---

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/healing-strategy`)
3. Commit your changes (`git commit -m 'Add retry-with-jitter healing strategy'`)
4. Push to the branch (`git push origin feature/healing-strategy`)
5. Open a Pull Request

---

## License

This project is licensed under the MIT License — see [LICENSE](LICENSE) for details.

---

<p align="center">
  <strong>Built with Apache HOP and OpenAI GPT-4-Turbo</strong><br/>
  <em>Transforming reactive data operations into proactive, intelligent system design.</em>
</p>
