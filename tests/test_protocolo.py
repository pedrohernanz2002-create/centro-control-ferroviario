from protocolo import pasos_por_nivel

SECCIONES = {
    "2. Niveles de gravedad": (
        "2. Niveles de gravedad\n"
        "2.1. Leve: retraso anómalo de menos de 30 minutos.\n"
        "2.2. Media: retraso de 30 a 59 minutos.\n"
        "2.3. Grave: retraso de 60 minutos o más. A partir de este umbral la normativa "
        "de derechos de los viajeros prevé reembolso, cambio de ruta y asistencia."
    ),
    "3. Pasos para la persona operadora": (
        "3. Pasos para la persona operadora\n"
        "3.1. Comprobar que el dato es reciente. Si la última posición del tren tiene más "
        "de unos minutos de antigüedad, no actuar y esperar la siguiente actualización.\n"
        "3.2. Comprobar si el retraso se mantiene o crece respecto a las capturas anteriores. "
        "Un retraso que crece pide más atención que uno que se estabiliza.\n"
        "3.3. Mirar el trayecto del tren y la próxima parada para estimar a qué hora llegará.\n"
        "3.4. Comprobar si hay otros trenes del mismo corredor, en uno u otro sentido, con "
        "retraso anómalo. Si los hay, pasar al protocolo de incidencia que afecta a varios servicios."
    ),
    "4. Información a los viajeros": (
        "4. Información a los viajeros\n"
        "4.1. En cuanto se confirme el retraso, informar de la situación y de la hora estimada "
        "de llegada, y actualizar la información si cambia.\n"
        "4.2. En los retrasos graves, informar también de las opciones del viajero: reembolso, "
        "cambio de ruta o viaje en otra fecha, y de la asistencia que corresponda."
    ),
    "5. Escalado": (
        "5. Escalado\n"
        "5.1. Retraso leve: registrar y vigilar.\n"
        "5.2. Retraso medio: avisar a la persona responsable del turno.\n"
        "5.3. Retraso grave, o retraso medio que sigue creciendo en dos capturas seguidas: "
        "avisar a la persona responsable y preparar la comunicación a los viajeros."
    ),
    "6. Límites del asistente": (
        "6. Límites del asistente\n"
        "6.1. El asistente solo puede proponer acciones y explicar su fuente."
    ),
}


def test_media_da_nivel_pasos_y_aviso_al_responsable():
    texto = pasos_por_nivel("media", SECCIONES)
    assert "- 2.2. Media: retraso de 30 a 59 minutos." in texto
    assert "- 5.2. Retraso medio: avisar a la persona responsable del turno." in texto
    assert "- 5.3." in texto
    assert "2.1." not in texto
    assert "5.1." not in texto
    assert "Información a los viajeros" not in texto


def test_los_cuatro_pasos_del_operador_salen_siempre_y_tal_cual():
    paso = (
        "- 3.1. Comprobar que el dato es reciente. Si la última posición del tren tiene más "
        "de unos minutos de antigüedad, no actuar y esperar la siguiente actualización."
    )
    for nivel in ["leve", "media", "grave"]:
        texto = pasos_por_nivel(nivel, SECCIONES)
        assert paso in texto
        for apartado in ["- 3.2.", "- 3.3.", "- 3.4."]:
            assert apartado in texto


def test_leve_solo_pide_registrar_y_vigilar():
    texto = pasos_por_nivel("leve", SECCIONES)
    assert "- 5.1. Retraso leve: registrar y vigilar." in texto
    assert "5.2." not in texto
    assert "5.3." not in texto


def test_grave_incluye_informacion_a_viajeros_y_escalado_grave():
    texto = pasos_por_nivel("grave", SECCIONES)
    assert "- 2.3. Grave" in texto
    assert "- 4.1." in texto
    assert "- 4.2." in texto
    assert "- 5.3." in texto
    assert "5.2." not in texto


def test_las_fuentes_son_solo_las_secciones_usadas():
    media = pasos_por_nivel("media", SECCIONES).split("Fuentes consultadas:")[1]
    grave = pasos_por_nivel("grave", SECCIONES).split("Fuentes consultadas:")[1]
    assert media.count("\n- ") == 3
    assert grave.count("\n- ") == 4
    assert "Límites del asistente" not in grave


def test_sin_secciones_dice_que_no_tiene_informacion():
    texto = pasos_por_nivel("media", {})
    assert texto.startswith("No tengo información suficiente")