from fogwatch import codigos, limites, tarjetas


def test_limite_pesado_bloquea_spam():
    lim = limites.Limitador()
    for i in range(5):
        assert lim.permitir(1, "estadisticas", ahora=float(i)) == 0
    assert lim.permitir(1, "estadisticas", ahora=5.0) > 0
    # otra persona no se ve afectada
    assert lim.permitir(2, "estadisticas", ahora=5.0) == 0
    # pasada la ventana, puede de nuevo
    assert lim.permitir(1, "estadisticas", ahora=61.0) == 0


def test_codigo_con_imagen_oficial():
    c = codigos.buscar("SCOOBY")
    tarjeta = tarjetas.tarjeta_codigo(c, "es")
    assert tarjeta["image"]["url"].startswith("https://cdn.bsky.app/")
