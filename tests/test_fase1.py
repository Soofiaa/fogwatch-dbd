"""Fase 1: parser de notas oficiales y tarjeta de parche, sin red."""
from fogwatch import tarjetas
from fogwatch.parches import correcciones, parsear_articulo

ARTICULO = {
    "id": 1,
    "title": "10.3.2 | Patch Notes",
    "html_url": "https://support.deadbydaylight.com/hc/en-us/articles/1",
    "created_at": "2026-12-04T11:43:41Z",
    "edited_at": "2026-12-15T17:19:21Z",
    "body": """
    <table><tr><td><strong>For Players On:</strong></td>
    <td>PC, PS5, Steam Deck <em>*see article</em></td></tr></table>
    <h2>Content</h2>
    <h3>Bone Chill Event</h3>
    <ul><li>Live until January 5, 2027 at 11:00 AM ET.</li></ul>
    <h3>Killer Updates</h3>
    <h4>The Terrifier</h4>
    <ul><li>Reduced Bag of Toys cooldown to 8s. <em>(was 10s)</em></li>
    <li>Endurance no longer prevents Torture.</li></ul>
    <h2>Bug Fixes</h2>
    <h3>Audio</h3><ul><li>Fixed a sound.</li><li>Fixed another.</li></ul>
    <h3>Perks</h3><ul><li>Fixed Dead Hard vaults.</li></ul>
    <h2>Known Issues</h2>
    <ul><li>Perks visible in Chaos Shuffle loadout.</li></ul>
    """,
}


def test_parseo():
    parche = parsear_articulo(ARTICULO)
    assert parche.version == "10.3.2"
    assert parche.plataformas == "PC, PS5, Steam Deck"
    assert correcciones(parche) == {"Audio": 2, "Perks": 1}


def test_tarjeta_es_localiza_nombres():
    tarjeta = tarjetas.tarjeta_parche(parsear_articulo(ARTICULO), "es")
    texto = str(tarjeta)
    assert "El Terrifier" in texto
    assert "Bolsa de juguetes" in texto
    assert "Resistencia" in texto
    assert "Problemas conocidos" in texto
    assert "Correcciones (3)" in texto


def test_tarjeta_eventos():
    tarjeta = tarjetas.tarjeta_eventos(parsear_articulo(ARTICULO), "es")
    assert "Frío en los Huesos" in tarjeta["description"]
