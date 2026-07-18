"""create membership renewals

Revision ID: d8f3a1b2c4e5
Revises: ba49e798a179
Create Date: 2026-07-16 20:36:00.000000

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = 'd8f3a1b2c4e5'
down_revision = 'ba49e798a179'
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        'membership_renewals',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('member_id', sa.Integer(), nullable=False),
        sa.Column('renewed_by', sa.Integer(), nullable=False),
        sa.Column('old_membership_end', sa.Date(), nullable=False),
        sa.Column('new_membership_end', sa.Date(), nullable=False),
        sa.Column('months', sa.Integer(), nullable=False),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(
            ['member_id'],
            ['members.id'],
            ondelete='RESTRICT',
        ),
        sa.ForeignKeyConstraint(
            ['renewed_by'],
            ['users.id'],
            ondelete='RESTRICT',
        ),
        sa.PrimaryKeyConstraint('id'),
    )
    with op.batch_alter_table('membership_renewals', schema=None) as batch_op:
        batch_op.create_index(
            batch_op.f('ix_membership_renewals_created_at'),
            ['created_at'],
            unique=False,
        )
        batch_op.create_index(
            batch_op.f('ix_membership_renewals_member_id'),
            ['member_id'],
            unique=False,
        )
        batch_op.create_index(
            batch_op.f('ix_membership_renewals_renewed_by'),
            ['renewed_by'],
            unique=False,
        )


def downgrade():
    with op.batch_alter_table('membership_renewals', schema=None) as batch_op:
        batch_op.drop_index(batch_op.f('ix_membership_renewals_renewed_by'))
        batch_op.drop_index(batch_op.f('ix_membership_renewals_member_id'))
        batch_op.drop_index(batch_op.f('ix_membership_renewals_created_at'))

    op.drop_table('membership_renewals')
