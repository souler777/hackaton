"""files in chats, work deliverables, deliverable code reviews

Revision ID: 0006
Revises: 0005
Create Date: 2026-12-13 12:00:00

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = '0006'
down_revision: Union[str, Sequence[str], None] = '0005'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        'stored_files',
        sa.Column('id', sa.String(length=40), nullable=False),
        sa.Column('owner_user_id', sa.String(length=40), nullable=False),
        sa.Column('chat_id', sa.String(length=40), nullable=True),
        sa.Column('pilot_id', sa.String(length=40), nullable=True),
        sa.Column('name', sa.String(length=300), nullable=False),
        sa.Column('size', sa.Integer(), nullable=False),
        sa.Column('mime', sa.String(length=120), nullable=False),
        sa.Column('sha256', sa.String(length=64), nullable=False),
        sa.Column('path', sa.String(length=300), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(['owner_user_id'], ['users.id'], name=op.f('fk_stored_files_owner_user_id_users'), ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['chat_id'], ['chats.id'], name=op.f('fk_stored_files_chat_id_chats'), ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['pilot_id'], ['pilots.id'], name=op.f('fk_stored_files_pilot_id_pilots'), ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id', name=op.f('pk_stored_files')),
    )
    with op.batch_alter_table('stored_files', schema=None) as b:
        b.create_index(b.f('ix_stored_files_owner_user_id'), ['owner_user_id'], unique=False)
        b.create_index(b.f('ix_stored_files_chat_id'), ['chat_id'], unique=False)
        b.create_index(b.f('ix_stored_files_pilot_id'), ['pilot_id'], unique=False)

    with op.batch_alter_table('chat_messages', schema=None) as b:
        b.add_column(sa.Column('file_id', sa.String(length=40), nullable=True))
        b.create_foreign_key(b.f('fk_chat_messages_file_id_stored_files'), 'stored_files', ['file_id'], ['id'], ondelete='SET NULL')

    with op.batch_alter_table('code_reviews', schema=None) as b:
        b.add_column(sa.Column('purpose', sa.String(length=20), nullable=False, server_default='profile'))
        b.add_column(sa.Column('pilot_id', sa.String(length=40), nullable=True))
        b.create_index(b.f('ix_code_reviews_pilot_id'), ['pilot_id'], unique=False)
        b.create_foreign_key(b.f('fk_code_reviews_pilot_id_pilots'), 'pilots', ['pilot_id'], ['id'], ondelete='CASCADE')

    op.create_table(
        'deliverables',
        sa.Column('id', sa.String(length=40), nullable=False),
        sa.Column('pilot_id', sa.String(length=40), nullable=False),
        sa.Column('kind', sa.String(length=10), nullable=False),
        sa.Column('url', sa.String(length=500), nullable=True),
        sa.Column('file_id', sa.String(length=40), nullable=True),
        sa.Column('note', sa.Text(), nullable=False),
        sa.Column('review_id', sa.String(length=40), nullable=True),
        sa.Column('ai_status', sa.String(length=20), nullable=False),
        sa.Column('ai_summary', sa.JSON(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(['pilot_id'], ['pilots.id'], name=op.f('fk_deliverables_pilot_id_pilots'), ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['file_id'], ['stored_files.id'], name=op.f('fk_deliverables_file_id_stored_files'), ondelete='SET NULL'),
        sa.ForeignKeyConstraint(['review_id'], ['code_reviews.id'], name=op.f('fk_deliverables_review_id_code_reviews'), ondelete='SET NULL'),
        sa.PrimaryKeyConstraint('id', name=op.f('pk_deliverables')),
    )
    with op.batch_alter_table('deliverables', schema=None) as b:
        b.create_index(b.f('ix_deliverables_pilot_id'), ['pilot_id'], unique=False)


def downgrade() -> None:
    with op.batch_alter_table('deliverables', schema=None) as b:
        b.drop_index(b.f('ix_deliverables_pilot_id'))
    op.drop_table('deliverables')
    with op.batch_alter_table('code_reviews', schema=None) as b:
        b.drop_constraint(b.f('fk_code_reviews_pilot_id_pilots'), type_='foreignkey')
        b.drop_index(b.f('ix_code_reviews_pilot_id'))
        b.drop_column('pilot_id')
        b.drop_column('purpose')
    with op.batch_alter_table('chat_messages', schema=None) as b:
        b.drop_constraint(b.f('fk_chat_messages_file_id_stored_files'), type_='foreignkey')
        b.drop_column('file_id')
    with op.batch_alter_table('stored_files', schema=None) as b:
        b.drop_index(b.f('ix_stored_files_pilot_id'))
        b.drop_index(b.f('ix_stored_files_chat_id'))
        b.drop_index(b.f('ix_stored_files_owner_user_id'))
    op.drop_table('stored_files')
