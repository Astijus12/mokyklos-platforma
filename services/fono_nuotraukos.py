"""Fono nuotraukos – Noriūnų vaizdai iš Wikimedia Commons.

Sistemos fone kasdien (Vilniaus laiku) rodoma kita nuotrauka, prisijungimo puslapyje –
visada mokyklos pastatas. Nuotraukų licencijos (CC BY, CC BY-SA) reikalauja nurodyti
autorių, licenciją ir atliktus pakeitimus, todėl šie duomenys rodomi puslapio apačioje.
Šaltiniai ir pakeitimai aprašyti static/img/fonas/SALTINIAI.md.
"""
from dataclasses import dataclass
from datetime import date, datetime
from zoneinfo import ZoneInfo

LAIKO_JUOSTA = ZoneInfo("Europe/Vilnius")


@dataclass(frozen=True)
class Nuotrauka:
    failas: str               # kelias static/ kataloge
    pavadinimas: str
    autorius: str
    licencija: str
    licencijos_nuoroda: str
    saltinis: str             # nuotraukos puslapis Wikimedia Commons
    pakeitimai: str = ""      # ką pakeitėme (licencija reikalauja tai nurodyti)
    pozicija: str = "center"  # CSS background-position: kuri nuotraukos dalis matoma


_MOKYKLA = {
    "pavadinimas": "Noriūnų Jono Černiaus mokykla",
    "autorius": "Dombrelis",
    "licencija": "CC BY-SA 3.0",
    "licencijos_nuoroda": "https://creativecommons.org/licenses/by-sa/3.0/",
    "saltinis": "https://commons.wikimedia.org/wiki/File:"
                "Kupi%C5%A1kio_rajono_Nori%C5%ABn%C5%B3_Jono_%C4%8Ceriniaus_pagrindin%C4%97_mokykla.jpg",
}

# Prisijungimo puslapiui – ryški nuotrauka
MOKYKLOS_NUOTRAUKA = Nuotrauka(failas="img/fonas/mokykla.webp", pakeitimai="sumažinta", **_MOKYKLA)

# Sistemos fonui – sumažintos ir šiek tiek sulietos, kad ant jų lengviau skaityti tekstą
FONO_NUOTRAUKOS = (
    Nuotrauka(failas="img/fonas/fonas-mokykla.webp", pakeitimai="sumažinta, sulieta",
              pozicija="50% 45%", **_MOKYKLA),
    Nuotrauka(failas="img/fonas/fonas-pienes.webp", pavadinimas="Noriūnai pavasarį",
              autorius="JJ Jones", licencija="CC BY 3.0",
              licencijos_nuoroda="https://creativecommons.org/licenses/by/3.0/",
              saltinis="https://commons.wikimedia.org/wiki/File:"
                       "Nori%C5%ABnai,_Lithuania_-_panoramio_(2).jpg",
              pakeitimai="sumažinta, sulieta"),
    Nuotrauka(failas="img/fonas/fonas-tvenkinys.webp", pavadinimas="Noriūnų tvenkinys",
              autorius="Obivan Kenobi", licencija="CC BY-SA 4.0",
              licencijos_nuoroda="https://creativecommons.org/licenses/by-sa/4.0/",
              saltinis="https://commons.wikimedia.org/wiki/File:Nori%C5%ABn%C5%B3_tvenkinys.jpg",
              pakeitimai="apkarpyta, sumažinta, sulieta"),
)


def dienos_fonas(diena: date | None = None) -> Nuotrauka:
    """Šios dienos fono nuotrauka: kiekvieną dieną (Vilniaus laiku) – kita iš FONO_NUOTRAUKOS."""
    if diena is None:
        diena = datetime.now(LAIKO_JUOSTA).date()
    return FONO_NUOTRAUKOS[diena.toordinal() % len(FONO_NUOTRAUKOS)]
