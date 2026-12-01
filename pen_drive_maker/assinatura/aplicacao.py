# -*- coding: utf-8 -*-
"""Preparo do QApplication: idioma, fonte e folha de estilo.

Separado da janela porque tudo aqui é por processo, não por janela, e porque
um autoteste precisa montar o QApplication sem abrir tela nenhuma.
"""

import glob
import os

from PySide6.QtCore import QLibraryInfo, QLocale, QTranslator
from PySide6.QtGui import QFont, QFontDatabase
from PySide6.QtWidgets import QApplication

from . import tema
from .tema_tokens import ESCALA_TIPO

PASTA_FONTES = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fonts")


def carregar_fontes():
    """Registra Inter e JetBrains Mono, embarcadas (OFL), sem depender do sistema.

    Funcionam offline e iguais em qualquer máquina. As duas são fontes
    variáveis em woff2 (só latim): o Qt resolve 400, 600 e 700 pelos estilos
    nomeados. Devolve as famílias carregadas; se faltar o arquivo, o tema cai
    para a fonte do sistema em silêncio — enfeite não impede de abrir.
    """
    familias = []
    for caminho in sorted(glob.glob(os.path.join(PASTA_FONTES, "*.woff2"))):
        indice = QFontDatabase.addApplicationFont(caminho)
        if indice >= 0:
            familias.extend(QFontDatabase.applicationFontFamilies(indice))
    return familias


def instalar_traducao(app, pastas_extras=()):
    """Carrega a tradução pt-BR do próprio Qt.

    Sem isso, os botões padrão dos diálogos saem em inglês — "Save",
    "Discard", "Cancel" —, o que destoa de um programa cuja interface é toda
    em português. A tradução cobre tudo que o Qt desenha: caixas de mensagem,
    diálogos não-nativos, menus de contexto de campos de texto.

    Os tradutores precisam ficar vivos enquanto o aplicativo existir; guardá-
    los no próprio `app` evita que o coletor de lixo os leve embora e a
    interface volte ao inglês no meio do uso.
    """
    QLocale.setDefault(QLocale(QLocale.Language.Portuguese,
                               QLocale.Country.Brazil))
    pastas = list(pastas_extras) + [
        QLibraryInfo.path(QLibraryInfo.LibraryPath.TranslationsPath)]
    carregados = []
    app._tradutores = []
    for nome in ("qtbase_pt_BR", "qt_pt_BR"):
        for pasta in pastas:
            if not pasta or not os.path.isdir(pasta):
                continue
            t = QTranslator(app)
            if t.load(nome, pasta) and app.installTranslator(t):
                app._tradutores.append(t)
                carregados.append(nome)
                break
    return carregados


def preparar(app, nome_app, traducoes=()):
    """Idioma, nome, fontes e folha de estilo inicial. Devolve o app."""
    app.setApplicationName(nome_app)
    app.setOrganizationName(nome_app)
    instalar_traducao(app, traducoes)
    carregar_fontes()
    # Inter no corpo do tema (14 px = 10,5 pt); a folha de estilo cuida do resto
    fonte = QFont("Inter")
    fonte.setPointSizeF(float(ESCALA_TIPO["corpo"]["pt"].rstrip("pt")))
    app.setFont(fonte)
    app.setStyleSheet(tema.folha_estilo())
    return app


def criar(nome_app, argv=None, traducoes=()):
    """Cria o QApplication já preparado. Use quando não houver um ainda."""
    app = QApplication.instance() or QApplication(list(argv or []))
    return preparar(app, nome_app, traducoes)
