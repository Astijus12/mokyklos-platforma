"""Kvietimo į tėvų portalą tema – mokyklos pavadinimas kilmininko linksniu.

Migracijos 0005 tema „Kvietimas prisijungti prie {{ mokykla.pavadinimas }} tėvų portalo“
mokyklos pavadinimą rodė vardininku („…prie Noriūnų Jono Černiaus mokykla tėvų portalo“).
Šablonams pridėtas kintamasis mokykla.kilmininkas (MOKYKLOS_PAVADINIMAS_KILMININKAS).
Keičiama tik numatytoji tema – administratoriaus pakeista tema paliekama.

Revision ID: 0008
Revises: 0007
Create Date: 2026-11-29 13:00:00
"""
from datetime import datetime, timezone

from alembic import op
import sqlalchemy as sa


revision = "0008"
down_revision = "0007"
branch_labels = None
depends_on = None

pranesimu_sablonai = sa.table(
    "pranesimu_sablonai",
    sa.column("kodas", sa.String), sa.column("tema", sa.String), sa.column("atnaujinta", sa.DateTime),
)

KODAS = "tevo_kvietimas"
SENA_TEMA = "Kvietimas prisijungti prie {{ mokykla.pavadinimas }} tėvų portalo"
NAUJA_TEMA = "Kvietimas prisijungti prie {{ mokykla.kilmininkas }} tėvų portalo"


def _pakeisti_tema(is_temos, i_tema):
    op.get_bind().execute(
        pranesimu_sablonai.update()
        .where(pranesimu_sablonai.c.kodas == KODAS, pranesimu_sablonai.c.tema == is_temos)
        .values(tema=i_tema, atnaujinta=datetime.now(timezone.utc).replace(tzinfo=None))
    )


def upgrade():
    _pakeisti_tema(SENA_TEMA, NAUJA_TEMA)


def downgrade():
    _pakeisti_tema(NAUJA_TEMA, SENA_TEMA)
