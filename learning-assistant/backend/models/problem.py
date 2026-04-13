import uuid
from sqlalchemy.orm import mapped_column, Mapped
from sqlalchemy import String, Integer
from sqlalchemy.dialects.postgresql import UUID, ARRAY
from database import Base


class Problem(Base):
    __tablename__ = "problems"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    slug: Mapped[str] = mapped_column(String(200), unique=True, nullable=False)
    title: Mapped[str] = mapped_column(String(300), nullable=False)
    difficulty: Mapped[str] = mapped_column(String(10), nullable=False)
    topics: Mapped[list] = mapped_column(ARRAY(String), default=list)
    avg_time_mins: Mapped[int] = mapped_column(Integer, nullable=False)
    url: Mapped[str] = mapped_column(String(500), nullable=False)
