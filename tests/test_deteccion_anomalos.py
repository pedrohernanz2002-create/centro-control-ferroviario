import pandas as pd

from analisis import limite_anomalo, trenes_anomalos, resumen_anomalos


def hacer_flota(retrasos):
    """Tabla mínima de trenes: un código T<retraso> o N<posición> por cada retraso."""
    return pd.DataFrame({
        "trainCode": [f"T{r}" if r >= 25 else f"N{i}" for i, r in enumerate(retrasos)],
        "originName": "Madrid",
        "destinationName": "Valencia",
        "delayMinutes": retrasos,
    })


# 10 ceros, 10 dieces y 5 retrasos grandes: Q1 = 0, Q3 = 10, IQR = 10, límite = 25
RETRASOS_VARIOS = [0] * 10 + [10] * 10 + [100, 90, 40, 35, 31]


def test_limite_anomalo_con_valores_conocidos():
    # Q1 = 10, Q3 = 30, IQR = 20 -> 30 + 1,5 * 20 = 60
    retrasos = pd.Series([0, 10, 20, 30, 40])
    assert limite_anomalo(retrasos) == 60


def test_trenes_anomalos_devuelve_solo_los_que_superan_el_limite():
    # Q1 = 0, Q3 = 10, IQR = 10, límite = 25: solo 100 y 120 lo superan
    df = hacer_flota([0, 0, 0, 0, 10, 10, 10, 10, 100, 120])
    anomalos = trenes_anomalos(df)
    assert sorted(anomalos["delayMinutes"]) == [100, 120]


def test_si_todos_van_a_tiempo_no_hay_anomalos():
    df = hacer_flota([0, 0, 0, 0, 0])
    assert len(trenes_anomalos(df)) == 0


def test_resumen_sin_anomalos_lo_dice():
    df = hacer_flota([0, 0, 0, 0, 0])
    assert "No hay trenes con retraso anómalo" in resumen_anomalos(df)


def test_resumen_cuenta_los_anomalos_y_nombra_al_peor():
    texto = resumen_anomalos(hacer_flota(RETRASOS_VARIOS))
    assert "Hay 5 trenes con retraso anómalo" in texto
    assert "Mayor retraso: tren T100" in texto


def test_resumen_ordena_de_mayor_a_menor_y_pone_el_nivel():
    texto = resumen_anomalos(hacer_flota(RETRASOS_VARIOS))
    assert texto.index("T100") < texto.index("T90") < texto.index("T40")
    assert "Tren T100 (Madrid -> Valencia): 100 min, gravedad grave" in texto
    assert "Tren T40 (Madrid -> Valencia): 40 min, gravedad media" in texto


def test_resumen_lista_por_defecto_solo_3_trenes():
    texto = resumen_anomalos(hacer_flota(RETRASOS_VARIOS))
    assert texto.count("- Tren ") == 3
    assert "T35" not in texto


def test_resumen_respeta_el_maximo_pedido():
    texto = resumen_anomalos(hacer_flota(RETRASOS_VARIOS), maximo=2)
    assert texto.count("- Tren ") == 2