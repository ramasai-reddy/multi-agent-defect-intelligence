"""
Central place for domain constants used across the project.
"""

APP_NAME = "Multi-Agent Defect Intelligence System"
APP_VERSION = "0.1.0"

DEFECT_CATEGORIES = [
    "packaging_defect",
    "labeling_error",
    "physical_damage",
    "manufacturing_issue",
    "expiry_issue",
    "missing_item",
    "wrong_item",
    "transit_damage",
    "cosmetic_issue",
    "customer_misuse",
    "unknown",
]

SEVERITY_LEVELS = [
    "low",
    "medium",
    "high",
    "critical",
]

ROOT_CAUSE_CLASSES = [
    "supplier_manufacturing",
    "warehouse_handling",
    "transit_damage",
    "store_operations",
    "labeling_system_issue",
    "packaging_design_issue",
    "customer_misuse",
    "unclear",
]

ACTION_CLASSES = [
    "quarantine_inventory",
    "supplier_escalation",
    "qa_review",
    "logistics_investigation",
    "relabel_batch",
    "markdown",
    "close_no_action",
    "manual_review",
    "recall_review",
]

CASE_STATUSES = [
    "new",
    "in_progress",
    "resolved",
    "closed",
]

LOCATION_TYPES = [
    "store",
    "warehouse",
    "distribution_center",
    "supplier_site",
    "transit_hub",
]

SUPPORTED_SOURCES = [
    "returns_portal",
    "warehouse_inspection",
    "customer_complaint",
    "supplier_report",
    "store_audit",
]

PLANNED_AGENTS = [
    "IntakeAgent",
    "EnrichmentAgent",
    "ClassificationAgent",
    "SeverityAgent",
    "RetrievalAgent",
    "RootCauseAgent",
    "ActionAgent",
    "RoutingAgent",
    "ReportingAgent",
    "SupervisorAgent",
]