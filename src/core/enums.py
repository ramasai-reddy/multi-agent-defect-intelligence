from enum import Enum


class StrEnum(str, Enum):
    """String enum base class for cleaner comparisons and serialization."""

    def __str__(self) -> str:
        return self.value


class DefectCategory(StrEnum):
    PACKAGING_DEFECT = "packaging_defect"
    LABELING_ERROR = "labeling_error"
    PHYSICAL_DAMAGE = "physical_damage"
    MANUFACTURING_ISSUE = "manufacturing_issue"
    EXPIRY_ISSUE = "expiry_issue"
    MISSING_ITEM = "missing_item"
    WRONG_ITEM = "wrong_item"
    TRANSIT_DAMAGE = "transit_damage"
    COSMETIC_ISSUE = "cosmetic_issue"
    CUSTOMER_MISUSE = "customer_misuse"
    UNKNOWN = "unknown"


class SeverityLevel(StrEnum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class RootCause(StrEnum):
    SUPPLIER_MANUFACTURING = "supplier_manufacturing"
    WAREHOUSE_HANDLING = "warehouse_handling"
    TRANSIT_DAMAGE = "transit_damage"
    STORE_OPERATIONS = "store_operations"
    LABELING_SYSTEM_ISSUE = "labeling_system_issue"
    PACKAGING_DESIGN_ISSUE = "packaging_design_issue"
    CUSTOMER_MISUSE = "customer_misuse"
    UNCLEAR = "unclear"


class RecommendedAction(StrEnum):
    QUARANTINE_INVENTORY = "quarantine_inventory"
    SUPPLIER_ESCALATION = "supplier_escalation"
    QA_REVIEW = "qa_review"
    LOGISTICS_INVESTIGATION = "logistics_investigation"
    RELABEL_BATCH = "relabel_batch"
    MARKDOWN = "markdown"
    CLOSE_NO_ACTION = "close_no_action"
    MANUAL_REVIEW = "manual_review"
    RECALL_REVIEW = "recall_review"


class CaseStatus(StrEnum):
    NEW = "new"
    IN_PROGRESS = "in_progress"
    RESOLVED = "resolved"
    CLOSED = "closed"


class LocationType(StrEnum):
    STORE = "store"
    WAREHOUSE = "warehouse"
    DISTRIBUTION_CENTER = "distribution_center"
    SUPPLIER_SITE = "supplier_site"
    TRANSIT_HUB = "transit_hub"


class SourceType(StrEnum):
    RETURNS_PORTAL = "returns_portal"
    WAREHOUSE_INSPECTION = "warehouse_inspection"
    CUSTOMER_COMPLAINT = "customer_complaint"
    SUPPLIER_REPORT = "supplier_report"
    STORE_AUDIT = "store_audit"
    