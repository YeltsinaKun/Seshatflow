import re
from collections import defaultdict
from collections.abc import Iterable
from dataclasses import dataclass
from typing import Literal

from documents.models import ShipmentLine

CRATE_MATERIAL = "1030HDC"
PALLET_MATERIAL = "514"
CO2_MATERIAL = "0720F"
WAREHOUSE_THU_DUC = "THU_DUC"
WAREHOUSE_LONG_AN = "LONG_AN"
_LONG_AN_SUFFIX_RE = re.compile(r"_\s*NN\b", re.IGNORECASE)


def warehouse_for_truck(truck_code: str) -> str:
    """Return LONG_AN when raw truck_code contains _NN (case-insensitive), else THU_DUC."""
    cleaned = " ".join((truck_code or "").split())
    if _LONG_AN_SUFFIX_RE.search(cleaned):
        return WAREHOUSE_LONG_AN
    return WAREHOUSE_THU_DUC


def _display_truck_code(truck_code: str) -> str:
    return (truck_code or "").split("_", maxsplit=1)[0].strip()


@dataclass(frozen=True)
class StatementRow:
    truck_code: str
    shipment_no: int
    invoice_count: int | None
    crate_count: int | None
    pallet_count: int | None
    co2_count: int | None
    customer_names: str
    warehouse: str = WAREHOUSE_LONG_AN

    @property
    def warehouse_label(self) -> str:
        """Return the column B label shared between web preview and Excel export."""
        return "Thủ Đức" if self.truck_code and self.warehouse == WAREHOUSE_THU_DUC else ""


@dataclass(frozen=True)
class StatementTotals:
    invoice_count: int | None
    crate_count: int | None
    pallet_count: int | None
    co2_count: int | None


@dataclass(frozen=True)
class ShipmentStatement:
    rows: tuple[StatementRow, ...]
    totals: StatementTotals


def _nonzero(value: int) -> int | None:
    return value or None


def build_shipment_statement(
    shipment_lines: Iterable[ShipmentLine], *, sort_order: Literal["asc", "desc"] = "asc"
) -> ShipmentStatement:
    """Aggregate saved shipment lines without accessing the database or a request."""
    if sort_order not in {"asc", "desc"}:
        raise ValueError("sort_order must be 'asc' or 'desc'.")

    lines_by_shipment = defaultdict(list)
    for line in shipment_lines:
        lines_by_shipment[line.shipment.shipment_no].append(line)

    ascending = sort_order == "asc"
    shipment_numbers = sorted(lines_by_shipment, reverse=not ascending)
    rows = []
    for shipment_no in shipment_numbers:
        lines = lines_by_shipment[shipment_no]
        first_line = lines[0]
        normalized_lines = [(line, line.material_code.strip().upper()) for line in lines]
        invoices = {
            line.delivery_no for line, material in normalized_lines if material != PALLET_MATERIAL
        }
        material_totals = defaultdict(int)
        customer_counts = defaultdict(int)
        customer_first_rows = {}
        for line, material in normalized_lines:
            if material in {CRATE_MATERIAL, PALLET_MATERIAL, CO2_MATERIAL}:
                material_totals[material] += line.pc
            if material != PALLET_MATERIAL:
                customer_name = line.customer_name.strip()
                if customer_name:
                    customer_counts[customer_name] += 1
                    customer_first_rows[customer_name] = min(
                        customer_first_rows.get(customer_name, line.source_row),
                        line.source_row,
                    )

        top_customers = sorted(
            customer_counts,
            key=lambda name: (-customer_counts[name], customer_first_rows[name]),
        )[:3]

        raw_truck = first_line.truck_code.strip()
        rows.append(
            StatementRow(
                truck_code=_display_truck_code(raw_truck),
                shipment_no=shipment_no,
                invoice_count=_nonzero(len(invoices)),
                crate_count=_nonzero(material_totals[CRATE_MATERIAL]),
                pallet_count=_nonzero(material_totals[PALLET_MATERIAL]),
                co2_count=_nonzero(material_totals[CO2_MATERIAL]),
                customer_names=", ".join(top_customers),
                warehouse=warehouse_for_truck(raw_truck),
            )
        )

    previous_key = None
    display_rows = []
    for row in rows:
        truck_key = (row.truck_code, row.warehouse)
        is_repeated = truck_key == previous_key
        display_rows.append(
            StatementRow(
                truck_code="" if is_repeated else row.truck_code,
                shipment_no=row.shipment_no,
                invoice_count=row.invoice_count,
                crate_count=row.crate_count,
                pallet_count=row.pallet_count,
                co2_count=row.co2_count,
                customer_names=row.customer_names,
                warehouse="" if is_repeated else row.warehouse,
            )
        )
        previous_key = truck_key

    totals = StatementTotals(
        invoice_count=_nonzero(sum(row.invoice_count or 0 for row in rows)),
        crate_count=_nonzero(sum(row.crate_count or 0 for row in rows)),
        pallet_count=_nonzero(sum(row.pallet_count or 0 for row in rows)),
        co2_count=_nonzero(sum(row.co2_count or 0 for row in rows)),
    )
    return ShipmentStatement(rows=tuple(display_rows), totals=totals)
