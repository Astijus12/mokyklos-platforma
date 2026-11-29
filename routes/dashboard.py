"""Pagrindinis (Dashboard) puslapis su statistika ir diagramomis."""
from datetime import date, timedelta
from flask import Blueprint, render_template, redirect, url_for
from flask_login import current_user

from models import User, Klase, Mokinys, Diplomas, Skelbimas, Renginys
from routes.auth import personalas_required

dashboard_bp = Blueprint("dashboard", __name__)

# Rikiavimas pagal lietuvių abėcėlę: Č po C, Š po S, Ž po Z ir t. t.
_LT_ABECELE = str.maketrans({"ą": "a~", "č": "c~", "ę": "e~", "ė": "e~~", "į": "i~", "y": "i~~",
                             "š": "s~", "ų": "u~", "ū": "u~~", "ž": "z~"})


def _lt_raktas(tekstas):
    return (tekstas or "").lower().translate(_LT_ABECELE)


@dashboard_bp.route("/")
def root():
    if current_user.is_authenticated:
        if current_user.yra_tevas:
            return redirect(url_for("parents.dashboard"))
        return redirect(url_for("dashboard.index"))
    return redirect(url_for("auth.login"))


def _amziaus_grupe(mokinys, siandien):
    if not mokinys.gimimo_data:
        return "Nežinoma"
    amzius = siandien.year - mokinys.gimimo_data.year - (
        (siandien.month, siandien.day) < (mokinys.gimimo_data.month, mokinys.gimimo_data.day)
    )
    if amzius <= 10:
        return "6–10 m."
    elif amzius <= 13:
        return "11–13 m."
    elif amzius <= 16:
        return "14–16 m."
    else:
        return "17+ m."


@dashboard_bp.route("/dashboard")
@personalas_required
def index():
    # Mokytojas mato tik savo klasės (kurių jis vadovas) duomenis, administratorius – visos mokyklos
    visi_mokiniai = current_user.matomi_mokiniai().all()
    klases = current_user.matomos_klases().order_by(Klase.pavadinimas).all()
    siandien = date.today()
    # VGK atvejai – visos mokyklos, bet kortelę mato tik komisijos nariai ir administratorius
    vgk_mokiniai = Mokinys.query.all() if current_user.gali_matyti_vgk else []

    statistika = {
        "vartotoju": User.query.count(),
        "klasiu": len(klases),
        "mokiniu": len(visi_mokiniai),
        "diplomu": Diplomas.query.count(),
        "skelbimu": Skelbimas.query.count(),
        "autobusas": sum(1 for m in visi_mokiniai if m.mokyklos_autobusas),
        "geroves_komisija": sum(1 for m in vgk_mokiniai if m.geroves_komisija),
        "tevu": User.query.filter_by(role="tevas").count(),
    }

    klasiu_diagrama = {
        "pavadinimai": [k.pavadinimas for k in klases],
        "mokiniu_skaiciai": [k.mokiniu_skaicius for k in klases],
    }

    autobuso_diagrama = {
        "naudoja": statistika["autobusas"],
        "nenaudoja": statistika["mokiniu"] - statistika["autobusas"],
    }

    amziaus_grupes = {}
    for m in visi_mokiniai:
        g = _amziaus_grupe(m, siandien)
        amziaus_grupes[g] = amziaus_grupes.get(g, 0) + 1

    amziaus_tvarka = ["6–10 m.", "11–13 m.", "14–16 m.", "17+ m.", "Nežinoma"]
    amziaus_diagrama = {
        "pavadinimai": [g for g in amziaus_tvarka if g in amziaus_grupes],
        "skaiciai": [amziaus_grupes[g] for g in amziaus_tvarka if g in amziaus_grupes],
    }

    paskutiniai_diplomai = (
        Diplomas.query.order_by(Diplomas.ikeltas.desc()).limit(5).all()
    )
    paskutiniai_skelbimai = (
        Skelbimas.query.order_by(Skelbimas.sukurtas.desc()).limit(3).all()
    )

    # Mokytojo pradžia: vietoj visos mokyklos diagramų – jo klasės mokiniai ir artimiausi renginiai
    mokytojo_duomenys = None
    if not current_user.yra_administratorius:
        renginiai = Renginys.query.filter(Renginys.pradzios_data >= siandien)
        mokytojo_duomenys = {
            "klases": ", ".join(k.pavadinimas for k in klases),
            "mokiniai": sorted(visi_mokiniai, key=lambda m: (_lt_raktas(m.pavarde), _lt_raktas(m.vardas)))[:8],
            "tevu_portale": sum(1 for m in visi_mokiniai if m.tevai.count()),
            "renginiai": renginiai.order_by(Renginys.pradzios_data, Renginys.pradzios_laikas).limit(5).all(),
            "renginiu_30d": renginiai.filter(Renginys.pradzios_data <= siandien + timedelta(days=30)).count(),
        }

    return render_template(
        "dashboard.html",
        statistika=statistika,
        klasiu_diagrama=klasiu_diagrama,
        autobuso_diagrama=autobuso_diagrama,
        amziaus_diagrama=amziaus_diagrama,
        paskutiniai_diplomai=paskutiniai_diplomai,
        paskutiniai_skelbimai=paskutiniai_skelbimai,
        mokytojo_duomenys=mokytojo_duomenys,
        klases=klases[:6],
    )
