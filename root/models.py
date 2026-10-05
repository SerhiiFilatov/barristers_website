import enum
import secrets
from datetime import datetime, timezone
from sqlalchemy import String, Text, text, Boolean, Enum, func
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

    created_at: so.Mapped[datetime] = so.mapped_column(
        index=True,
        default=lambda: datetime.now(timezone.utc),
        server_default=func.now()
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

class ArticleType(enum.Enum):
    NEWS = "NEWS"
    ANALYTICS = "ANALYTICS"


class Article(db.Model):
    id: so.Mapped[int] = so.mapped_column(primary_key=True)
    title: so.Mapped[str] = so.mapped_column(String(255))
    description: so.Mapped[str] = so.mapped_column(String(512))
    article_type: so.Mapped[ArticleType] = so.mapped_column(
        Enum(ArticleType, native_enum=False),
        default=ArticleType.NEWS
    )
    images = db.relationship("UploadedImg", back_populates="article", cascade="all, delete-orphan")

class UploadedImg(db.Model):
    id: so.Mapped[int] = so.mapped_column(primary_key=True)
    article_id: so.Mapped[int] = so.mapped_column(db.ForeignKey("article.id"))
    filename: so.Mapped[str] = so.mapped_column(String(255))
    filepath: so.Mapped[str] = so.mapped_column(String(512))
    download_token: so.Mapped[str] = so.mapped_column(
        String(64),
        unique=True,
        index=True,
        default=generate_download_token,
    )
    article = db.relationship("Article", back_populates="images")