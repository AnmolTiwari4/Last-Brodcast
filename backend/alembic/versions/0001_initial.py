"""Initial Last Broadcast schema."""
from alembic import op
import sqlalchemy as sa
from pgvector.sqlalchemy import Vector
from uuid import uuid4

revision = "0001_initial"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute("CREATE EXTENSION IF NOT EXISTS vector")
    op.create_table("collections", sa.Column("slug", sa.String(120), nullable=False), sa.Column("title", sa.String(240), nullable=False), sa.Column("description", sa.Text(), nullable=False), sa.Column("id", sa.Uuid(), nullable=False), sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False), sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False), sa.PrimaryKeyConstraint("id"), sa.UniqueConstraint("slug"))
    op.create_index("ix_collections_slug", "collections", ["slug"])
    collections = sa.table("collections", sa.column("id", sa.Uuid()), sa.column("slug", sa.String()), sa.column("title", sa.String()), sa.column("description", sa.Text()))
    op.bulk_insert(collections, [
        {"id": uuid4(), "slug": "city-of-begums", "title": "The City of Begums", "description": "Women who shaped Bhopal's history."},
        {"id": uuid4(), "slug": "making-of-bhopal", "title": "The Making of Bhopal", "description": "Stories of a city across changing eras."},
        {"id": uuid4(), "slug": "city-around-lakes", "title": "A City Around Its Lakes", "description": "Explore the lakes at the heart of Bhopal."},
        {"id": uuid4(), "slug": "year-bhopal-changed", "title": "The Year Bhopal Changed", "description": "A city seen through moments of change."},
        {"id": uuid4(), "slug": "december-1984", "title": "December 1984: The Stories That Remain", "description": "An archive for memory, testimony, and remembrance."},
    ])
    op.create_table("stories", sa.Column("collection_id", sa.Uuid(), nullable=True), sa.Column("slug", sa.String(160), nullable=False), sa.Column("title", sa.String(240), nullable=False), sa.Column("body", sa.Text(), nullable=False), sa.Column("verification_label", sa.String(80), nullable=False), sa.Column("id", sa.Uuid(), nullable=False), sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False), sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False), sa.ForeignKeyConstraint(["collection_id"], ["collections.id"], ondelete="SET NULL"), sa.PrimaryKeyConstraint("id"), sa.UniqueConstraint("slug"))
    op.create_index("ix_stories_slug", "stories", ["slug"])
    op.create_table("sources", sa.Column("story_id", sa.Uuid(), nullable=True), sa.Column("title", sa.String(500), nullable=False), sa.Column("url", sa.Text(), nullable=False), sa.Column("source_type", sa.String(80), nullable=False), sa.Column("id", sa.Uuid(), nullable=False), sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False), sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False), sa.ForeignKeyConstraint(["story_id"], ["stories.id"], ondelete="SET NULL"), sa.PrimaryKeyConstraint("id"))
    op.create_table("recordings", sa.Column("title", sa.String(240), nullable=False), sa.Column("object_key", sa.Text(), nullable=True), sa.Column("consent_confirmed_at", sa.DateTime(timezone=True), nullable=True), sa.Column("status", sa.String(40), nullable=False), sa.Column("id", sa.Uuid(), nullable=False), sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False), sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False), sa.PrimaryKeyConstraint("id"))
    op.create_table("transcripts", sa.Column("recording_id", sa.Uuid(), nullable=False), sa.Column("original_text", sa.Text(), nullable=False), sa.Column("provider", sa.String(80), nullable=False), sa.Column("language", sa.String(40), nullable=True), sa.Column("id", sa.Uuid(), nullable=False), sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False), sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False), sa.ForeignKeyConstraint(["recording_id"], ["recordings.id"], ondelete="CASCADE"), sa.PrimaryKeyConstraint("id"), sa.UniqueConstraint("recording_id"))
    op.create_table("chunks", sa.Column("source_id", sa.Uuid(), nullable=True), sa.Column("transcript_id", sa.Uuid(), nullable=True), sa.Column("content", sa.Text(), nullable=False), sa.Column("embedding", Vector(384), nullable=True), sa.Column("id", sa.Uuid(), nullable=False), sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False), sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False), sa.ForeignKeyConstraint(["source_id"], ["sources.id"], ondelete="CASCADE"), sa.ForeignKeyConstraint(["transcript_id"], ["transcripts.id"], ondelete="CASCADE"), sa.PrimaryKeyConstraint("id"))
    op.create_table("generated_audio", sa.Column("story_id", sa.Uuid(), nullable=False), sa.Column("object_key", sa.Text(), nullable=False), sa.Column("voice_id", sa.String(120), nullable=False), sa.Column("content_hash", sa.String(64), nullable=False), sa.Column("id", sa.Uuid(), nullable=False), sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False), sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False), sa.ForeignKeyConstraint(["story_id"], ["stories.id"], ondelete="CASCADE"), sa.PrimaryKeyConstraint("id"))
    op.create_index("ix_generated_audio_content_hash", "generated_audio", ["content_hash"])
    op.create_table("questions", sa.Column("text", sa.Text(), nullable=False), sa.Column("answer", sa.Text(), nullable=False), sa.Column("collection_id", sa.Uuid(), nullable=True), sa.Column("id", sa.Uuid(), nullable=False), sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False), sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False), sa.ForeignKeyConstraint(["collection_id"], ["collections.id"], ondelete="SET NULL"), sa.PrimaryKeyConstraint("id"))


def downgrade() -> None:
    op.drop_table("questions")
    op.drop_index("ix_generated_audio_content_hash", table_name="generated_audio")
    op.drop_table("generated_audio")
    op.drop_table("chunks")
    op.drop_table("transcripts")
    op.drop_table("recordings")
    op.drop_table("sources")
    op.drop_index("ix_stories_slug", table_name="stories")
    op.drop_table("stories")
    op.drop_index("ix_collections_slug", table_name="collections")
    op.drop_table("collections")

