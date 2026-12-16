import uuid

from sqlalchemy import ForeignKey, Index, Integer, String
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from ..SQLAlchemyBase import SQLAlchemyBase, TimestampMixin


class Chunk(SQLAlchemyBase, TimestampMixin):
    __tablename__ = "chunks"
    chunk_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    chunk_project_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("projects.project_id", ondelete="CASCADE")
    )
    chunk_asset_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("assets.asset_id", ondelete="CASCADE")
    )
    chunk_no: Mapped[int] = mapped_column(Integer)
    chunk_size: Mapped[int] = mapped_column(Integer)
    chunk_content: Mapped[str] = mapped_column(String)
    chunk_metadata: Mapped[dict | None] = mapped_column(JSONB)

    # Relationships
    chunk_project: Mapped["Project"] = relationship(back_populates="chunks")
    chunk_asset: Mapped["Asset"] = relationship(back_populates="chunks")

    # Constraints
    __table_args__ = (
        Index("idx_chunk_project_id", "chunk_project_id"),
        Index("idx_chunk_asset_id", "chunk_asset_id"),
    )
