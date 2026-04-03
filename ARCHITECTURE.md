# Architecture Overview

## System Purpose

The Multi-Agent Defect Intelligence System is a Python-based retail defect investigation platform that simulates a real-world AI workflow for intake, enrichment, classification, retrieval, root-cause analysis, action recommendation, routing, and reporting.

---

## High-Level Flow

```text
Raw Defect Case
   ↓
Intake Agent
   ↓
Enrichment Agent
   ↓
Classification Agent
   ↓
Severity Agent
   ↓
Retrieval Agent
   ↓
Root Cause Agent
   ↓
Action Agent
   ↓
Routing Agent
   ↓
Reporting Agent
   ↓
Exported Reports / Batch Summary / Feedback Loop