# Multi-Agent Defect Intelligence System

A Python-based portfolio project that simulates a real-world retail defect investigation platform using:

- Multi-agent orchestration
- Machine learning for defect classification
- RAG-style document retrieval
- Rule-based severity, routing, and action recommendation
- Feedback capture and retraining
- CLI-first workflow
- Report export to JSON and Markdown

---

## Problem Statement

Retail defect signals often come from multiple disconnected sources such as:

- customer complaints
- warehouse inspections
- supplier reports
- store audits
- return reasons

Operations teams usually investigate these issues manually. This project demonstrates how a multi-agent AI system can standardize defect intake, enrich case context, classify the issue, retrieve relevant knowledge, infer likely root cause, recommend next actions, and export analyst-friendly reports.

---

## Key Features

- **Intake Agent** for validation and normalization
- **Enrichment Agent** for product, supplier, and location context
- **Classification Agent** backed by a baseline ML model
- **Severity Agent** with business-rule scoring
- **Retrieval Agent** using local RAG chunking and TF-IDF indexing
- **Root Cause Agent** using case details plus retrieved evidence
- **Action Agent** for next-best action recommendations
- **Routing Agent** for team assignment
- **Reporting Agent** for final case summaries
- **Supervisor Agent** for workflow orchestration

---

## Commands

.PHONY: install test validate preprocess train rag case batch feedback retrain

install:
	pip install -r requirements.txt

test:
	pytest

validate:
	python run.py validate-sample-data

preprocess:
	python run.py preprocess-data

train:
	python run.py train-baseline

rag:
	python run.py build-rag-index

case:
	python run.py run-sample-case --row-number 0

batch:
	python run.py run-batch-cases --limit 5 --batch-name demo_batch

feedback:
	python run.py record-case-feedback --case-id DC-1001 --corrected-category packaging_defect

retrain:
	python run.py retrain-model

    

