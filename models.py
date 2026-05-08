import uuid
from sqlalchemy import Column, String, Boolean, DateTime, ForeignKey, Text, Integer
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.core.database.database import Base
from sqlalchemy.dialects.postgresql import JSONB


class User(Base):
    __tablename__ = "users"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    email = Column(String(255), unique=True, nullable=False, index=True)
    name = Column(String(255))
    avatar_url = Column(String(255), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    password_hash = Column(String(255), nullable=True)
    provider = Column(String(50), nullable=True)
    google_id = Column(String(255), nullable=True)
    microsoft_id = Column(String(255), nullable=True)  # <- nuevo, sin unique

    datasets = relationship("Dataset", back_populates="owner")
    threads = relationship("Thread", back_populates="owner")


class Dataset(Base):
    __tablename__ = "datasets"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"))
    original_name = Column(String(255), nullable=False)
    storage_path = Column(String(512), nullable=False)
    is_demo = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    llm_description = Column(Text, nullable=False)
    summary = Column(JSONB, nullable=True)

    owner = relationship("User", back_populates="datasets")
    columns = relationship(
        "DatasetColumn", back_populates="dataset", cascade="all, delete-orphan"
    )
    threads = relationship("Thread", back_populates="dataset")


class DatasetColumn(Base):
    __tablename__ = "dataset_columns"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    dataset_id = Column(
        UUID(as_uuid=True), ForeignKey("datasets.id", ondelete="CASCADE")
    )
    column_name = Column(Text, nullable=False)
    dtype = Column(Text)
    na_count = Column(Integer)
    non_na_count = Column(Integer)
    num_unique_values = Column(Integer)
    min_value = Column(Text)
    max_value = Column(Text)
    mean_value = Column(Text)
    std_value = Column(Text)
    samples = Column(JSONB)
    llm_description = Column(Text)
    llm_semantic_type = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    dataset = relationship("Dataset", back_populates="columns")


class Thread(Base):
    __tablename__ = "threads"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"))
    dataset_id = Column(UUID(as_uuid=True), ForeignKey("datasets.id"))
    title = Column(String(255), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True))
    last_person = Column(Text)
    last_goal = Column(JSONB)

    owner = relationship("User", back_populates="threads")
    dataset = relationship("Dataset", back_populates="threads")
    visualizations = relationship(
        "Visualization", back_populates="thread", cascade="all, delete-orphan"
    )


class Visualization(Base):
    __tablename__ = "visualizations"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    thread_id = Column(UUID(as_uuid=True), ForeignKey("threads.id"))
    generated_code = Column(Text)
    plot_path = Column(String(512), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    persona = Column(Text)
    goal = Column(JSONB)
    public_url = Column(Text)
    updated_at = Column(DateTime(timezone=False))
    gen_prompt = Column(JSONB)
    edit_prompt = Column(JSONB)
    repair_prompt = Column(JSONB)
    edit_count = Column(Integer)
    repair_count = Column(Integer)

    thread = relationship("Thread", back_populates="visualizations")
