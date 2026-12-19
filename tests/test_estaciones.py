from estaciones import COLOR_ESTACION, cargar_estaciones

CSV = (
    "CODIGO,DESCRIPCION,LATITUD,LONGITUD\n"
    "01003,ARAHAL,37.268081,-5.548514\n"
    "87000,LYON PART DIEU,45.760586,4.859422\n"
    "60000,MADRID,40.406,-3.690\n"
    "99999,SIN COORDENADAS,,\n"
)


def preparar(tmp_path):
    ruta = tmp_path / "estaciones.csv"
    ruta.write_text(CSV, encoding="utf-8")
    return cargar_estaciones(ruta)


def test_solo_quedan_las_estaciones_de_espana(tmp_path):
    estaciones = preparar(tmp_path)
    assert list(estaciones["DESCRIPCION"]) == ["ARAHAL", "MADRID"]


def test_el_codigo_conserva_el_cero_inicial(tmp_path):
    estaciones = preparar(tmp_path)
    assert estaciones["CODIGO"].iloc[0] == "01003"


def test_tiene_las_columnas_que_usa_el_mapa(tmp_path):
    estaciones = preparar(tmp_path)
    for columna in ["latitude", "longitude", "color", "size"]:
        assert columna in estaciones.columns
    assert (estaciones["color"] == COLOR_ESTACION).all()
