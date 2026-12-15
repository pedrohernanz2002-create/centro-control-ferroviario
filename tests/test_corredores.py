import pandas as pd

from analisis import corredores_afectados


def hacer_flota(trenes_con_retraso):
    """20 trenes normales (Madrid -> Valencia) y los trenes con retraso que se pidan.

    trenes_con_retraso: lista de (código, origen, destino, minutos).
    """
    filas = [("N%02d" % i, "Madrid", "Valencia", 0 if i < 10 else 10) for i in range(20)]
    filas += trenes_con_retraso
    return pd.DataFrame(filas, columns=["trainCode", "originName", "destinationName", "delayMinutes"])


TRENES = [
    ("T100", "Barcelona", "Portbou", 100),
    ("T90", "Portbou", "Barcelona", 90),
    ("T80", "Barcelona", "Portbou", 80),
    ("T70", "Sevilla", "Cadiz", 70),
]


def test_junta_los_dos_sentidos_del_mismo_corredor():
    texto = corredores_afectados(hacer_flota(TRENES))
    assert "Corredores con varios trenes anómalos: 1." in texto
    assert "- Barcelona <-> Portbou: 3 trenes anómalos, peor retraso 100 min (gravedad grave)" in texto


def test_lista_los_trenes_del_corredor_de_mayor_a_menor_retraso():
    texto = corredores_afectados(hacer_flota(TRENES))
    assert "Trenes: T100 (100 min), T90 (90 min), T80 (80 min)" in texto


def test_un_tren_anomalo_solo_no_forma_corredor():
    texto = corredores_afectados(hacer_flota(TRENES))
    assert "Sevilla" not in texto


def test_sin_corredores_lo_dice():
    texto = corredores_afectados(hacer_flota([("T100", "Barcelona", "Portbou", 100)]))
    assert "No hay corredores con varios trenes anómalos" in texto


def test_el_corredor_con_mas_trenes_va_primero():
    trenes = TRENES + [("T75", "Sevilla", "Cadiz", 75)]
    texto = corredores_afectados(hacer_flota(trenes))
    assert "Corredores con varios trenes anómalos: 2." in texto
    assert texto.index("Barcelona <-> Portbou") < texto.index("Cadiz <-> Sevilla")