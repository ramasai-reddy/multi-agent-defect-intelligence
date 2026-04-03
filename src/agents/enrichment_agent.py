from __future__ import annotations

from src.agents.base_agent import BaseAgent
from src.schemas.agent_result import AgentResult
from src.schemas.case_state import CaseState
from src.services.master_data_service import (
    load_locations,
    load_products,
    load_suppliers,
)


class EnrichmentAgent(BaseAgent):
    """
    Adds product, supplier, and location master-data context.
    """

    def __init__(self) -> None:
        super().__init__(name="EnrichmentAgent")

    def run(self, state: CaseState) -> AgentResult:
        timer=self.log_start(state.case_id)

        if state.normalized_case is None:
            result = AgentResult(
                agent_name=self.name,
                success=False,
                message="Normalized case is missing. Run IntakeAgent first.",
                confidence=0.0,
            )
            self.log_end(state.case_id, False, timer)
            return result

        case = state.normalized_case

        products = load_products()
        suppliers = load_suppliers()
        locations = load_locations()

        product = products.get(case.product_id)
        supplier = suppliers.get(case.supplier_id)
        location = locations.get(case.location_id)

        state.product_context = product
        state.supplier_context = supplier
        state.location_context = location

        warnings: list[str] = []
        if product is None:
            warnings.append(f"Product not found for product_id={case.product_id}")
        if supplier is None:
            warnings.append(f"Supplier not found for supplier_id={case.supplier_id}")
        if location is None:
            warnings.append(f"Location not found for location_id={case.location_id}")

        state.add_audit_entry("EnrichmentAgent loaded master data context.")

        result = AgentResult(
            agent_name=self.name,
            success=True,
            message="Context enrichment completed.",
            confidence=0.85 if not warnings else 0.6,
            payload={
                "product_context_loaded": product is not None,
                "supplier_context_loaded": supplier is not None,
                "location_context_loaded": location is not None,
                "product_category": product.product_category if product else None,
                "brand": product.brand if product else None,
                "supplier_tier": supplier.supplier_tier if supplier else None,
                "location_name": location.location_name if location else None,
            },
            warnings=warnings,
        )

        self.log_end(state.case_id, True)
        return result