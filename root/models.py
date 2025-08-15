from typing import Optional
from sqlalchemy import String, Text, Integer, text, Boolean, BigInteger
import sqlalchemy.orm as so
from root import db


class CustomerOrder(db.Model):
    id: so.Mapped[int] = so.mapped_column(
        primary_key=True
    )
    username: so.Mapped[str] = so.mapped_column(
        String(64),
        index=True,
        unique=True
    )
    contact: so.Mapped[str] = so.mapped_column(
        String(120),
        index=True,
        unique=True
    )
    problem_description: so.Mapped[str] = so.mapped_column(
        Text
    )
    documents: so.Mapped[Optional[str]] = so.mapped_column(
        String(255),
        nullable=True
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