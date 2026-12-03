"""Fono nuotraukos: kasdienė kaita, failai, autorių ir licencijų nurodymas puslapiuose."""
import os
from datetime import date, timedelta

import pytest

from services.fono_nuotraukos import FONO_NUOTRAUKOS, MOKYKLOS_NUOTRAUKA, dienos_fonas

STATIC = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "static")

pytestmark = pytest.mark.integration


class TestNuotraukuDuomenys:
    def test_visi_failai_yra(self):
        for nuotrauka in (MOKYKLOS_NUOTRAUKA, *FONO_NUOTRAUKOS):
            kelias = os.path.join(STATIC, *nuotrauka.failas.split("/"))
            assert os.path.isfile(kelias), nuotrauka.failas
            with open(kelias, "rb") as f:
                antraste = f.read(12)
            assert antraste[:4] == b"RIFF" and antraste[8:12] == b"WEBP", nuotrauka.failas

    def test_licencija_reikalauja_autoriaus_ir_saltinio(self):
        for nuotrauka in (MOKYKLOS_NUOTRAUKA, *FONO_NUOTRAUKOS):
            assert nuotrauka.autorius and nuotrauka.pavadinimas
            assert nuotrauka.licencija.startswith("CC BY")
            assert nuotrauka.licencijos_nuoroda.startswith("https://creativecommons.org/licenses/")
            assert nuotrauka.saltinis.startswith("https://commons.wikimedia.org/wiki/File:")

    def test_kasdien_kita_nuotrauka(self):
        pradzia = date(2026, 12, 3)
        dienos = [dienos_fonas(pradzia + timedelta(days=i)) for i in range(len(FONO_NUOTRAUKOS))]
        assert set(dienos) == set(FONO_NUOTRAUKOS)
        assert dienos_fonas(pradzia) == dienos_fonas(pradzia + timedelta(days=len(FONO_NUOTRAUKOS)))

    def test_be_datos_naudojama_siandiena(self):
        assert dienos_fonas() in FONO_NUOTRAUKOS


class TestPuslapiai:
    def test_prisijungimas_rodo_mokyklos_nuotrauka_be_bendro_fono(self, client):
        html = client.get("/login").get_data(as_text=True)
        assert "/static/img/fonas/mokykla.webp" in html
        assert "Dombrelis" in html and "CC BY-SA 3.0" in html
        assert "sumažinta" not in html  # techninio pakeitimo (sumažinimo) nurodyti nereikia
        assert "fono-nuotrauka" not in html
        assert "su-fonu" not in html

    def test_sistemos_puslapyje_dienos_fonas_ir_autorius(self, prisijunges_admin):
        fonas = dienos_fonas()
        html = prisijunges_admin.get("/dashboard").get_data(as_text=True)
        assert 'class="fono-nuotrauka su-sonine"' in html
        assert f"/static/{fonas.failas}" in html
        assert "su-fonu" in html and 'class="turinys ' in html
        assert "Fonas pagal nuotrauką:" in html and fonas.autorius in html and fonas.licencija in html
        assert "sulieta" not in html  # pakeitimų sąrašas eilutėje nerodomas

    def test_tevu_portale_irgi_fonas(self, prisijunges_tevas):
        html = prisijunges_tevas.get("/tevams/").get_data(as_text=True)
        assert f"/static/{dienos_fonas().failas}" in html
        assert "Fonas pagal nuotrauką:" in html

    def test_klaidos_puslapis_neprisijungus_su_fonu(self, client):
        r = client.get("/tokio-puslapio-nera")
        html = r.get_data(as_text=True)
        assert r.status_code == 404
        assert 'class="fono-nuotrauka"' in html
        assert "Fonas pagal nuotrauką:" in html
        assert "bg-slate-50 dark:bg-slate-950 p-4" not in html

    def test_nuotrauka_is_savo_serverio_ir_csp_nekeistas(self, client):
        r = client.get("/static/img/fonas/fonas-mokykla.webp")
        assert r.status_code == 200
        assert r.mimetype == "image/webp"
        assert "img-src 'self' data: blob:" in client.get("/login").headers["Content-Security-Policy"]
