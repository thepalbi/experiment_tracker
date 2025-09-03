"""
Create experiments, runs, comments tables

Revision ID: 0001_create_core
Revises: 
Create Date: 2025-09-03 00:00:00
"""
from alembic import op
import sqlalchemy as sa


revision = "0001_create_core"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "experiments",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("name", sa.String(length=255), nullable=False, unique=True),
        sa.Column("created_date", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_date", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_experiments_name", "experiments", ["name"], unique=True)

    op.create_table(
        "runs",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("experiment_id", sa.Integer(), sa.ForeignKey("experiments.id", ondelete="CASCADE"), nullable=False),
        sa.Column("name", sa.String(length=255), nullable=False),
        sa.Column("created_date", sa.DateTime(timezone=True), nullable=False),
        sa.Column("finished_date", sa.DateTime(timezone=True), nullable=True),
        sa.Column("parameters", sa.JSON(), nullable=False, server_default=sa.text("'{}'")),
        sa.Column("results", sa.JSON(), nullable=False, server_default=sa.text("'{}'")),
    )
    op.create_index("ix_runs_experiment_id", "runs", ["experiment_id"]) 

    op.create_table(
        "comments",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("run_id", sa.Integer(), sa.ForeignKey("runs.id", ondelete="CASCADE"), nullable=False),
        sa.Column("text", sa.Text(), nullable=False),
        sa.Column("timestamp", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_comments_run_id", "comments", ["run_id"]) 


def downgrade() -> None:
    op.drop_index("ix_comments_run_id", table_name="comments")
    op.drop_table("comments")
    op.drop_index("ix_runs_experiment_id", table_name="runs")
    op.drop_table("runs")
    op.drop_index("ix_experiments_name", table_name="experiments")
    op.drop_table("experiments")

