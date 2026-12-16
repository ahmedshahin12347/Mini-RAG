import uuid

from sqlalchemy import Index, String
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from SQLAlchemyBase import SQLAlchemyBase, TimestampMixin


class Project(SQLAlchemyBase, TimestampMixin):
    __tablename__ = "projects"

    project_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    project_name: Mapped[str] = mapped_column(String,unique=True)

    # Relationships
    assets: Mapped[list["Asset"]] = relationship(
        back_populates="asset_project", cascade="all, delete-orphan"
    )
    chunks: Mapped[list["Chunk"]] = relationship(
        back_populates="chunk_project", cascade="all, delete-orphan"
    )

    # Constraints
    __table_args__ = (Index("idx_project_name", "name", unique=True),)
