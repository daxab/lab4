"""Create users and archive resources."""

import sqlalchemy as sa
from alembic import op


revision = "0001_archive"
down_revision = None
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "users",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("login", sa.String(32), nullable=False),
        sa.Column("password_hash", sa.String(255), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("clearance", sa.Integer(), server_default="0", nullable=False),
        sa.UniqueConstraint("login", name="uq_users_login"),
        sa.CheckConstraint("clearance BETWEEN 0 AND 3", name="ck_users_clearance"),
    )
    resources = op.create_table(
        "resources",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("title", sa.String(100), nullable=False),
        sa.Column("classification", sa.Integer(), nullable=False),
        sa.Column("content", sa.String(600), nullable=False),
        sa.CheckConstraint("classification BETWEEN 0 AND 3", name="ck_resources_classification"),
    )
    op.bulk_insert(resources, [
        {"title": "Сводка экспедиции", "classification": 0, "content": "Группа прибыла на станцию «Север». Связь со штабом установлена, метеонаблюдения идут по плану."},
        {"title": "Журнал станции", "classification": 1, "content": "Резервная антенна введена в работу. Следующий сеанс связи запланирован на 06:00."},
        {"title": "Карта маршрута", "classification": 2, "content": "Исследовательская группа перейдёт к сектору Б. Полевые записи переданы руководителю смены."},
        {"title": "Протокол «Полярная ночь»", "classification": 3, "content": "Оригиналы отчётов переданы в центральный архив. Доступ подтверждён для старшего руководителя экспедиции."},
    ])


def downgrade():
    op.drop_table("resources")
    op.drop_table("users")
