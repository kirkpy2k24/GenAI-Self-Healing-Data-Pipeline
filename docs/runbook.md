# Operational Runbook — GenAI Self-Healing Data Pipeline

**Version:** 1.0
**Last Updated:** 2026-03-12
**Owner:** Data Platform Engineering
**Severity Definitions:** P1 (Critical) · P2 (High) · P3 (Medium) · P4 (Low)

---

## Table of Contents

1. [System Overview](#1-system-overview)
2. [Health Checks](#2-health-checks)
3. [Incident Response Procedures](#3-incident-response-procedures)
4. [Common Failure Scenarios](#4-common-failure-scenarios)
5. [Agent Diagnostics](#5-agent-diagnostics)
6. [Escalation Matrix](#6-escalation-matrix)
7. [Recovery Procedures](#7-recovery-procedures)
8. [Maintenance Operations](#8-maintenance-operations)
9. [Rollback Procedures](#9-rollback-procedures)
10. [Contact Directory](#10-contact-directory)

---

## 1. System Overview

### Component Map

```mermaid
flowchart TB
    subgraph DS["Data Sources"]
        DB["Databases"]
        API["APIs"]
        FS["File Systems"]
        STREAM["Streaming Platforms"]
    end

    subgraph HOP["Apache HOP Engine"]
        WF["Workflows<br/>(Orchestration)"]
        PL["Pipelines<br/>(Transformation)"]
        META["Metadata Layer<br/>(JSON/XML Defs)"]
        WF --> PL --> META
    end

    subgraph AGENT["GenAI Healing Agent"]
        DIAG["Diagnostic<br/>Assembler"]
        GPT["GPT-4<br/>Turbo"]
        DEC["Decision Engine<br/>(Confidence Gating)"]
        DIAG --> GPT --> DEC
    end

    subgraph ACTIONS["Remediation Actions"]
        MOD["MODIFY_PIPELINE"]
        QUAR["QUARANTINE"]
        RET["RETRY"]
        ALT["ALERT_HUMAN"]
    end

    DS --> HOP
    WF -->|"failure hop"| DIAG
    DEC --> MOD & QUAR & RET & ALT

    style DS fill:#e8f4f8,stroke:#2c3e50
    style HOP fill:#fdf2e9,stroke:#d35400
    style AGENT fill:#eafaf1,stroke:#27ae60
    style ACTIONS fill:#f9ebea,stroke:#c0392b
```

### Service Dependencies

| Service | Endpoint | Health Check | SLA |
|---------|----------|-------------|-----|
| OpenAI API | `api.openai.com` | `GET /v1/models` | 99.9% |
| Apache HOP Server | `localhost:8080` | `GET /hop/status` | 99.5% |
| Audit Log Store | Local filesystem | File write test | 99.99% |
| Python Runtime | Local process | `python3 --version` | N/A |
| Java 17 Runtime | Local process | `java -version` | N/A |

---

## 2. Health Checks

### Pre-Flight Checklist

Run before any production deployment or after system restart:

```bash
# 1. Verify Python environment
python3 --version                          # Expect: 3.10+
pip list | grep -E "openai|dotenv"         # Verify dependencies

# 2. Verify Java environment
java -version 2>&1 | head -1              # Expect: openjdk 17.x

# 3. Verify API connectivity
python3 -c "
import openai, os
from dotenv import load_dotenv
load_dotenv()
openai.api_key = os.getenv('API_KEY_OPENAI')
print('API Key loaded:', bool(openai.api_key))
"

# 4. Verify HOP installation
ls hop/hop-run.sh && echo 'HOP: OK'

# 5. Verify log directory is writable
touch logs/health_check.tmp && rm logs/health_check.tmp && echo 'Logs: OK'

# 6. Verify demo data integrity
python3 -c "
import json
with open('demo_data/diagnostic_packet.json') as f:
    pkt = json.load(f)
    assert 'failure_context' in pkt
    assert 'error_log' in pkt
    print('Diagnostic packet: VALID')
"
```

### Continuous Health Monitoring

| Check | Frequency | Method | Alert On |
|-------|-----------|--------|----------|
| Agent process alive | 30s | Process monitor | Process exit |
| API latency | 5min | GPT-4 ping | > 10s response |
| Log file growth | 15min | File size delta | No growth in 1h during active period |
| Disk space (logs) | 1h | `df -h` | < 10% free |
| Fallback activation | Per-request | Log analysis | > 3 consecutive fallbacks |

---

## 3. Incident Response Procedures

### Severity Classification

| Severity | Definition | Response Time | Examples |
|----------|-----------|---------------|----------|
| **P1** | Complete healing system failure | 15 min | Agent crash loop, API key revoked |
| **P2** | Degraded healing capability | 1 hour | High fallback rate, low confidence |
| **P3** | Single pipeline healing failure | 4 hours | One pipeline type not handled |
| **P4** | Non-urgent issue | Next business day | Log formatting, metric gaps |

### Incident Response Flow

```mermaid
flowchart LR
    DETECT["DETECT<br/>Alert fires<br/>or manual report"] --> TRIAGE["TRIAGE<br/>Assign severity<br/>Page on-call"]
    TRIAGE --> DIAGNOSE["DIAGNOSE<br/>Check logs<br/>Reproduce issue"]
    DIAGNOSE --> REMEDIATE["REMEDIATE<br/>Apply fix<br/>Deploy"]
    REMEDIATE --> VERIFY["VERIFY<br/>Test healing<br/>Monitor 1h"]
    VERIFY --> CLOSE["CLOSE OUT<br/>Post-mortem<br/>Update docs"]

    style DETECT fill:#e74c3c,color:#fff
    style TRIAGE fill:#e67e22,color:#fff
    style DIAGNOSE fill:#f1c40f,color:#333
    style REMEDIATE fill:#2ecc71,color:#fff
    style VERIFY fill:#3498db,color:#fff
    style CLOSE fill:#9b59b6,color:#fff
```

---

## 4. Common Failure Scenarios

### 4.1 Schema Drift — Currency Symbols in Numeric Field

**Symptoms:**
- Pipeline fails at `Select values` transform
- Error: `couldn't convert String to number: Unparseable number: "€10.99"`

**Agent Response:** `MODIFY_PIPELINE` (confidence: 0.90-0.95)

**Manual Resolution (if agent fails):**
```bash
# 1. Inspect the failing data
head -5 demo_data/sales_data_drifted.csv

# 2. Run agent manually
python3 ai_agent.py \
  --input demo_data/diagnostic_packet.json \
  --output output/healing_recommendation.json

# 3. Inspect recommendation
cat output/healing_recommendation.json | python3 -m json.tool

# 4. Apply fix manually if needed — strip currency symbols
python3 -c "
import csv
with open('demo_data/sales_data_drifted.csv') as f:
    data = f.read().replace('€', '')
with open('output/sales_data_healed.csv', 'w') as f:
    f.write(data)
print('Healed.')
"
```

### 4.2 OpenAI API Failure

**Symptoms:**
- Agent logs show: `GPT-4 analysis failed: <error_message>`
- Agent falls back to rule-based analysis
- Confidence scores drop below 0.50

**Immediate Actions:**
1. Check API key validity: `echo $API_KEY_OPENAI | head -c 10`
2. Check OpenAI status: https://status.openai.com
3. Check rate limits in response headers
4. Verify network connectivity: `curl -s https://api.openai.com/v1/models -H "Authorization: Bearer $API_KEY_OPENAI" | head -c 200`

**Resolution:**
- If rate limited → implement exponential backoff (already built into agent)
- If key expired → rotate key in `.env` and restart agent
- If OpenAI outage → agent automatically uses rule-based fallback; monitor until API recovers

### 4.3 Java Version Mismatch

**Symptoms:**
- HOP fails to start
- Error: `UnsupportedClassVersionError` or `JAVA_HOME is not set`

**Resolution:**
```bash
# Use the provided launcher script
./hop-launcher.sh

# Or manually set Java 17
export JAVA_HOME=$(/usr/libexec/java_home -v 17 2>/dev/null)
export PATH="$JAVA_HOME/bin:$PATH"
java -version  # Verify: openjdk 17.x
```

### 4.4 Agent Produces Low-Confidence Recommendations

**Symptoms:**
- Confidence scores consistently below 0.70
- High escalation rate

**Diagnosis:**
```bash
# Analyze recent confidence distribution
python3 -c "
import json
with open('logs/ai_agent.log') as f:
    entries = [json.loads(line) for line in f if line.strip()]
confidences = [e['output']['confidence'] for e in entries if 'confidence' in e.get('output', {})]
print(f'Last 10 confidences: {confidences[-10:]}')
print(f'Average: {sum(confidences)/len(confidences):.2f}')
print(f'Below 0.70: {sum(1 for c in confidences if c < 0.70)}/{len(confidences)}')
"
```

**Resolution:**
- Review diagnostic packet completeness — ensure `error_log`, `expected_schema`, and `sample_failed_data` are populated
- Check if new failure types have emerged that need rule-based fallback patterns
- Consider updating the system prompt with new failure examples

### 4.5 Disk Space Exhaustion (Logs)

**Symptoms:**
- Agent fails to write audit log
- `IOError: No space left on device`

**Resolution:**
```bash
# Check disk usage
du -sh logs/

# Archive old logs (preserve audit trail)
gzip logs/ai_agent.log
mv logs/ai_agent.log.gz logs/archive/ai_agent_$(date +%Y%m%d).log.gz

# Agent will recreate the log file on next run
```

---

## 5. Agent Diagnostics

### Log Analysis Commands

```bash
# View last 10 healing events
tail -10 logs/ai_agent.log | python3 -m json.tool

# Count events by action type
python3 -c "
import json
from collections import Counter
with open('logs/ai_agent.log') as f:
    actions = [json.loads(l)['output']['action'] for l in f if l.strip()]
for action, count in Counter(actions).most_common():
    print(f'  {action}: {count}')
"

# Find all fallback activations
grep -c 'rule-based' logs/ai_agent.log

# Extract failed pipeline names
python3 -c "
import json
with open('logs/ai_agent.log') as f:
    for line in f:
        if line.strip():
            entry = json.loads(line)
            ctx = entry.get('input', {}).get('failure_context', {})
            print(f\"{ctx.get('timestamp', 'N/A')} | {ctx.get('pipeline_name', 'Unknown')}\")
"
```

### Agent Performance Testing

```bash
# Dry-run with the sample diagnostic packet
python3 ai_agent.py \
  --input demo_data/diagnostic_packet.json \
  --output /tmp/test_recommendation.json

# Verify output structure
python3 -c "
import json
with open('/tmp/test_recommendation.json') as f:
    rec = json.load(f)
required = ['root_cause', 'action', 'confidence', 'remediation']
missing = [f for f in required if f not in rec]
if missing:
    print(f'FAIL: Missing fields: {missing}')
else:
    print(f'PASS: Action={rec[\"action\"]}, Confidence={rec[\"confidence\"]}')
"
```

---

## 6. Escalation Matrix

| Condition | Escalation Target | Method | Timeout |
|-----------|-------------------|--------|---------|
| Agent crash (P1) | On-Call Data Engineer | PagerDuty | 15 min |
| API outage > 30 min | Platform Team Lead | Slack #data-platform | 30 min |
| Confidence < 0.50 for 5+ events | ML Engineering | Slack #ml-ops | 1 hour |
| Unknown failure type | Principal Architect | Email + Slack | 4 hours |
| Data integrity concern | Data Governance Team | Formal ticket | Immediate |
| Financial/regulatory data affected | Compliance Officer | Phone + formal ticket | Immediate |

---

## 7. Recovery Procedures

### Full System Restart

```bash
# 1. Stop any running agent processes
pkill -f ai_agent.py || true

# 2. Verify environment
source .venv/bin/activate
python3 --version
java -version

# 3. Run health checks (Section 2)

# 4. Test with sample diagnostic
python3 ai_agent.py \
  --input demo_data/diagnostic_packet.json \
  --output /tmp/restart_test.json

# 5. Verify result
cat /tmp/restart_test.json | python3 -m json.tool

# 6. Resume normal operations
echo "System restored at $(date)"
```

### Restore from Backup

```bash
# Audit logs are the primary state — ensure they are backed up
cp logs/ai_agent.log logs/ai_agent.log.backup.$(date +%s)

# Pipeline metadata can be restored from version control
git checkout -- demo_data/
git checkout -- output/
```

---

## 8. Maintenance Operations

### Log Rotation

```bash
# Recommended: rotate weekly, retain 90 days
# Add to crontab:
# 0 0 * * 0 cd /path/to/project && gzip logs/ai_agent.log && mv logs/ai_agent.log.gz logs/archive/ai_agent_$(date +\%Y\%m\%d).log.gz
```

### Dependency Updates

```bash
# Check for security updates
pip list --outdated

# Update within compatible range
pip install --upgrade openai python-dotenv

# Verify after update
python3 -c "import openai; print(f'openai=={openai.__version__}')"

# Run integration test
python3 demo.py
```

### API Key Rotation

```bash
# 1. Generate new key in OpenAI dashboard
# 2. Update .env file
# 3. Test connectivity
python3 -c "
import openai, os
from dotenv import load_dotenv
load_dotenv()
openai.api_key = os.getenv('API_KEY_OPENAI')
# Quick validation call
print('Key loaded, length:', len(openai.api_key))
"
# 4. Invalidate old key in OpenAI dashboard
```

---

## 9. Rollback Procedures

### Rollback a Bad Healing Action

If the agent applied an incorrect pipeline modification:

1. **Identify the bad action** from the audit log:
   ```bash
   tail -1 logs/ai_agent.log | python3 -m json.tool
   ```

2. **Restore original pipeline metadata** from version control:
   ```bash
   git diff -- demo_data/  # Check what changed
   git checkout -- demo_data/  # Restore
   ```

3. **Re-process with original data**:
   ```bash
   # Use the original (pre-drift) data
   cp demo_data/sales_data_original.csv output/sales_data_healed.csv
   ```

4. **Log the rollback** for audit:
   ```bash
   echo "{\"timestamp\":\"$(date -u +%FT%TZ)\",\"action\":\"MANUAL_ROLLBACK\",\"reason\":\"Bad healing action\"}" >> logs/ai_agent.log
   ```

### Disable Autonomous Healing (Kill Switch)

To immediately stop all autonomous actions:

```bash
# Remove API key to force fallback mode with ALERT_HUMAN
echo "API_KEY_OPENAI=" > .env.override

# Or kill the agent process
pkill -f ai_agent.py

# Log the kill switch activation
echo "{\"timestamp\":\"$(date -u +%FT%TZ)\",\"action\":\"KILL_SWITCH\",\"operator\":\"$(whoami)\"}" >> logs/ai_agent.log
```

---

## 10. Contact Directory

| Role | Responsibility | Escalation Path |
|------|---------------|-----------------|
| On-Call Data Engineer | First responder, P1/P2 incidents | PagerDuty rotation |
| Platform Team Lead | API outages, infrastructure issues | Slack #data-platform |
| ML Engineering | Model performance, prompt tuning | Slack #ml-ops |
| Principal ML Architect | Architecture decisions, governance | Direct contact |
| Data Governance | Compliance, data integrity | Formal ticket system |

---

*This runbook is a living document. Update it after every significant incident or system change.*
