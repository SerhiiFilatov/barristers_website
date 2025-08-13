from typing import Optional
import sqlalchemy as sa
import sqlalchemy.orm as so
from root import db


class CustomerOrder(db.Model):
    id: so.Mapped[int] = so.mapped_column(
            primary_key=True
    )
    username: so.Mapped[str] = so.mapped_column(
            sa.String(64),
            index=True,
            unique=True
    )
    contact: so.Mapped[str] = so.mapped_column(
            sa.String(120),
            index=True,
            unique=True
    )
    problem_description: so.Mapped[str] = so.mapped_column(
            sa.Text
    )
    documents: so.Mapped[Optional[str]] = so.mapped_column(
            sa.String(255),
            nullable=True
    )
    agreement_with_the_rules: so.Mapped[bool] = so.mapped_column(
            sa.Boolean,
            nullable=False,
            default=False,
            server_default=sa.text("false"),
    )
    execution: so.Mapped[bool] = so.mapped_column(
            sa.Boolean,
            nullable=False,
            default=False,
            server_default=sa.text("false"),
    )
