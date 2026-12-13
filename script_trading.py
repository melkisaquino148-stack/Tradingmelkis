"""
Módulo de cálculos puros para análisis financiero e indicadores técnicos.
No depende de rutas HTTP, base de datos ni navegador.
"""

from dataclasses import dataclass
from math import sqrt
from typing import Optional


@dataclass(frozen=True)
class Vela:
    """Representa una vela OHLCV con marca de tiempo en milisegundos."""
    timestamp_ms: int
    apertura: float
    maximo: float
    minimo: float
    cierre: float
    volumen: float


def validar_vela(vela: Vela) -> bool:
    """Verifica que los precios y marca de tiempo de una vela sean consistentes."""
    if vela.timestamp_ms <= 0 or vela.volumen < 0:
        return False
    if vela.maximo < max(vela.apertura, vela.cierre, vela.minimo):
        return False
    if vela.minimo > min(vela.apertura, vela.cierre, vela.maximo):
        return False
    return True


def calcular_sma(cierres: list[float], periodo: int) -> list[Optional[float]]:
    """Calcula la Media Móvil Simple (SMA)."""
    if periodo <= 0:
        raise ValueError("El período debe ser mayor que 0.")
    resultado: list[Optional[float]] = []
    for i in range(len(cierres)):
        if i + 1 < periodo:
            resultado.append(None)
        else:
            ventana = cierres[i + 1 - periodo : i + 1]
            resultado.append(sum(ventana) / periodo)
    return resultado


def calcular_ema(cierres: list[float], periodo: int) -> list[Optional[float]]:
    """Calcula la Media Móvil Exponencial (EMA)."""
    if periodo <= 0:
        raise ValueError("El período debe ser mayor que 0.")
    if not cierres:
        return []

    resultado: list[Optional[float]] = [None] * len(cierres)
    if len(cierres) < periodo:
        return resultado

    multiplicador = 2.0 / (periodo + 1)
    ema_actual = sum(cierres[:periodo]) / periodo
    resultado[periodo - 1] = ema_actual

    for i in range(periodo, len(cierres)):
        ema_actual = (cierres[i] - ema_actual) * multiplicador + ema_actual
        resultado[i] = ema_actual

    return resultado


def calcular_rsi(cierres: list[float], periodo: int = 14) -> list[Optional[float]]:
    """Calcula el Índice de Fuerza Relativa (RSI de Wilder)."""
    if periodo <= 0:
        raise ValueError("El período debe ser mayor que 0.")
    n = len(cierres)
    resultado: list[Optional[float]] = [None] * n
    if n <= periodo:
        return resultado

    ganancias: list[float] = []
    perdidas: list[float] = []
    for i in range(1, n):
        cambio = cierres[i] - cierres[i - 1]
        ganancias.append(max(cambio, 0.0))
        perdidas.append(max(-cambio, 0.0))

    media_ganancia = sum(ganancias[:periodo]) / periodo
    media_perdida = sum(perdidas[:periodo]) / periodo

    def _rsi(mg: float, mp: float) -> float:
        if mp == 0:
            return 100.0
        rs = mg / mp
        return 100.0 - (100.0 / (1.0 + rs))

    resultado[periodo] = _rsi(media_ganancia, media_perdida)

    for i in range(periodo, len(ganancias)):
        media_ganancia = (media_ganancia * (periodo - 1) + ganancias[i]) / periodo
        media_perdida = (media_perdida * (periodo - 1) + perdidas[i]) / periodo
        resultado[i + 1] = _rsi(media_ganancia, media_perdida)

    return resultado


def calcular_bollinger(
    cierres: list[float], periodo: int = 20, desviaciones: float = 2.0
) -> list[Optional[dict[str, float]]]:
    """Calcula Bandas de Bollinger (media, superior, inferior)."""
    if periodo <= 0:
        raise ValueError("El período debe ser mayor que 0.")
    resultado: list[Optional[dict[str, float]]] = []
    for i in range(len(cierres)):
        if i + 1 < periodo:
            resultado.append(None)
        else:
            ventana = cierres[i + 1 - periodo : i + 1]
            media = sum(ventana) / periodo
            varianza = sum((x - media) ** 2 for x in ventana) / periodo
            std = sqrt(varianza)
            resultado.append(
                {
                    "media": media,
                    "superior": media + desviaciones * std,
                    "inferior": media - desviaciones * std,
                }
            )
    return resultado


def calcular_vwap(velas: list[Vela]) -> list[Optional[float]]:
    """Calcula el Precio Promedio Ponderado por Volumen (VWAP) acumulado."""
    resultado: list[Optional[float]] = []
    pv_acumulado = 0.0
    vol_acumulado = 0.0

    for vela in velas:
        precio_tipico = (vela.maximo + vela.minimo + vela.cierre) / 3.0
        pv_acumulado += precio_tipico * vela.volumen
        vol_acumulado += vela.volumen
        if vol_acumulado == 0:
            resultado.append(None)
        else:
            resultado.append(pv_acumulado / vol_acumulado)

    return resultado
