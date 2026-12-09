"""Read-only MCP server that looks up one SKU in the synthetic launch inventory.

Run over stdio (the capstone assistant starts it automatically):
    python capstone/inventory_mcp_server.py [--inventory PATH]

The inventory CSV has the header sku,product,received,reserved,inbound. A blank or
non-integer count is returned as null so the assistant treats it as missing data.
The file is re-read on every call and never written.
"""
import argparse
import csv
from pathlib import Path
from typing import Annotated

from mcp.server.mcpserver import MCPServer
from mcp.server.mcpserver.exceptions import ToolError
from mcp_types import ToolAnnotations
from pydantic import BaseModel, Field

HERE = Path(__file__).resolve().parent
DEFAULT_INVENTORY = HERE / "data" / "inventory.csv"
HEADER = ["sku", "product", "received", "reserved", "inbound"]
READ_ONLY = ToolAnnotations(read_only_hint=True, idempotent_hint=True, open_world_hint=False)


class InventoryRecord(BaseModel):
    sku: str
    found: bool
    product: str | None = None
    received: int | None = None
    reserved: int | None = None
    inbound: int | None = None


def normalize_sku(sku):
    return sku.strip().upper()


def to_count(value):
    """Return an int count, or None when the cell is blank or not an integer."""
    value = (value or "").strip()
    try:
        return int(value)
    except ValueError:
        return None


def find_sku(inventory_path, sku):
    sku = normalize_sku(sku)
    with Path(inventory_path).open(newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        if reader.fieldnames != HEADER:
            raise ValueError(f"{Path(inventory_path).name} header must be {','.join(HEADER)}")
        for row in reader:
            if normalize_sku(row["sku"]) == sku:
                return InventoryRecord(
                    sku=sku,
                    found=True,
                    product=row["product"].strip() or None,
                    received=to_count(row["received"]),
                    reserved=to_count(row["reserved"]),
                    inbound=to_count(row["inbound"]),
                )
    return InventoryRecord(sku=sku, found=False)


def build_server(inventory_path):
    server = MCPServer(
        name="launch-inventory",
        instructions="Read-only synthetic launch inventory. Use lookup_sku to get one SKU's counts.",
    )

    @server.tool(
        name="lookup_sku",
        description=(
            "Look up one SKU's product name and counts: units received, units reserved, and "
            "units inbound on open purchase orders (not yet received). found is false for an "
            "unknown SKU; a missing or invalid count is null."
        ),
        annotations=READ_ONLY,
    )
    def lookup_sku(
        sku: Annotated[str, Field(description="SKU, e.g. LR-1001")],
    ) -> InventoryRecord:
        if not sku.strip():
            raise ToolError("sku must not be blank")
        try:
            return find_sku(inventory_path, sku)
        except (OSError, ValueError) as exc:
            raise ToolError(str(exc))

    return server


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--inventory", type=Path, default=DEFAULT_INVENTORY)
    args = parser.parse_args()
    build_server(args.inventory.resolve()).run("stdio")


if __name__ == "__main__":
    main()
