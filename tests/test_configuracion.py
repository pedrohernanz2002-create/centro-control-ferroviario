from pathlib import Path

import pytest

import configuracion
from configuracion import leer_entero


def test_sin_variable_usa_el_valor_por_defecto(monkeypatch):
    monkeypatch.delenv("PRUEBA_NUMERO", raising=False)
    assert leer_entero("PRUEBA_NUMERO", 60) == 60


def test_la_variable_de_entorno_cambia_el_valor(monkeypatch):
    monkeypatch.setenv("PRUEBA_NUMERO", "30")
    assert leer_entero("PRUEBA_NUMERO", 60) == 30  # el texto "30" pasa a número


def test_un_valor_que_no_es_numero_da_error_al_arrancar(monkeypatch):
    monkeypatch.setenv("PRUEBA_NUMERO", "mucho")
    with pytest.raises(ValueError, match="PRUEBA_NUMERO"):
        leer_entero("PRUEBA_NUMERO", 60)


def test_las_rutas_no_dependen_de_la_carpeta_desde_la_que_se_lanza():
    assert Path(configuracion.RUTA_CHROMA).is_absolute()
    assert configuracion.CARPETA_DOCS.is_absolute()
    assert configuracion.CARPETA_CAPTURAS.is_absolute()
