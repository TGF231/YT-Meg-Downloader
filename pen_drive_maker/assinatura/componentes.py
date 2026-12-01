# -*- coding: utf-8 -*-
"""Componentes MegUI que o Qt não traz prontos."""

from PySide6.QtWidgets import QLabel, QProgressBar, QVBoxLayout, QWidget

from .comum import definir_papel
from .tema_tokens import ESPACO


class BarraProgresso(QWidget):
    """Progresso: rótulo em cima, trilho fino em pílula embaixo.

    O texto de dentro de uma `QProgressBar` fica sobre o preenchimento, que é
    o acento: escuro sobre vermelho-escuro não se lê. Aqui o texto sai do
    trilho (como no componente `Progresso` do sistema) e a barra só mostra a
    proporção.

    Oferece a parte do contrato de `QProgressBar` que a janela usa:
    `setMaximum`, `setValue`, `setFormat`, `value`, `maximum` e `text`.
    O formato aceita `%v`, `%m` e `%p`, como no Qt.
    """

    def __init__(self, formato="%p%", parent=None):
        super().__init__(parent)
        self._barra = QProgressBar()
        self._barra.setTextVisible(False)
        self._barra.setFixedHeight(10)
        self._rotulo = QLabel()
        definir_papel(self._rotulo, "dica")
        coluna = QVBoxLayout(self)
        coluna.setContentsMargins(0, 0, 0, 0)
        coluna.setSpacing(ESPACO["1"])
        coluna.addWidget(self._rotulo)
        coluna.addWidget(self._barra)
        self._formato = formato
        self._atualizar()

    def setMaximum(self, valor):
        self._barra.setMaximum(valor)
        self._atualizar()

    def setValue(self, valor):
        self._barra.setValue(valor)
        self._atualizar()

    def setFormat(self, formato):
        self._formato = formato
        self._atualizar()

    def value(self):
        return self._barra.value()

    def maximum(self):
        return self._barra.maximum()

    def text(self):
        valor, maximo = max(0, self._barra.value()), self._barra.maximum()
        pct = int(round(valor * 100 / maximo)) if maximo else 0
        return (self._formato.replace("%p", str(pct)).replace("%v", str(valor))
                .replace("%m", str(maximo)))

    def _atualizar(self):
        self._rotulo.setText(self.text())
