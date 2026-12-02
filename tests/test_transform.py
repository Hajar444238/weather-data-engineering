from src.transform import periode


# --- Un cas typique par période ---

def test_periode_matin():
    assert periode(8) == "matin"


def test_periode_apres_midi():
    assert periode(14) == "apres-midi"


def test_periode_soir():
    assert periode(20) == "soir"


def test_periode_nuit():
    assert periode(2) == "nuit"


# --- Les limites entre deux périodes ---

def test_limite_nuit_matin():
    assert periode(5) == "nuit"
    assert periode(6) == "matin"


def test_limite_matin_apres_midi():
    assert periode(11) == "matin"
    assert periode(12) == "apres-midi"


def test_limite_apres_midi_soir():
    assert periode(17) == "apres-midi"
    assert periode(18) == "soir"


def test_limite_soir_nuit():
    # À ajuster selon ton code : dernière heure du soir / première heure de la nuit
    assert periode(21) == "soir"
    assert periode(22) == "nuit"


# --- Les bornes de la journée ---

def test_bornes_de_la_journee():
    assert periode(0) == "nuit"
    assert periode(23) == "nuit"