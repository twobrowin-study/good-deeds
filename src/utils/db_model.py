from datetime import datetime

from sqlalchemy import DateTime, func
from sqlalchemy.orm import (
    DeclarativeBase,
    Mapped,
    MappedAsDataclass,
    mapped_column,
)


class Base(MappedAsDataclass, DeclarativeBase):
    # Оверрайды для дефолтной конвертации типов Python -> SQL
    type_annotation_map = {  # noqa: RUF012
        datetime: DateTime(timezone=True),
    }


class GoodDeed(Base):
    """Хорошее дело"""

    __tablename__ = "good_deed"

    id: Mapped[int] = mapped_column(primary_key=True, init=False)
    name: Mapped[str]
    deed: Mapped[str]
    photo: Mapped[str]

    created_at: Mapped[datetime] = mapped_column(init=False, server_default=func.now())
