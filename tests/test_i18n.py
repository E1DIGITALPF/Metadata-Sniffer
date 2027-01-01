from metadata_sniffer.i18n import load_catalog


def test_known_languages_load() -> None:
    english = load_catalog("en")
    spanish = load_catalog("es")
    portuguese = load_catalog("pt-BR")
    assert english["app_name"] == "Metadata Sniffer"
    assert spanish["start"] == "Iniciar extracción"
    assert portuguese["start"] == "Iniciar extração"


def test_unknown_language_falls_back_to_english() -> None:
    catalog = load_catalog("../../etc/passwd")
    assert catalog["start"] == "Start extraction"
