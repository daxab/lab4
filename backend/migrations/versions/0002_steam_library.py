"""Use Steam library examples for mandatory access."""

import sqlalchemy as sa
from alembic import op


revision = "0002_steam_library"
down_revision = "0001_archive"
branch_labels = None
depends_on = None

resources = sa.table(
    "resources",
    sa.column("title", sa.String),
    sa.column("classification", sa.Integer),
    sa.column("content", sa.String),
)

# Update the original examples while preserving user-created resources.
examples = [
    (
        0,
        "Сводка экспедиции",
        "Группа прибыла на станцию «Север». Связь со штабом установлена, метеонаблюдения идут по плану.",
        "Portal 2 — сообщество",
        "Открытый раздел сообщества Portal 2. Здесь доступны обсуждения головоломок, руководства и подборки пользовательских камер. Доступ разрешён для всех зарегистрированных игроков.",
    ),
    (
        1,
        "Журнал станции",
        "Резервная антенна введена в работу. Следующий сеанс связи запланирован на 06:00.",
        "Counter-Strike 2 — тестовая ветка",
        "Внутренняя тестовая ветка Counter-Strike 2. План проверки включает подбор матча, загрузку карты и сетевую синхронизацию. Материалы доступны участникам тестирования с внутренним допуском и выше.",
    ),
    (
        2,
        "Карта маршрута",
        "Исследовательская группа перейдёт к сектору Б. Полевые записи переданы руководителю смены.",
        "Dota 2 — закрытое обновление",
        "Конфиденциальные материалы учебного обновления Dota 2. Пакет содержит план тестирования интерфейса героя и отчёт о совместимости предметов. Доступ разрешён при конфиденциальном или секретном допуске.",
    ),
    (
        3,
        "Протокол «Полярная ночь»",
        "Оригиналы отчётов переданы в центральный архив. Доступ подтверждён для старшего руководителя экспедиции.",
        "Half-Life: Alyx — Steamworks",
        "Закрытый раздел Steamworks для Half-Life: Alyx. Демонстрационный план релиза включает подготовку сборки, проверку депо и согласование выдачи ключей. Материал доступен только при секретном допуске.",
    ),
]


def upgrade():
    for level, old_title, old_content, title, content in examples:
        op.execute(
            resources.update()
            .where(resources.c.title == old_title, resources.c.classification == level)
            .values(title=title, content=content)
        )


def downgrade():
    for level, old_title, old_content, title, content in examples:
        op.execute(
            resources.update()
            .where(resources.c.title == title, resources.c.classification == level)
            .values(title=old_title, content=old_content)
        )
