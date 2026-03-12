# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Repository Overview

This repository contains research and documentation on **AI-driven monitoring and self-healing systems for Apache HOP** (Hop Orchestration Platform). The project focuses on architecting autonomous data systems that can detect, diagnose, and repair data pipeline failures without human intervention.

## Key Concepts and Architecture

### Apache HOP Framework
- **Metadata-Driven Design**: HOP separates pipeline logic from execution, storing configurations as JSON/XML metadata that can be dynamically modified
- **Workflows vs Pipelines**: 
  - Workflows handle orchestration and control flow
  - Pipelines perform data transformations in parallel
- **Self-Healing Components**:
  - Error hops in workflows trigger automated recovery processes
  - Pipeline Logging transforms capture execution metadata
  - ETL Metadata Injection enables dynamic pipeline generation
  - Hop Server REST API provides remote control interface

### AI Agent Architecture
The system implements a closed-loop control pattern with:
1. **Detection**: Failure hops and anomaly detection systems
2. **Diagnosis**: GenAI models analyze logs, metrics, and pipeline metadata
3. **Recommendation**: Structured JSON responses with remediation plans
4. **Action**: Tiered autonomy (human-in-loop vs full automation)

### Common Failure Patterns
- **Schema Drift**: Upstream data format changes
- **Data Quality Issues**: Unexpected NULL values, format violations
- **API Failures**: External service unavailability
- **Performance Degradation**: Resource constraints, query slowdowns

## Development Guidelines

### Working with HOP Metadata
- Pipeline definitions are stored as JSON/XML files
- Use ETL Metadata Injection transforms for dynamic pipeline generation
- Maintain audit trails of all automated changes
- Implement idempotent healing workflows

### AI Integration Patterns
- Structure diagnostic data as JSON packets
- Use carefully crafted prompts for GenAI models
- Implement confidence thresholds for autonomous actions
- Design graceful fallbacks for unknown failure types

### Monitoring and Observability
- Capture metrics at execution, transform, and system levels
- Generate structured logs for automated analysis
- Implement Time-Series Anomaly Detection (TSAD) for proactive monitoring
- Use distributed tracing via logChannelId relationships

## Safety and Governance

### Tiered Autonomy Model
- **Level 1**: Recommendation-only with human approval
- **Level 2**: Full autonomous action for well-understood scenarios  
- **Level 3**: Quarantine and escalation for high-risk situations

### Data Integrity Safeguards
- Never automatically impute critical business data (financial, regulatory)
- Implement quarantine workflows for suspicious data
- Maintain immutable audit logs of all agent actions
- Use version control for all generated pipeline definitions

## Research Focus Areas

This codebase explores theoretical frameworks for:
- Building resilient, self-healing data infrastructure
- Applying machine learning to pipeline monitoring
- Integrating generative AI for root cause analysis
- Developing autonomous remediation strategies
- Establishing governance models for AI-driven operations

The work represents cutting-edge research in DataOps and aims to transform data engineering from reactive maintenance to proactive, intelligent system design.