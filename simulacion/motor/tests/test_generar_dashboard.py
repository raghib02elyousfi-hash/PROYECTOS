import pytest
from simulacion.motor.generar_dashboard import generar_dashboard_html


def estado_base():
    return {
        "calendario": {"fecha_simulada": "2027-01-04", "semana_numero": 1},
        "economia": {"dinero_disponible": 4321, "deudas": 0, "ingresos_mensuales": [], "gastos_mensuales": 1100},
        "tiempo": {
            "horas_libres_semana": 10,
            "trabajo": {"empresa": "Nippon Express", "puesto": "Team leader", "horas_semana": 40, "estado": "activo"},
            "master": {"nombre": "Máster en PRL", "fecha_fin": "2027-09-30", "horas_semana": 6},
            "atletismo": {"rol": "Coordinación", "horas_semana": 6},
        },
        "personal": {"energia": 70, "estres": 30, "reputacion_construccion": 0, "contactos": [], "formacion": [], "conocimiento_construccion": "nulo"},
        "empresa": None,
        "historial_eventos": [],
    }


def test_incluye_dinero_disponible_positivo():
    estado = estado_base()
    estado["economia"]["dinero_disponible"] = 4321
    html = generar_dashboard_html(estado)
    assert "4321" in html


def test_incluye_dinero_disponible_negativo():
    estado = estado_base()
    estado["economia"]["dinero_disponible"] = -350
    html = generar_dashboard_html(estado)
    assert "-350" in html


def test_incluye_fecha_y_semana():
    estado = estado_base()
    estado["calendario"] = {"fecha_simulada": "2027-03-15", "semana_numero": 11}
    html = generar_dashboard_html(estado)
    assert "2027-03-15" in html
    assert "Semana 11" in html


def test_empresa_none_indica_que_no_hay_empresa_todavia():
    estado = estado_base()
    estado["empresa"] = None
    html = generar_dashboard_html(estado)
    assert "Sin empresa todavía" in html


def test_empresa_cerrada_se_muestra_como_cerrada():
    estado = estado_base()
    estado["empresa"] = {"estado": "cerrada", "forma_legal": "autónomo", "proyectos": [], "empleados": [], "cuentas": {"caja": 0, "deudas": 500}}
    html = generar_dashboard_html(estado)
    assert "Empresa cerrada" in html


def test_historial_largo_muestra_solo_ultimos_5():
    estado = estado_base()
    estado["historial_eventos"] = [{"semana": i, "resumen": f"Evento {i}"} for i in range(1, 9)]
    html = generar_dashboard_html(estado)
    assert "Evento 1" not in html
    assert "Evento 4" in html
    assert "Evento 8" in html


def test_master_fecha_fin_pasada_se_muestra_como_finalizado():
    estado = estado_base()
    estado["calendario"] = {"fecha_simulada": "2027-10-01", "semana_numero": 40}
    estado["tiempo"]["master"]["fecha_fin"] = "2027-09-30"
    html = generar_dashboard_html(estado)
    assert "Máster finalizado" in html


def test_falta_campo_requerido_lanza_valueerror():
    estado = estado_base()
    del estado["economia"]
    with pytest.raises(ValueError) as exc_info:
        generar_dashboard_html(estado)
    assert "economia" in str(exc_info.value)
