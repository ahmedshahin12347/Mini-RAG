import uuid

from sqlalchemy import Float, ForeignKey, Index, String
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from ..SQLAlchemyBase import SQLAlchemyBase, TimestampMixin


class Asset(SQLAlchemyBase, TimestampMixin):
    __tablename__ = "assets"
    asset_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    asset_name: Mapped[str] = mapped_column(String)
    asset_url: Mapped[str | None] = mapped_column(String)
    asset_type: Mapped[str] = mapped_column(String)
    asset_size: Mapped[float] = mapped_column(Float)
    asset_project_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("projects.project_id", ondelete="CASCADE")
    )

    # Relationships
    asset_project: Mapped["Project"] = relationship(back_populates="assets")
    chunks: Mapped[list["Chunk"]] = relationship(
        back_populates="chunk_asset", cascade="all, delete-orphan"
    )

    # Constraints
    __table_args__ = (
        Index(
            "idx_asset_project_id_name", "asset_project_id", "asset_name", unique=True
        ),
    )
