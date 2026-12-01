# -*- coding: utf-8 -*-
"""Assinatura visual compartilhada dos projetos PySide6.

MegUI 2.0: acento #7D0E0E, tema claro/escuro, botão, aba e interruptor em
pílula, cartão de 12 px, Inter e JetBrains Mono embarcadas, barra de título
própria sobre janela nativa e janela base montada a partir de uma tabela de
ações (faixa de abas, barra de ações e ação primária flutuante).

    from assinatura import aplicacao, tema
    from assinatura.acoes import ABAS, Acao, BARRA, FLUTUANTE
    from assinatura.janela import JanelaBase
"""

from .acoes import Acao, habilitada
from .comum import como_bool, definir_papel
from .janela import JanelaBase

__all__ = ["Acao", "JanelaBase", "como_bool", "definir_papel", "habilitada"]
