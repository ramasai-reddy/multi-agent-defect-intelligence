from __future__ import annotations

from pathlib import Path

from src.schemas.location import Location
from src.schemas.product import Product
from src.schemas.supplier import Supplier
from src.services.file_service import load_csv
from src.utils.config import get_settings
from src.utils.logger import get_logger

logger = get_logger(__name__)


def _get_raw_file_path(file_name: str) -> Path:
    settings = get_settings()
    return settings.raw_data_dir / file_name


def load_products() -> dict[str, Product]:
    """
    Load products master data and return a dictionary keyed by product_id.
    """
    file_path = _get_raw_file_path("products.csv")
    df = load_csv(file_path)

    products: dict[str, Product] = {}
    for _, row in df.iterrows():
        product = Product(**row.to_dict())
        products[product.product_id] = product

    logger.info("Loaded %s products.", len(products))
    return products


def load_suppliers() -> dict[str, Supplier]:
    """
    Load suppliers master data and return a dictionary keyed by supplier_id.
    """
    file_path = _get_raw_file_path("suppliers.csv")
    df = load_csv(file_path)

    suppliers: dict[str, Supplier] = {}
    for _, row in df.iterrows():
        supplier = Supplier(**row.to_dict())
        suppliers[supplier.supplier_id] = supplier

    logger.info("Loaded %s suppliers.", len(suppliers))
    return suppliers


def load_locations() -> dict[str, Location]:
    """
    Load locations master data and return a dictionary keyed by location_id.
    """
    file_path = _get_raw_file_path("locations.csv")
    df = load_csv(file_path)

    locations: dict[str, Location] = {}
    for _, row in df.iterrows():
        location = Location(**row.to_dict())
        locations[location.location_id] = location

    logger.info("Loaded %s locations.", len(locations))
    return locations