import secrets
from typing import Optional
from sqlalchemy import String, Text, Integer, text, Boolean, BigInteger
import sqlalchemy.orm as so
from root import db


def generate_download_token() -> str:
    """Unguessable token for file downloads, so URLs can't be enumerated
    the way sequential integer IDs could (e.g. /download/1, /download/2...)."""
    return secrets.token_urlsafe(32)


class CustomerOrder(db.Model):
    id: so.Mapped[int] = so.mapped_column(
        primary_key=True
    )
    username: so.Mapped[str] = so.mapped_column(
        String(64),
        index=True,
    )
    contact: so.Mapped[str] = so.mapped_column(
        String(120),
        index=True,
    )
    problem_description: so.Mapped[str] = so.mapped_column(
        Text
    )
    agreement_with_the_rules: so.Mapped[bool] = so.mapped_column(
        Boolean,
        nullable=False,
        default=False,
        server_default=text("false"),
    )
    execution: so.Mapped[bool] = so.mapped_column(
        Boolean,
        nullable=False,
        default=False,
        server_default=text("false"),
    )

    files = db.relationship("UploadedFile", back_populates="order", cascade="all, delete-orphan")


class UploadedFile(db.Model):
    id: so.Mapped[int] = so.mapped_column(primary_key=True)
    order_id: so.Mapped[int] = so.mapped_column(db.ForeignKey("customer_order.id"))
    filename: so.Mapped[str] = so.mapped_column(String(255))
    filepath: so.Mapped[str] = so.mapped_column(String(512))
    # Unguessable, unique token used in download URLs instead of the
    # sequential id, so file links can't be enumerated by anyone.
    download_token: so.Mapped[str] = so.mapped_column(
        String(64),
        unique=True,
        index=True,
        default=generate_download_token,
    )

    order = db.relationship("CustomerOrder", back_populates="files")


class BotBookConsultation(db.Model):
    id: so.Mapped[int] = so.mapped_column(
        Integer,
        primary_key=True
    )
    user_id: so.Mapped[int] = so.mapped_column(
        BigInteger,
        index=True,
    )
    user_name: so.Mapped[str] = so.mapped_column(
        String(64),
        index=True,
    )
    phone_number: so.Mapped[str] = so.mapped_column(
        String(64),
        index=True,
        nullable=True
    )
    date: so.Mapped[str] = so.mapped_column(
        String(64),
        index=True,
    )
    time: so.Mapped[str] = so.mapped_column(
        String(64),
        index=True,
    )
    problem_descr: so.Mapped[str] = so.mapped_column(
        Text,
        nullable=True
    )


class BotAskLawyer(db.Model):
    id: so.Mapped[int] = so.mapped_column(
        Integer,
        primary_key=True
    )
    user_id: so.Mapped[int] = so.mapped_column(
        BigInteger,
        index=True,
    )
    user_name: so.Mapped[str] = so.mapped_column(
        String(64),
        index=True,
    )
    problem_descr: so.Mapped[str] = so.mapped_column(
        Text,
        nullable=True
    )
    bar_answer: so.Mapped[str] = so.mapped_column(
        Text,
        nullable = True
    )
    execution: so.Mapped[bool] = so.mapped_column(
        Boolean,
        nullable=False,
        default=False,
        server_default=text("false"),
    )