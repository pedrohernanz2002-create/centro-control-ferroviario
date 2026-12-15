import sys
sys.path.append("src")

from analisis import nivel_gravedad


def test_nivel_leve():
    assert nivel_gravedad(10) == "leve"
    assert nivel_gravedad(29) == "leve"


def test_nivel_media():
    assert nivel_gravedad(30) == "media"
    assert nivel_gravedad(40) == "media"
    assert nivel_gravedad(59) == "media"


def test_nivel_grave():
    assert nivel_gravedad(60) == "grave"
    assert nivel_gravedad(120) == "grave"
    