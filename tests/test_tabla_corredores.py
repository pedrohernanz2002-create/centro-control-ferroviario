import pandas as pd

from analisis import tabla_corredores, corredores_afectados, COLUMNAS_CORREDORES


def flota(retrasados, ceros=20):
    """Flota inventada: los trenes retrasados más 20 trenes puntuales en otras rutas.

    Con 20 retrasos de 0, Q1 = Q3 = 0, el IQR es 0 y el límite de anomalía es 0:
    son anómalos justo los trenes con retraso mayor que 0.
    """
    filas = [
        {"trainCode": codigo, "originName": origen, "destinationName": destino, "delayMinutes": minutos}
        for codigo, origen, destino, minutos in retrasados
    ]
    filas += [
        {"trainCode": f"9{i:04d}", "originName": f"Origen {i}", "destinationName": f"Destino {i}", "delayMinutes": 0}
        for i in range(ceros)
    ]
    return pd.DataFrame(filas)


def test_un_corredor_en_los_dos_sentidos():
    df = flota([
        ("00622", "Barcelona", "Vigo", 70),
        ("00621", "Vigo", "Barcelona", 65),
        ("15916", "Barcelona", "Portbou", 80),  # solo, no forma corredor
    ])
    tabla = tabla_corredores(df)
    assert len(tabla) == 1
    fila = tabla.iloc[0]
    assert fila["corredor"] == "Barcelona <-> Vigo"
    assert fila["trenes"] == 2
    assert fila["peor_retraso"] == 70
    assert fila["gravedad"] == "grave"
    assert fila["detalle"] == "00622 (70 min), 00621 (65 min)"


def test_primero_el_corredor_con_mas_trenes():
    df = flota([
        ("1", "Barcelona", "Figueres", 130),
        ("2", "Figueres", "Barcelona", 117),
        ("3", "Barcelona", "Vigo", 61),
        ("4", "Vigo", "Barcelona", 62),
        ("5", "Barcelona", "Vigo", 63),
    ])
    tabla = tabla_corredores(df)
    assert list(tabla["corredor"]) == ["Barcelona <-> Vigo", "Barcelona <-> Figueres"]
    assert list(tabla["trenes"]) == [3, 2]


def test_sin_trenes_anomalos_tabla_vacia():
    df = flota([])
    tabla = tabla_corredores(df)
    assert tabla.empty
    assert list(tabla.columns) == COLUMNAS_CORREDORES
    assert corredores_afectados(df) == "No hay corredores con varios trenes anómalos ahora mismo."


def test_el_texto_del_agente_sale_de_la_tabla():
    df = flota([
        ("00622", "Barcelona", "Vigo", 70),
        ("00621", "Vigo", "Barcelona", 65),
    ])
    assert corredores_afectados(df) == (
        "Corredores con varios trenes anómalos: 1.\n"
        "- Barcelona <-> Vigo: 2 trenes anómalos, peor retraso 70 min (gravedad grave). "
        "Trenes: 00622 (70 min), 00621 (65 min)\n"
    )