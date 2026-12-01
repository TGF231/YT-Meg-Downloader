# -*- coding: utf-8 -*-
"""Ícones desenhados em runtime para a folha de estilo.

O Qt Style Sheets não aceita data URI, e substituir o fundo do indicador de um
QCheckBox descarta o desenho nativo do "✓". Em vez de arrastar arquivos .png
pelo projeto, desenhamos os poucos ícones necessários e gravamos numa pasta
temporária, referenciada pelo QSS.

Os arquivos são nomeados pela paleta, para que trocar de tema não reaproveite
um ícone com a cor do tema anterior.
"""

import os
import tempfile

from PySide6.QtCore import QPointF, Qt
from PySide6.QtGui import QColor, QPainter, QPen, QPixmap, QPolygonF

# Pasta temporária por aplicativo: dois programas desta família rodando lado a
# lado não podem sobrescrever o ícone um do outro com a paleta do vizinho.
PREFIXO = "assinatura_icones"

_cache = {}


def definir_prefixo(nome):
    """Define o nome da pasta temporária. Chame uma vez, antes da 1ª pintura."""
    global PREFIXO
    PREFIXO = nome or PREFIXO
    _cache.clear()
    return PREFIXO


def _pasta():
    caminho = os.path.join(tempfile.gettempdir(), PREFIXO)
    os.makedirs(caminho, exist_ok=True)
    return caminho


def _gravar(nome, pixmap):
    """Devolve o caminho no formato que o QSS entende (barras normais)."""
    caminho = os.path.join(_pasta(), nome)
    pixmap.save(caminho, "PNG")
    return caminho.replace("\\", "/")


def _check(tam, cor):
    pixmap = QPixmap(tam, tam)
    pixmap.fill(Qt.GlobalColor.transparent)
    p = QPainter(pixmap)
    p.setRenderHint(QPainter.RenderHint.Antialiasing)
    caneta = QPen(QColor(cor))
    caneta.setWidthF(tam * 0.16)
    caneta.setCapStyle(Qt.PenCapStyle.RoundCap)
    caneta.setJoinStyle(Qt.PenJoinStyle.RoundJoin)
    p.setPen(caneta)
    # traço do "✓" em coordenadas proporcionais ao tamanho
    p.drawPolyline(QPolygonF([
        QPointF(tam * 0.22, tam * 0.52),
        QPointF(tam * 0.42, tam * 0.72),
        QPointF(tam * 0.78, tam * 0.28),
    ]))
    p.end()
    return pixmap


# o "v" aberto para baixo, em coordenadas proporcionais; as outras direções
# são a mesma forma girada
_PONTAS = {
    "baixo": ((0.22, 0.38), (0.50, 0.66), (0.78, 0.38)),
    "cima": ((0.22, 0.62), (0.50, 0.34), (0.78, 0.62)),
    "direita": ((0.38, 0.22), (0.66, 0.50), (0.38, 0.78)),
    "esquerda": ((0.62, 0.22), (0.34, 0.50), (0.62, 0.78)),
}


def _ponto(tam, cor):
    """O miolo do botão de opção marcado."""
    pixmap = QPixmap(tam, tam)
    pixmap.fill(Qt.GlobalColor.transparent)
    p = QPainter(pixmap)
    p.setRenderHint(QPainter.RenderHint.Antialiasing)
    p.setPen(Qt.PenStyle.NoPen)
    p.setBrush(QColor(cor))
    p.drawEllipse(QPointF(tam / 2, tam / 2), tam * 0.22, tam * 0.22)
    p.end()
    return pixmap


def _chevron(larg, alt, cor, direcao="baixo"):
    pixmap = QPixmap(larg, alt)
    pixmap.fill(Qt.GlobalColor.transparent)
    p = QPainter(pixmap)
    p.setRenderHint(QPainter.RenderHint.Antialiasing)
    caneta = QPen(QColor(cor))
    caneta.setWidthF(1.6)
    caneta.setCapStyle(Qt.PenCapStyle.RoundCap)
    caneta.setJoinStyle(Qt.PenJoinStyle.RoundJoin)
    p.setPen(caneta)
    p.drawPolyline(QPolygonF([QPointF(larg * x, alt * y)
                              for x, y in _PONTAS[direcao]]))
    p.end()
    return pixmap


def _fechar(tam, cor):
    """O "x" do botão de fechar aba, no mesmo traço do check e do chevron."""
    pixmap = QPixmap(tam, tam)
    pixmap.fill(Qt.GlobalColor.transparent)
    p = QPainter(pixmap)
    p.setRenderHint(QPainter.RenderHint.Antialiasing)
    caneta = QPen(QColor(cor))
    caneta.setWidthF(1.5)
    caneta.setCapStyle(Qt.PenCapStyle.RoundCap)
    p.setPen(caneta)
    a, b = tam * 0.3, tam * 0.7
    p.drawLine(QPointF(a, a), QPointF(b, b))
    p.drawLine(QPointF(b, a), QPointF(a, b))
    p.end()
    return pixmap


def caminhos(paleta):
    """Gera (uma vez por paleta) e devolve os caminhos dos ícones."""
    guardado = _cache.get(paleta.nome)
    if guardado is not None:
        return guardado

    suf = paleta.nome
    art = {
        "check": _gravar("check_%s.png" % suf, _check(14, paleta.on_accent)),
        "chevron": _gravar("chevron_%s.png" % suf,
                           _chevron(12, 12, paleta.ink2)),
        "chevron_off": _gravar("chevron_off_%s.png" % suf,
                               _chevron(12, 12, paleta.ink3)),
        "fechar": _gravar("fechar_%s.png" % suf, _fechar(16, paleta.ink2)),
        "fechar_hover": _gravar("fechar_hover_%s.png" % suf, _fechar(16, paleta.ink)),
    }
    # marca do item de menu marcado e miolo do botão de opção
    art["check_menu"] = _gravar("check_menu_%s.png" % suf,
                                _check(14, paleta.ink))
    art["ponto"] = _gravar("ponto_%s.png" % suf, _ponto(14, paleta.on_accent))
    # setas do campo numérico, da ordenação, dos submenus e da rolagem das
    # abas: o Qt desenharia as do estilo nativo, pretas nos dois temas
    for direcao in ("cima", "baixo", "direita", "esquerda"):
        for sufixo, cor in (("", paleta.ink2), ("_off", paleta.ink3)):
            chave = "seta_%s%s" % (direcao, sufixo)
            art[chave] = _gravar("%s_%s.png" % (chave, suf),
                                 _chevron(10, 10, cor, direcao))
    _cache[paleta.nome] = art
    return art
