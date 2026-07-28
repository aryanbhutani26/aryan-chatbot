"""Phase 1: Emotional Foundation

Revision ID: b3c7d8e9f012
Revises: a6690abbf434
Create Date: 2026-07-28 10:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'b3c7d8e9f012'
down_revision: Union[str, Sequence[str], None] = 'a6690abbf434'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema with Phase 1: Emotional Foundation."""

    # ── Conversation: emotion tracking, goal, message count ───────────────────
    op.add_column('conversations', sa.Column('current_emotion', sa.String(length=50), nullable=True))
    op.add_column('conversations', sa.Column('emotion_updated_at', sa.DateTime(timezone=True), nullable=True))
    op.add_column('conversations', sa.Column('conversation_goal', sa.String(length=50), nullable=True))
    op.add_column('conversations', sa.Column('goal_determined_at', sa.DateTime(timezone=True), nullable=True))
    op.add_column('conversations', sa.Column('message_count', sa.Integer(), nullable=False, server_default='0'))

    # ── Memory: emotion, confidence, status, decay, conflict resolution ───────
    op.add_column('memories', sa.Column('emotion', sa.String(length=50), nullable=True))
    op.add_column('memories', sa.Column('confidence', sa.Float(), nullable=False, server_default='0.8'))
    op.add_column('memories', sa.Column('expires_at', sa.DateTime(timezone=True), nullable=True))
    op.add_column('memories', sa.Column('status', sa.String(length=20), nullable=False, server_default='active'))
    op.add_column('memories', sa.Column('superseded_by', sa.Uuid(), nullable=True))
    op.create_index(op.f('ix_memories_status'), 'memories', ['status'], unique=False)
    op.create_index(op.f('ix_memories_superseded_by'), 'memories', ['superseded_by'], unique=False)
    op.create_foreign_key(
        'fk_memories_superseded_by',
        'memories', 'memories',
        ['superseded_by'], ['id'],
        ondelete='SET NULL',
    )

    # ── Reflection: reflection_type ───────────────────────────────────────────
    op.add_column('reflections', sa.Column('reflection_type', sa.String(length=20), nullable=False, server_default='summary'))

    # ── Timeline Events: new table ────────────────────────────────────────────
    op.create_table(
        'timeline_events',
        sa.Column('id', sa.Uuid(), nullable=False),
        sa.Column('conversation_id', sa.Uuid(), nullable=True),
        sa.Column('event_type', sa.String(length=50), nullable=False),
        sa.Column('title', sa.String(length=255), nullable=False),
        sa.Column('description', sa.Text(), nullable=False),
        sa.Column('person_involved', sa.String(length=100), nullable=True),
        sa.Column('event_date', sa.String(length=50), nullable=True),
        sa.Column('importance', sa.Integer(), nullable=False, server_default='5'),
        sa.Column('emotion', sa.String(length=50), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(['conversation_id'], ['conversations.id'], ondelete='SET NULL'),
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_index(op.f('ix_timeline_events_event_type'), 'timeline_events', ['event_type'], unique=False)
    op.create_index(op.f('ix_timeline_events_conversation_id'), 'timeline_events', ['conversation_id'], unique=False)


def downgrade() -> None:
    """Downgrade schema."""
    # ── Timeline Events ───────────────────────────────────────────────────────
    op.drop_index(op.f('ix_timeline_events_conversation_id'), table_name='timeline_events')
    op.drop_index(op.f('ix_timeline_events_event_type'), table_name='timeline_events')
    op.drop_table('timeline_events')

    # ── Reflection ────────────────────────────────────────────────────────────
    op.drop_column('reflections', 'reflection_type')

    # ── Memory ────────────────────────────────────────────────────────────────
    op.drop_constraint('fk_memories_superseded_by', 'memories', type_='foreignkey')
    op.drop_index(op.f('ix_memories_superseded_by'), table_name='memories')
    op.drop_index(op.f('ix_memories_status'), table_name='memories')
    op.drop_column('memories', 'superseded_by')
    op.drop_column('memories', 'status')
    op.drop_column('memories', 'expires_at')
    op.drop_column('memories', 'confidence')
    op.drop_column('memories', 'emotion')

    # ── Conversation ──────────────────────────────────────────────────────────
    op.drop_column('conversations', 'message_count')
    op.drop_column('conversations', 'goal_determined_at')
    op.drop_column('conversations', 'conversation_goal')
    op.drop_column('conversations', 'emotion_updated_at')
    op.drop_column('conversations', 'current_emotion')
