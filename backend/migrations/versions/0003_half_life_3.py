"""Use Half-Life 3 as the secret demonstration resource."""

import sqlalchemy as sa
from alembic import op


revision = "0003_half_life_3"
down_revision = "0002_steam_library"
branch_labels = None
depends_on = None

resources = sa.table(
    "resources",
    sa.column("title", sa.String),
    sa.column("classification", sa.Integer),
    sa.column("content", sa.String),
)


def upgrade():
    op.execute(
        resources.update()
        .where(
            resources.c.title == "Half-Life: Alyx — Steamworks",
            resources.c.classification == 3,
        )
        .values(
            title="Half-Life 3 — закрытая сборка",
            content="Секретные материалы Half-Life 3. Учебный пакет содержит план проверки закрытой сборки, список тестовых уровней и порядок подготовки релиза в Steamworks. Материал доступен только при секретном допуске.",
        )
    )


def downgrade():
    op.execute(
        resources.update()
        .where(
            resources.c.title == "Half-Life 3 — закрытая сборка",
            resources.c.classification == 3,
        )
        .values(
            title="Half-Life: Alyx — Steamworks",
            content="Закрытый раздел Steamworks для Half-Life: Alyx. Демонстрационный план релиза включает подготовку сборки, проверку депо и согласование выдачи ключей. Материал доступен только при секретном допуске.",
        )
    )
