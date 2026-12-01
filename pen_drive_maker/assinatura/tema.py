# -*- coding: utf-8 -*-
"""Tema MegUI 2.0 para Qt: paleta, densidade e folha de estilo (QSS).

Os valores vêm de `tema_tokens.py`, que é **gerado** a partir de
`megui.tokens.json` (o gerador é `gerar/gerar_tema.py`, do sistema de design).
Nada aqui escreve cor, medida ou fonte à mão: se um valor falta, ele entra
primeiro nos tokens.

A identidade, em uma linha: acento vermelho-escuro `#7D0E0E`, fixo nos dois
temas, só na ação primária; botão, aba e interruptor em pílula; cartão de
12 px; campo de 8 px; Inter na interface e JetBrains Mono nos números.

Duas coisas que o QSS não faz, e como o kit as resolve:

* **Pílula.** O Qt ignora `border-radius: 999px` (a borda fica reta). O raio
  tem de ser a metade da altura do controle — por isso a altura sai dos tokens
  de densidade e o raio é calculado, nunca escrito.
* **Sombra.** O QSS não tem `box-shadow`. As duas sombras do sistema (elevada
  e de janela) ficam de fora; o contorno de 1 px já separa o cartão do fundo.
  O brilho da ação primária é o único efeito, e entra por
  `QGraphicsDropShadowEffect` em `janela.py`.

Nenhuma cor deve aparecer literal no código da interface: item de tabela,
pintura em QPainter e destaque de linha puxam daqui, senão o tema escuro os
deixa ilegíveis.
"""

from .tema_tokens import (
    CLARO, DENSIDADES as _DENSIDADES_TOKENS, ELEVACAO, ESCALA_TIPO, ESCURO,
    ESPACO, FONT_MONO, FONT_UI, LAYOUT, PESOS, RAIOS,
)

# Peso médio (botão, aba) e forte (rótulo de grupo, ação primária).
PESO_MEDIO = PESOS[1]
PESO_FORTE = PESOS[2]

# ------------------------------------------------------------- densidade
# Densidade é multiplicador sobre a escala, não uma tabela paralela: altura de
# linha e de controle vêm dos tokens, o espaçamento é derivado. Cor, borda,
# raio e corpo de fonte seguem iguais nas duas.
_densidade = "normal"


def definir_densidade(nome):
    """'normal' ou 'compacta'. Devolve a densidade ativa."""
    global _densidade
    if nome in _DENSIDADES_TOKENS:
        _densidade = nome
    return _densidade


def densidade():
    return _densidade


def medidas():
    """Medidas do tema ativo, em px, derivadas dos tokens."""
    d = _DENSIDADES_TOKENS[_densidade]
    k = d["multiplicador"]

    def esp(passo):
        # meio-passo (2 px) é o menor valor que a escala admite
        return max(ESPACO["meio"], int(round(ESPACO[str(passo)] * k / ESPACO["meio"])
                                       * ESPACO["meio"]))

    controle = d["alturaControle"]
    return {
        "controle": controle,
        "linha": d["alturaLinha"],
        # raio de pílula = metade da altura (o Qt não aceita 999px)
        "pilula": controle // 2,
        "campo": RAIOS["campo"],
        "cartao": RAIOS["cartao"],
        "base": RAIOS["base"],
        "esp_2": esp(2), "esp_3": esp(3), "esp_4": esp(4), "esp_6": esp(6),
        "cartao_interno": esp(4) + esp(1),   # 20 px no normal
    }


_ativa = CLARO


def atual():
    return _ativa


def definir_escuro(escuro):
    """Troca a paleta ativa e devolve a nova."""
    global _ativa
    _ativa = ESCURO if escuro else CLARO
    return _ativa


def e_escuro():
    return _ativa is ESCURO


def brilho():
    """(R, G, B, A) do brilho da ação primária, lido do token `elevacao.brilho`.

    O QSS não tem `box-shadow`; o brilho é o único efeito do sistema e entra
    por `QGraphicsDropShadowEffect`, que precisa dos componentes separados.
    """
    import re
    r, g, b, a = (float(x) for x in re.findall(r"[\d.]+", ELEVACAO["brilho"]))
    return int(r), int(g), int(b), int(round(a * 255))


def folha_estilo():
    """Folha de estilo completa, com os ícones desenhados em runtime."""
    from . import icones
    p = _ativa
    m = medidas()
    art = icones.caminhos(p)
    ctrl = m["controle"]
    interno = ctrl - 2                      # altura útil: o contorno de 1 px é por fora
    pil = m["pilula"]
    corpo = ESCALA_TIPO["corpo"]["pt"]
    dica = ESCALA_TIPO["dica"]["pt"]
    titulo = ESCALA_TIPO["titulo"]["pt"]
    rodape = LAYOUT["rodape"]

    return f"""
QWidget {{
    background: {p.bg};
    color: {p.ink};
    font-family: {FONT_UI};
    font-size: {corpo};
}}
QMainWindow, QDialog {{ background: {p.bg}; }}
/* o peso forte do título do cartão (QGroupBox) não se propaga aos filhos; fica
   aqui no começo para as regras de botão, rótulo e cabeçalho, que vêm depois,
   reafirmarem o peso delas */
QGroupBox * {{ font-weight: 400; }}
/* contêiner dentro do cartão não pinta o fundo da janela por cima do cartão */
QWidget#painelAjustes {{ background: transparent; }}

/* ------------------------------------------------- barra de título
   A janela continua nativa (ver janela_nativa): a faixa abaixo só desenha.
   Fica no fundo da janela, sem divisória: com a faixa de abas logo abaixo
   as duas formam um cabeçalho só. Os botões precisam de fundo próprio no
   hover para dar retorno de clique, já que o resto da barra é área de
   arrasto do Windows. */
QWidget#barraTitulo {{
    background: {p.bg};
    border: none;
}}
QWidget#barraTitulo QLabel {{ background: transparent; }}
QLabel[role="tituloApp"] {{ color: {p.ink}; font-weight: {PESO_FORTE}; }}
QLabel[role="tituloCtx"] {{ color: {p.ink2}; }}
QLabel[role="marca"] {{
    background: {p.surface2};
    color: {p.ink};
    border: 1px solid {p.border};
    border-radius: 9px;
    padding: 0 {m['esp_3']}px;
    font-size: {dica};
}}
QLabel[role="marcaAviso"] {{
    background: transparent;
    color: {p.warn};
    border: 1px solid {p.warn};
    border-radius: 9px;
    padding: 0 {m['esp_2']}px;
    font-size: {dica};
    font-weight: {PESO_FORTE};
}}
QWidget#barraTitulo QToolButton {{
    background: transparent;
    color: {p.ink2};
    border: none;
    border-radius: {m['base']}px;
    padding: 0;
    font-size: 11pt;
}}
/* glifos da fonte de ícones do Windows: mesmo peso e tamanho nos três */
QWidget#barraTitulo QToolButton[iconfont="mdl2"] {{
    font-family: "Segoe MDL2 Assets";
    font-size: 10px;
}}
QWidget#barraTitulo QToolButton:hover {{
    background: {p.border}; color: {p.ink};
}}
QWidget#barraTitulo QToolButton#btn_fechar:hover {{
    background: {p.bad}; color: #FFFFFF;
}}

/* ------------------------------------------------------- faixa de abas
   Aba = pílula. Em repouso é só rótulo; a ativa sobe na superfície
   (surface2 + contorno) com peso forte, sem linha de acento. */
QWidget#faixaAbas {{ background: {p.bg}; border: none; }}
QWidget#faixaAbas QToolButton {{
    background: transparent;
    color: {p.ink2};
    border: 1px solid transparent;
    border-radius: {pil}px;
    min-height: {interno}px;
    padding: 0 {m['esp_4']}px;
    font-weight: 400;
}}
QWidget#faixaAbas QToolButton:hover {{ color: {p.ink}; }}
QWidget#faixaAbas QToolButton:checked {{
    background: {p.surface2};
    color: {p.ink};
    border: 1px solid {p.border};
    font-weight: {PESO_FORTE};
}}
QWidget#faixaAbas QToolButton:disabled {{ color: {p.ink3}; }}

/* ------------------------------------------------------ barra de ações
   As ações vivem no corpo, no topo do conteúdo, no fundo da janela. */
QToolBar {{
    background: {p.bg};
    border: none;
    padding: {m['esp_3']}px {m['esp_4']}px 0 {m['esp_4']}px;
    spacing: {m['esp_2']}px;
}}
QToolBar::separator {{
    background: {p.border};
    width: 1px;
    margin: {m['esp_2']}px {m['esp_2']}px;
}}
QToolBar QLabel {{ background: transparent; color: {p.ink3}; }}

/* botão = pílula na superfície, com contorno; cor cheia é só da ação primária */
QToolButton {{
    background: {p.surface};
    color: {p.ink};
    border: 1px solid {p.border};
    border-radius: {pil}px;
    min-height: {interno}px;
    padding: 0 {m['esp_4']}px;
    font-weight: {PESO_MEDIO};
}}
QToolButton:hover {{ border-color: {p.border2}; }}
QToolButton:pressed {{ background: {p.surface2}; border-color: {p.border2}; }}
QToolButton:disabled {{
    background: transparent; color: {p.ink3}; border-color: {p.border};
}}
QToolButton:focus {{ border-color: {p.accent_linha}; }}
QToolButton::menu-indicator {{ image: none; width: 0; }}
QToolButton[popupMode="2"] {{ padding-right: {m['esp_4']}px; }}

QMenu {{
    background: {p.surface};
    color: {p.ink};
    border: 1px solid {p.border};
    padding: {m['esp_2']}px;
}}
QMenu::item {{
    padding: {m['esp_2']}px {m['esp_4'] + 8}px {m['esp_2']}px {m['esp_3']}px;
    border-radius: {m['campo']}px;
    background: transparent;
}}
QMenu::item:selected {{ background: {p.accent_soft}; color: {p.ink}; }}
QMenu::item:disabled {{ color: {p.ink3}; }}
QMenu::separator {{ height: 1px; background: {p.border}; margin: 4px {m['esp_2']}px; }}
QMenu::indicator {{ width: 14px; height: 14px; }}
QMenu::indicator:checked {{ image: url("{art['check_menu']}"); }}
QMenu::right-arrow {{ image: url("{art['seta_direita']}"); width: 10px; height: 10px; }}

/* ---------------------------------------------------------------- rodapé
   Só informação, nunca ação. */
QStatusBar {{
    background: {p.bg};
    color: {p.ink2};
    border-top: 1px solid {p.border};
    min-height: {rodape - 1}px;   /* + 1 px de borda = 28 */
    max-height: {rodape - 1}px;
    font-size: {dica};
}}
QStatusBar::item {{ border: none; }}
QStatusBar QLabel {{ background: transparent; color: {p.ink2}; font-size: {dica}; }}
QLabel[role="versao"] {{ font-family: {FONT_MONO}; color: {p.ink3}; }}

/* ---------------------------------------------------------------- abas
   Abas de QTabWidget (diálogos): mesma pílula da faixa de abas. */
QTabWidget::pane {{
    background: {p.surface};
    border: 1px solid {p.border};
    border-radius: {m['cartao']}px;
    top: -1px;
}}
QTabBar::tab {{
    background: transparent;
    color: {p.ink2};
    border: 1px solid transparent;
    border-radius: {pil}px;
    padding: 0 {m['esp_4']}px;
    min-height: {interno}px;
    margin-right: {m['esp_2']}px;
}}
QTabBar::tab:selected {{
    background: {p.surface2};
    color: {p.ink};
    font-weight: {PESO_FORTE};
    border: 1px solid {p.border};
}}
QTabBar::tab:hover:!selected {{ color: {p.ink}; }}
QTabBar QToolButton {{ border: none; background: transparent; }}
QTabBar::scroller {{ width: 20px; }}
QTabBar QToolButton::left-arrow {{ image: url("{art['seta_esquerda']}"); }}
QTabBar QToolButton::right-arrow {{ image: url("{art['seta_direita']}"); }}

/* ------------------------------------------------------------- tabelas
   Tabela é lida em varredura vertical: a linha divisória precisa ser
   discreta para não competir com o dado, e a célula selecionada tem de se
   destacar sem escondê-lo — daí o acento suave com o texto preservado, em
   vez de fundo sólido. A tabela é um cartão (12 px, contorno de 1 px). */
QTableWidget, QTableView {{
    background: {p.surface};
    alternate-background-color: {p.linha_alt};
    color: {p.ink};
    gridline-color: {p.border};
    border: 1px solid {p.border};
    border-radius: {m['cartao']}px;
    selection-background-color: {p.accent_soft};
    selection-color: {p.ink};
    outline: none;
}}
QTableWidget::item, QTableView::item {{ padding: 2px 4px; }}
QTableWidget::item:selected, QTableView::item:selected {{
    background: {p.accent_soft};
    color: {p.ink};
}}
QTableWidget QLineEdit {{
    border: 1px solid {p.accent_linha};
    border-radius: 0;
    padding: 1px 3px;
}}

QHeaderView {{ background: {p.surface2}; border: none; }}
QHeaderView::section {{
    background: {p.surface2};
    color: {p.ink2};
    border: none;
    border-right: 1px solid {p.border};
    border-bottom: 1px solid {p.border2};
    padding: 5px 6px;
    font-weight: {PESO_FORTE};
}}
QHeaderView::section:hover {{ background: {p.border}; color: {p.ink}; }}
QHeaderView::section:vertical {{
    border-right: 1px solid {p.border2};
    color: {p.ink3};
    font-weight: 400;
}}
QHeaderView::up-arrow {{ image: url("{art['seta_cima']}"); width: 10px; height: 10px; }}
QHeaderView::down-arrow {{ image: url("{art['seta_baixo']}"); width: 10px; height: 10px; }}
QTableCornerButton::section {{
    background: {p.surface2};
    border: none;
    border-bottom: 1px solid {p.border2};
}}

QTreeWidget, QTreeView, QListWidget, QListView {{
    background: {p.surface};
    color: {p.ink};
    border: 1px solid {p.border};
    border-radius: {m['cartao']}px;
    outline: none;
}}
QTreeWidget::item, QTreeView::item {{ min-height: {m['linha'] - 8}px; }}
QTreeWidget::item:selected, QTreeView::item:selected,
QListWidget::item:selected, QListView::item:selected {{
    background: {p.accent_soft}; color: {p.ink};
}}

/* ------------------------------------------------------------- rótulos
   Os papéis visuais vêm de uma propriedade dinâmica `role`: no Qt Designer o
   objectName precisa ser único por widget, e vários rótulos compartilham o
   mesmo estilo. Trocar a propriedade em runtime exige unpolish/polish — use
   `assinatura.comum.definir_papel`. */
QLabel {{ background: transparent; color: {p.ink}; }}
QLabel[role="secao"] {{
    color: {p.ink2}; font-size: {dica}; font-weight: {PESO_FORTE}; letter-spacing: 1px;
}}
QLabel[role="info"] {{ color: {p.ink2}; }}
QLabel[role="dica"] {{ color: {p.ink3}; font-size: {dica}; }}
QLabel[role="mono"] {{ font-family: {FONT_MONO}; color: {p.ink2}; }}
QLabel[role="ok"] {{ color: {p.ok}; font-weight: {PESO_FORTE}; }}
QLabel[role="aviso"] {{ color: {p.warn}; }}
QLabel[role="erro"] {{ color: {p.bad}; font-weight: {PESO_FORTE}; }}
QLabel[role="tituloInicial"] {{
    color: {p.ink}; font-size: {titulo}; font-weight: {PESO_FORTE};
}}
QLabel[role="solte"] {{
    color: {p.ink3};
    border: 2px dashed {p.border2};
    border-radius: {m['campo']}px;
    padding: 10px;
}}

/* ------------------------------------------------------------- botões */
QPushButton {{
    background: {p.surface};
    color: {p.ink};
    border: 1px solid {p.border};
    border-radius: {pil}px;
    padding: 0 {m['esp_4']}px;
    min-height: {interno}px;
    font-weight: {PESO_MEDIO};
}}
QPushButton:hover {{ border-color: {p.border2}; }}
QPushButton:pressed {{ background: {p.surface2}; border-color: {p.border2}; }}
QPushButton:focus {{ border-color: {p.accent_linha}; }}
QPushButton:disabled {{
    background: transparent; color: {p.ink3}; border-color: {p.border};
}}
/* a ação primária: o único elemento com o acento cheio */
QPushButton[role="accent"] {{
    background: {p.accent};
    color: {p.on_accent};
    border: 1px solid {p.accent_hover};
    font-weight: {PESO_FORTE};
    padding: 0 {m['esp_4'] + m['esp_2']}px;
}}
QPushButton[role="accent"]:hover {{
    background: {p.accent_hover}; border-color: {p.accent_hover};
}}
QPushButton[role="accent"]:focus {{ border: 1px solid {p.accent_linha}; }}
QPushButton[role="accent"]:disabled {{
    background: {p.border2}; border-color: {p.border2}; color: {p.bg};
}}
QPushButton[role="perigo"] {{
    background: transparent; color: {p.bad}; border: 1px solid {p.bad};
}}
QPushButton[role="perigo"]:hover {{ background: {p.bad}; color: #FFFFFF; }}

/* ação primária flutuante: pílula sobre o conteúdo, sempre com rótulo */
QPushButton#acaoPrimaria {{
    background: {p.accent};
    color: {p.on_accent};
    border: 1px solid {p.accent_hover};
    border-radius: {LAYOUT['acaoFlutuante']['tamanho'] // 2}px;
    min-height: {LAYOUT['acaoFlutuante']['tamanho'] - 2}px;
    padding: 0 {m['esp_6']}px;
    font-weight: {PESO_FORTE};
}}
QPushButton#acaoPrimaria:hover {{ background: {p.accent_hover}; }}
QPushButton#acaoPrimaria:focus {{ border: 1px solid {p.accent_linha}; }}
QPushButton#acaoPrimaria:disabled {{
    background: {p.border2}; border-color: {p.border2}; color: {p.bg};
}}

/* ------------------------------------------------------------- campos
   Campo de uma linha é preenchimento (surface2) sem contorno em repouso;
   o contorno aparece no hover e o anel de foco é de 1 px em accent_linha.
   Desabilitado é o inverso: sem preenchimento, só um contorno fraco. */
QLineEdit, QSpinBox, QDoubleSpinBox, QDateEdit {{
    background: {p.surface2};
    color: {p.ink};
    border: 1px solid transparent;
    border-radius: {m['campo']}px;
    min-height: {interno - 2}px;
    padding: 0 {m['esp_2'] - 1}px;
    selection-background-color: {p.accent_soft};
    selection-color: {p.ink};
}}
QPlainTextEdit, QTextEdit {{
    background: {p.sunken};
    color: {p.ink};
    border: 1px solid {p.border};
    border-radius: {m['campo']}px;
    padding: 4px {m['esp_2']}px;
    selection-background-color: {p.accent_soft};
    selection-color: {p.ink};
}}
QLineEdit:hover, QSpinBox:hover, QDoubleSpinBox:hover, QDateEdit:hover,
QComboBox:hover {{ border-color: {p.border2}; }}
QLineEdit:focus, QSpinBox:focus, QDoubleSpinBox:focus, QDateEdit:focus,
QPlainTextEdit:focus, QTextEdit:focus, QComboBox:focus {{
    border-color: {p.accent_linha};
}}
QLineEdit:read-only {{ background: {p.somente_leitura}; }}
QLineEdit:disabled, QSpinBox:disabled, QDoubleSpinBox:disabled,
QDateEdit:disabled {{
    background: transparent; color: {p.ink3}; border-color: {p.border};
}}
QLineEdit[mono="true"] {{ font-family: {FONT_MONO}; }}
/* o campo principal da tela (o link, a pasta): um degrau acima dos demais */
QLineEdit[grande="true"] {{ min-height: {interno + m['esp_2']}px; }}
QSpinBox::up-arrow, QDoubleSpinBox::up-arrow, QDateEdit::up-arrow {{
    image: url("{art['seta_cima']}"); width: 10px; height: 10px;
}}
QSpinBox::down-arrow, QDoubleSpinBox::down-arrow, QDateEdit::down-arrow {{
    image: url("{art['seta_baixo']}"); width: 10px; height: 10px;
}}
QSpinBox::up-arrow:disabled, QDoubleSpinBox::up-arrow:disabled {{
    image: url("{art['seta_cima_off']}");
}}
QSpinBox::down-arrow:disabled, QDoubleSpinBox::down-arrow:disabled {{
    image: url("{art['seta_baixo_off']}");
}}
QSpinBox::up-button, QSpinBox::down-button,
QDoubleSpinBox::up-button, QDoubleSpinBox::down-button {{
    background: transparent; border: none; width: 18px;
}}

QComboBox {{
    background: {p.surface2};
    color: {p.ink};
    border: 1px solid transparent;
    border-radius: {m['campo']}px;
    min-height: {interno - 2}px;
    padding: 0 {m['esp_2'] + 1}px;
}}
QComboBox:disabled {{
    background: transparent; color: {p.ink3}; border-color: {p.border};
}}
QComboBox::drop-down {{ border: none; width: 22px; }}
QComboBox::down-arrow {{ image: url("{art['chevron']}"); width: 12px; height: 12px; }}
QComboBox::down-arrow:disabled {{ image: url("{art['chevron_off']}"); }}
QComboBox QAbstractItemView {{
    background: {p.surface};
    color: {p.ink};
    border: 1px solid {p.border};
    selection-background-color: {p.accent_soft};
    selection-color: {p.ink};
    outline: none;
    padding: 2px;
}}

QCheckBox, QRadioButton {{
    background: transparent; color: {p.ink2}; spacing: 7px;
}}
QCheckBox:disabled, QRadioButton:disabled {{ color: {p.ink3}; }}
QCheckBox::indicator, QRadioButton::indicator {{
    width: 14px; height: 14px;
    border: 1px solid {p.border2};
    background: {p.surface};
}}
QCheckBox::indicator {{ border-radius: 3px; }}
QRadioButton::indicator {{ border-radius: 8px; }}
QCheckBox::indicator:hover, QRadioButton::indicator:hover {{
    border-color: {p.accent_linha};
}}
QCheckBox::indicator:checked {{
    background: {p.accent};
    border-color: {p.accent};
    image: url("{art['check']}");
}}
QRadioButton::indicator:checked {{
    background: {p.accent};
    border-color: {p.accent};
    image: url("{art['ponto']}");
}}
QCheckBox::indicator:disabled, QRadioButton::indicator:disabled {{
    background: {p.bg}; border-color: {p.border};
}}

/* seção é cartão: fundo de painel, 12 px, contorno de 1 px, título por
   dentro em cima, em peso forte. O peso do cartão se propaga aos filhos, então
   eles voltam ao normal logo abaixo (e as regras de botão e rótulo, que vêm
   depois, reafirmam o peso delas). */
QGroupBox {{
    font-weight: {PESO_FORTE};
    background: {p.surface};
    border: 1px solid {p.border};
    border-radius: {m['cartao']}px;
    margin-top: 0;
    padding: {m['cartao_interno'] + 18}px {m['cartao_interno']}px {m['cartao_interno']}px {m['cartao_interno']}px;
}}
QGroupBox::title {{
    subcontrol-origin: padding;
    subcontrol-position: top left;
    left: {m['cartao_interno']}px;
    top: {m['esp_3']}px;
    padding: 0;
    color: {p.ink};
    font-weight: {PESO_FORTE};
}}

/* -------------------------------------------------------------- barras
   Trilho em pílula, preenchimento no acento. */
QProgressBar {{
    background: {p.surface2};
    border: 1px solid {p.border};
    border-radius: 5px;
    min-height: 10px;
    max-height: 10px;
    text-align: center;
    color: {p.ink};
    font-size: {dica};
}}
QProgressBar::chunk {{ background: {p.accent}; border-radius: 4px; }}

QScrollBar:vertical {{ background: transparent; width: 11px; margin: 0; }}
QScrollBar::handle:vertical {{
    background: {p.border2}; border-radius: 5px; min-height: 24px;
}}
QScrollBar::handle:vertical:hover {{ background: {p.ink3}; }}
QScrollBar:horizontal {{ background: transparent; height: 11px; margin: 0; }}
QScrollBar::handle:horizontal {{
    background: {p.border2}; border-radius: 5px; min-width: 24px;
}}
QScrollBar::handle:horizontal:hover {{ background: {p.ink3}; }}
QScrollBar::add-line, QScrollBar::sub-line {{ height: 0; width: 0; }}
QScrollBar::add-page, QScrollBar::sub-page {{ background: transparent; }}

QSplitter::handle {{ background: transparent; }}
QSplitter::handle:hover {{ background: {p.border2}; }}

/* ------------------------------------------------------------ diversos */
QFrame[role="divisor"] {{
    background: {p.border}; max-height: 1px; border: none;
}}
QToolTip {{
    background: {p.surface};
    color: {p.ink};
    border: 1px solid {p.border};
    padding: 5px 7px;
}}
QMessageBox {{ background: {p.bg}; }}
QMessageBox QLabel {{ color: {p.ink}; }}
"""
