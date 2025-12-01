"""Database repository for invoices."""

import json
import logging
from datetime import datetime
from uuid import UUID, uuid4

import asyncpg

from app.db.database import get_db_pool
from app.models.invoice import Invoice, InvoiceCreate, InvoiceUpdate

logger = logging.getLogger(__name__)


class InvoiceRepository:
    """Repository for invoice database operations."""

    @staticmethod
    async def create(invoice_data: InvoiceCreate) -> Invoice:
        """
        Create a new invoice record.

        Args:
            invoice_data: Invoice creation data

        Returns:
            Created invoice
        """
        pool = await get_db_pool()
        invoice_id = uuid4()

        async with pool.acquire() as conn:
            row = await conn.fetchrow(
                """
                INSERT INTO invoices (
                    id, invoice_serial, invoice_number, date,
                    seller_name, seller_tax_id, seller_address,
                    buyer_name, buyer_tax_id, buyer_address,
                    total_amount_pre_tax, tax_rate, tax_amount, total_amount,
                    status, confidence_score, ocr_text, extracted_data,
                    image_url, image_path, created_by
                ) VALUES (
                    $1, $2, $3, $4, $5, $6, $7, $8, $9, $10,
                    $11, $12, $13, $14, $15, $16, $17, $18, $19, $20, $21
                )
                RETURNING *
                """,
                invoice_id,
                invoice_data.invoice_serial,
                invoice_data.invoice_number,
                invoice_data.date,
                invoice_data.seller_name,
                invoice_data.seller_tax_id,
                invoice_data.seller_address,
                invoice_data.buyer_name,
                invoice_data.buyer_tax_id,
                invoice_data.buyer_address,
                invoice_data.total_amount_pre_tax,
                invoice_data.tax_rate,
                invoice_data.tax_amount,
                invoice_data.total_amount,
                invoice_data.status,
                invoice_data.confidence_score,
                invoice_data.ocr_text,
                invoice_data.extracted_data,
                invoice_data.image_url,
                invoice_data.image_path,
                invoice_data.created_by,
            )

            return Invoice(**dict(row))

    @staticmethod
    async def get_by_id(invoice_id: UUID) -> Invoice | None:
        """
        Get invoice by ID.

        Args:
            invoice_id: Invoice UUID

        Returns:
            Invoice if found, None otherwise
        """
        pool = await get_db_pool()

        async with pool.acquire() as conn:
            row = await conn.fetchrow(
                "SELECT * FROM invoices WHERE id = $1",
                invoice_id,
            )

            if row:
                row_dict = dict(row)
                # Parse extracted_data from JSON string to dict
                if row_dict.get("extracted_data") and isinstance(row_dict["extracted_data"], str):
                    row_dict["extracted_data"] = json.loads(row_dict["extracted_data"])
                return Invoice(**row_dict)
            return None

    @staticmethod
    async def update(invoice_id: UUID, updates: InvoiceUpdate) -> Invoice | None:
        """
        Update invoice record.

        Args:
            invoice_id: Invoice UUID
            updates: Update data

        Returns:
            Updated invoice if found, None otherwise
        """
        pool = await get_db_pool()

        # Build update query dynamically
        update_fields = []
        values = []
        param_index = 1

        update_dict = updates.model_dump(exclude_unset=True)

        for field, value in update_dict.items():
            update_fields.append(f"{field} = ${param_index}")
            # Serialize extracted_data to JSON string for JSONB column
            if field == "extracted_data" and value is not None:
                values.append(json.dumps(value))
            else:
                values.append(value)
            param_index += 1

        if not update_fields:
            # No updates
            return await InvoiceRepository.get_by_id(invoice_id)

        # Add updated_at
        update_fields.append(f"updated_at = ${param_index}")
        values.append(datetime.utcnow())
        param_index += 1

        # Add invoice_id for WHERE clause
        values.append(invoice_id)

        query = f"""
            UPDATE invoices
            SET {', '.join(update_fields)}
            WHERE id = ${param_index}
            RETURNING *
        """

        async with pool.acquire() as conn:
            row = await conn.fetchrow(query, *values)

            if row:
                return Invoice(**dict(row))
            return None

    @staticmethod
    async def list(
        status: str | None = None,
        limit: int = 20,
        offset: int = 0,
    ) -> list[Invoice]:
        """
        List invoices with optional filters.

        Args:
            status: Filter by status
            limit: Maximum number of results
            offset: Offset for pagination

        Returns:
            List of invoices
        """
        pool = await get_db_pool()

        query = "SELECT * FROM invoices"
        conditions = []
        values = []
        param_index = 1

        if status:
            conditions.append(f"status = ${param_index}")
            values.append(status)
            param_index += 1

        if conditions:
            query += " WHERE " + " AND ".join(conditions)

        query += f" ORDER BY created_at DESC LIMIT ${param_index} OFFSET ${param_index + 1}"
        values.extend([limit, offset])

        async with pool.acquire() as conn:
            rows = await conn.fetch(query, *values)
            result = []
            for row in rows:
                row_dict = dict(row)
                # Parse extracted_data from JSON string to dict
                if row_dict.get("extracted_data") and isinstance(row_dict["extracted_data"], str):
                    row_dict["extracted_data"] = json.loads(row_dict["extracted_data"])
                result.append(Invoice(**row_dict))
            return result

    @staticmethod
    async def approve(invoice_id: UUID, approved_by: UUID) -> Invoice | None:
        """
        Approve invoice.

        Args:
            invoice_id: Invoice UUID
            approved_by: User UUID who approved

        Returns:
            Updated invoice if found, None otherwise
        """
        pool = await get_db_pool()

        async with pool.acquire() as conn:
            row = await conn.fetchrow(
                """
                UPDATE invoices
                SET status = 'APPROVED', approved_by = $1, approved_at = $2
                WHERE id = $3
                RETURNING *
                """,
                approved_by,
                datetime.utcnow(),
                invoice_id,
            )

            if row:
                return Invoice(**dict(row))
            return None

