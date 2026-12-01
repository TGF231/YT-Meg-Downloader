# -*- coding: utf-8 -*-
"""Barra de título própria (os ganchos nativos estão em `janela_nativa`)."""

import os

from PySide6.QtCore import Qt
from PySide6.QtGui import QFontDatabase, QIcon
from PySide6.QtWidgets import QHBoxLayout, QLabel, QToolButton, QWidget

from .tema_tokens import ESPACO, LAYOUT


class BarraTitulo(QWidget):
    """Barra de título do aplicativo, no lugar da barra do Windows.

    A janela continua nativa (ver `janela_nativa`): esta barra só desenha. O
    arrasto, o duplo clique para maximizar e o menu de sistema são resolvidos
    pelo Windows, porque o WM_NCHITTEST devolve HTCAPTION na faixa dela — é
    por isso que não há aqui nenhum `mousePressEvent` para arrastar a janela.

    Além do título, mostra o **contexto** (o que está aberto) e se **há
    alterações não salvas** — um asterisco no fim do título é fácil de passar
    batido, então o aviso é explícito.
    """

    ALTURA = LAYOUT["barraTitulo"]    # 44 px, do tokens

    # O Windows 10/11 traz "Segoe MDL2 Assets", a fonte que o próprio sistema
    # usa nos botões de janela: com ela os três glifos têm o mesmo peso,
    # tamanho e alinhamento óptico. Misturar caracteres de fontes diferentes
    # (– □ ✕) dá um minimizar fino, um maximizar alto e um fechar grosso.
    FONTE_ICONES = "Segoe MDL2 Assets"
    GLIFOS = {
        "mdl2": {"min": "", "max": "", "restaurar": "",
                 "fechar": ""},
        # reserva para sistemas sem a fonte (ou fora do Windows)
        "texto": {"min": "–", "max": "□", "restaurar": "❐",
                  "fechar": "✕"},
    }

    @staticmethod
    def _detectar_fonte():
        try:
            if BarraTitulo.FONTE_ICONES in QFontDatabase.families():
                return "mdl2"
        except Exception:  # noqa: BLE001
            pass
        return "texto"

    def __init__(self, janela, titulo="", icone=""):
        super().__init__(janela)
        self.janela = janela
        self._fonte_icones = self._detectar_fonte()
        self.setObjectName("barraTitulo")
        self.setFixedHeight(self.ALTURA)

        lay = QHBoxLayout(self)
        lay.setContentsMargins(ESPACO["4"], 0, ESPACO["2"], 0)
        lay.setSpacing(ESPACO["3"])

        self.lbl_icone = QLabel()
        if icone and os.path.exists(icone):
            self.lbl_icone.setPixmap(QIcon(icone).pixmap(18, 18))
        lay.addWidget(self.lbl_icone)

        self.lbl_app = QLabel(titulo)
        self.lbl_app.setProperty("role", "tituloApp")
        lay.addWidget(self.lbl_app)

        self.lbl_ctx = QLabel("")
        self.lbl_ctx.setProperty("role", "tituloCtx")
        lay.addWidget(self.lbl_ctx)

        # alteração pendente: marca de contorno em warn, sempre com texto
        self.lbl_alterado = QLabel("")
        self.lbl_alterado.setProperty("role", "marcaAviso")
        self.lbl_alterado.setVisible(False)
        self.lbl_alterado.setFixedHeight(20)   # marca de contorno, não faixa inteira
        lay.addWidget(self.lbl_alterado, 0, Qt.AlignmentFlag.AlignVCenter)

        lay.addStretch(1)

        self.botoes = []
        for nome, slot in (("min", self.janela.showMinimized),
                           ("max", self._alternar_maximizada),
                           ("fechar", self.janela.close)):
            b = QToolButton(self)
            b.setObjectName("btn_%s" % nome)
            b.setText(self.GLIFOS[self._fonte_icones][nome])
            # a propriedade escolhe a regra de fonte na folha de estilo
            b.setProperty("iconfont", self._fonte_icones)
            # hover recuado e arredondado, como nos botões de ação: a caixa não
            # ocupa a altura toda da barra
            b.setFixedSize(ESPACO["8"] + ESPACO["2"], self.ALTURA - 2 * ESPACO["1"])
            b.clicked.connect(slot)
            lay.addWidget(b)
            self.botoes.append(b)
        self.btn_max = self.botoes[1]

    def _alternar_maximizada(self):
        if self.janela.isMaximized():
            self.janela.showNormal()
        else:
            self.janela.showMaximized()
        self.sincronizar()

    def sincronizar(self, contexto=None, alterado=None):
        """Atualiza o contexto e o indicador de alterações não salvas."""
        if contexto is not None:
            self.lbl_ctx.setText(contexto)
        if alterado is not None:
            self.lbl_alterado.setText("alterações não salvas" if alterado else "")
            self.lbl_alterado.setVisible(bool(alterado))
        glifos = self.GLIFOS[self._fonte_icones]
        self.btn_max.setText(glifos["restaurar"] if self.janela.isMaximized()
                             else glifos["max"])

    def area_arrastavel(self, x, y):
        """Falso sobre os botões — senão o Windows engoliria o clique.

        O WM_NCHITTEST pergunta isto antes de devolver HTCAPTION: tudo que for
        HTCAPTION é tratado como legenda e nunca chega ao widget.
        """
        for b in self.botoes:
            g = b.geometry()
            if g.left() <= x <= g.right() and g.top() <= y <= g.bottom():
                return False
        return True
