"""Added password, image, and other necessary columns

Revision ID: 0003
Revises: 0002
Create Date: 2025-03-10 19:29:49.770725

"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = "0003"
down_revision: Union[str, None] = "0002"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Adding new columns
    op.add_column(
        "users",
        sa.Column("uuid", sa.UUID(), nullable=False, unique=True, primary_key=True),
        schema="starwards",
    )
    op.add_column(
        "users",
        sa.Column("first_name", sa.String(length=150), nullable=False),
        schema="starwards",
    )
    op.add_column(
        "users",
        sa.Column("last_name", sa.String(length=150), nullable=False),
        schema="starwards",
    )
    op.add_column(
        "users",
        sa.Column("username", sa.String(length=150), nullable=False),
        schema="starwards",
    )
    op.add_column(
        "users",
        sa.Column("company", sa.String(length=150), nullable=False),
        schema="starwards",
    )
    op.add_column(
        "users",
        sa.Column("password", sa.String(length=128), nullable=False),
        schema="starwards",
    )
    op.add_column(
        "users",
        sa.Column("last_login", sa.DateTime(timezone=True), nullable=True),
        schema="starwards",
    )
    op.add_column(
        "users",
        sa.Column("is_superuser", sa.Boolean(), nullable=False),
        schema="starwards",
    )
    op.add_column(
        "users",
        sa.Column("user_image", sa.String(length=1048), nullable=True),
        schema="starwards",
    )

    # Dropping old indexes
    op.drop_index("ix_starwards_users_id", table_name="users", schema="starwards")
    op.drop_index("ix_starwards_users_name", table_name="users", schema="starwards")

    # Creating new indexes
    op.create_index(
        "idx_user_on_email_username",
        "users",
        ["email", "username"],
        unique=False,
        schema="starwards",
    )

    # ✅ Creating a partial index with autocommit to avoid transaction issues
    conn = op.get_bind()  # Get database connection
    conn.execute(sa.text("COMMIT"))  # End the current transaction
    conn.execute(
        sa.text(
            """
        CREATE INDEX CONCURRENTLY idx_user_partial_on_email_not_deleted
        ON starwards.users (email, is_deleted)
        WHERE is_deleted IS false;
    """
        )
    )

    # Creating unique constraints
    op.create_unique_constraint("uq_users_uuid", "users", ["uuid"], schema="starwards")
    op.create_unique_constraint(
        "uq_users_username", "users", ["username"], schema="starwards"
    )

    # Dropping old column
    op.drop_column("users", "name", schema="starwards")


def downgrade() -> None:
    # Adding back the 'name' column
    op.add_column(
        "users",
        sa.Column("name", sa.VARCHAR(), autoincrement=False, nullable=True),
        schema="starwards",
    )

    # Dropping unique constraints
    op.drop_constraint("uq_users_uuid", "users", schema="starwards", type_="unique")
    op.drop_constraint("uq_users_username", "users", schema="starwards", type_="unique")

    # ✅ Dropping index with autocommit
    conn = op.get_bind()
    conn.execute(sa.text("COMMIT"))  # End transaction before running DROP INDEX
    conn.execute(
        sa.text(
            "DROP INDEX CONCURRENTLY IF EXISTS idx_user_partial_on_email_not_deleted;"
        )
    )

    # Dropping indexes
    op.drop_index("idx_user_on_email_username", table_name="users", schema="starwards")

    # Recreating old indexes
    op.create_index(
        "ix_starwards_users_name", "users", ["name"], unique=False, schema="starwards"
    )
    op.create_index(
        "ix_starwards_users_id", "users", ["id"], unique=False, schema="starwards"
    )

    # Dropping added columns
    op.drop_column("users", "user_image", schema="starwards")
    op.drop_column("users", "is_superuser", schema="starwards")
    op.drop_column("users", "last_login", schema="starwards")
    op.drop_column("users", "password", schema="starwards")
    op.drop_column("users", "company", schema="starwards")
    op.drop_column("users", "username", schema="starwards")
    op.drop_column("users", "last_name", schema="starwards")
    op.drop_column("users", "first_name", schema="starwards")
    op.drop_column("users", "uuid", schema="starwards")
