import uuid
from datetime import date

from sqlalchemy import Date, ForeignKey, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base, Timestamped, UUIDPrimaryKey


class Institution(Base, UUIDPrimaryKey, Timestamped):
    __tablename__ = "institutions"
    name: Mapped[str] = mapped_column(String(200), unique=True, nullable=False)
    code: Mapped[str] = mapped_column(String(40), unique=True, nullable=False)
    country: Mapped[str] = mapped_column(String(2), default="PH", nullable=False)


class College(Base, UUIDPrimaryKey, Timestamped):
    __tablename__ = "colleges"
    __table_args__ = (UniqueConstraint("institution_id", "name", name="uq_colleges_institution_name"),)
    institution_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("institutions.id", ondelete="RESTRICT"), nullable=False, index=True)
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    code: Mapped[str] = mapped_column(String(40), nullable=False)


class AcademicProgram(Base, UUIDPrimaryKey, Timestamped):
    __tablename__ = "academic_programs"
    __table_args__ = (UniqueConstraint("college_id", "code", name="uq_programs_college_code"),)
    college_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("colleges.id", ondelete="RESTRICT"), nullable=False, index=True)
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    code: Mapped[str] = mapped_column(String(40), nullable=False)
    degree_level: Mapped[str | None] = mapped_column(String(50))
    status: Mapped[str] = mapped_column(String(40), default="active", server_default="active", nullable=False)


class AccreditationCycle(Base, UUIDPrimaryKey, Timestamped):
    __tablename__ = "accreditation_cycles"
    __table_args__ = (UniqueConstraint("program_id", "cycle_name", name="uq_cycles_program_name"),)
    program_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("academic_programs.id", ondelete="RESTRICT"), nullable=False, index=True)
    cycle_name: Mapped[str] = mapped_column(String(100), nullable=False)
    status: Mapped[str] = mapped_column(String(40), default="planned", nullable=False)
    starts_on: Mapped[date | None] = mapped_column(Date)
    ends_on: Mapped[date | None] = mapped_column(Date)
