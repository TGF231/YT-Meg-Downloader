"""Testes da interface. Rodam sem tela, com a plataforma offscreen do Qt."""

import os
import pathlib
import sys
import tempfile
import unittest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

try:
    from PySide6.QtWidgets import QApplication, QLabel
except ImportError:  # pragma: no cover - ambiente sem Qt
    QApplication = None
    QLabel = None

SEM_QT = QApplication is None


def _app():
    from pen_drive_maker.assinatura import aplicacao

    return aplicacao.criar("YT Meg Downloader teste", [])


@unittest.skipIf(SEM_QT, "PySide6 não instalado")
class TabelaDeAcoesTest(unittest.TestCase):
    """A tabela de ações só vale se cada linha apontar para algo que existe."""

    @classmethod
    def setUpClass(cls):
        cls.app = _app()
        from pen_drive_maker.gui import MainWindow

        cls.MainWindow = MainWindow

    def test_every_action_points_to_an_existing_method(self):
        for acao in self.MainWindow.ACOES:
            self.assertTrue(
                callable(getattr(self.MainWindow, acao.metodo, None)),
                f"{acao.atributo} aponta para o método inexistente {acao.metodo}()",
            )

    def test_every_action_lands_in_a_declared_place(self):
        from pen_drive_maker.assinatura.acoes import ABAS, BARRA, FLUTUANTE, OCULTA

        lugares = {BARRA, OCULTA, ABAS, FLUTUANTE} | {chave for chave, _ in self.MainWindow.MENUS}
        for acao in self.MainWindow.ACOES:
            self.assertIn(acao.onde, lugares, f"{acao.atributo} em um lugar inexistente")

    def test_action_attributes_are_unique(self):
        atributos = [a.atributo for a in self.MainWindow.ACOES]
        self.assertEqual(len(atributos), len(set(atributos)))


@unittest.skipIf(SEM_QT, "PySide6 não instalado")
class RenomearAppTest(unittest.TestCase):
    """O programa mudou de nome: as preferências do nome antigo não podem se perder."""

    def _ini(self, nome):
        from PySide6.QtCore import QSettings

        return QSettings(os.path.join(tempfile.mkdtemp(), nome), QSettings.Format.IniFormat)

    def test_old_preferences_are_inherited_once(self):
        from pen_drive_maker.assinatura.comum import herdar_ajustes

        antigas, novas = self._ini("a.ini"), self._ini("n.ini")
        antigas.setValue("output_dir", "/media/PENDRIVE")
        antigas.setValue("tema_escuro", "true")
        self.assertEqual(herdar_ajustes(antigas, novas), 2)
        self.assertEqual(novas.value("output_dir"), "/media/PENDRIVE")
        self.assertEqual(novas.value("tema_escuro"), "true")

    def test_it_never_overwrites_what_the_new_name_already_has(self):
        from pen_drive_maker.assinatura.comum import herdar_ajustes

        antigas, novas = self._ini("a.ini"), self._ini("n.ini")
        antigas.setValue("output_dir", "/antigo")
        novas.setValue("output_dir", "/novo")
        self.assertEqual(herdar_ajustes(antigas, novas), 0)
        self.assertEqual(novas.value("output_dir"), "/novo")

    def test_nothing_to_inherit_is_fine(self):
        from pen_drive_maker.assinatura.comum import herdar_ajustes

        self.assertEqual(herdar_ajustes(self._ini("a.ini"), self._ini("n.ini")), 0)

    def test_the_app_and_executable_use_the_new_name(self):
        from pen_drive_maker import gui

        self.assertEqual(gui.APP_NOME, "YT Meg Downloader")
        spec = pathlib.Path(__file__).resolve().parents[1] / "packaging.spec"
        self.assertIn('name="YT-Meg-Downloader"', spec.read_text(encoding="utf-8"))
        fluxo = pathlib.Path(__file__).resolve().parents[1] / ".github" / "workflows" / "release.yml"
        texto = fluxo.read_text(encoding="utf-8")
        self.assertIn("YT-Meg-Downloader-${versao}-windows-x86_64.exe", texto)
        self.assertNotIn("PenDriveMaker", texto)


@unittest.skipIf(SEM_QT, "PySide6 não instalado")
class MegUITest(unittest.TestCase):
    """O tema segue os tokens do MegUI 2.0: nenhum valor escrito à mão."""

    @classmethod
    def setUpClass(cls):
        cls.app = _app()

    def test_palette_comes_from_the_generated_tokens(self):
        from pen_drive_maker.assinatura import tema

        self.assertEqual(tema.CLARO.accent, "#7D0E0E")
        self.assertEqual(tema.ESCURO.accent, "#7D0E0E", "o acento é fixo nos dois temas")
        self.assertEqual(tema.ESCURO.accent_linha, "#DC4A42")
        self.assertEqual(tema.CLARO.bg, "#F8F8F8")

    def test_stylesheet_has_no_literal_colors_outside_the_palette(self):
        import re

        from pen_drive_maker.assinatura import tema

        try:
            for escuro in (False, True):
                tema.definir_escuro(escuro)
                paleta = tema.atual()
                validas = {v.upper() for v in vars(paleta).values()
                           if isinstance(v, str) and v.startswith("#")}
                validas.add("#FFFFFF")  # texto sobre perigo no hover, do próprio sistema
                achadas = set(re.findall(r"#[0-9A-Fa-f]{6}\b", tema.folha_estilo()))
                self.assertLessEqual({c.upper() for c in achadas}, validas, paleta.nome)
        finally:
            tema.definir_escuro(False)

    def test_pills_use_half_the_control_height_because_qt_ignores_999px(self):
        from pen_drive_maker.assinatura import tema

        folha = tema.folha_estilo()
        self.assertNotIn("999px", folha)
        self.assertIn("border-radius: %dpx" % (tema.medidas()["controle"] // 2), folha)
        tema.definir_densidade("compacta")
        try:
            self.assertEqual(tema.medidas()["pilula"], 14)
        finally:
            tema.definir_densidade("normal")

    def test_embedded_fonts_load_offline(self):
        from pen_drive_maker.assinatura import aplicacao

        familias = aplicacao.carregar_fontes()
        self.assertIn("Inter", familias)
        self.assertIn("JetBrains Mono", familias)

    def test_font_files_ship_with_their_license(self):
        from pen_drive_maker.assinatura import aplicacao

        nomes = set(os.listdir(aplicacao.PASTA_FONTES))
        self.assertTrue({"Inter-Variable-latin.woff2", "JetBrainsMono-Variable-latin.woff2",
                         "Inter-OFL.txt", "JetBrainsMono-OFL.txt"} <= nomes)

    def test_glow_comes_from_the_token(self):
        from pen_drive_maker.assinatura import tema

        self.assertEqual(tema.brilho(), (125, 14, 14, 140))

    def test_progress_bar_puts_the_text_outside_the_track(self):
        from pen_drive_maker.assinatura.componentes import BarraProgresso

        barra = BarraProgresso("Playlist: %v/%m  (%p%)")
        barra.setMaximum(10)
        barra.setValue(4)
        self.assertEqual(barra.text(), "Playlist: 4/10  (40%)")
        self.assertEqual((barra.value(), barra.maximum()), (4, 10))
        barra.setMaximum(0)
        self.assertEqual(barra.text(), "Playlist: 0/0  (0%)", "sem divisão por zero")


@unittest.skipIf(SEM_QT, "PySide6 não instalado")
class JanelaTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = _app()

    def setUp(self):
        import pen_drive_maker.gui as gui
        from pen_drive_maker import library
        from pen_drive_maker.gui import MainWindow
        from test_engine import ler_id_do_dublê

        self.app = type(self).app
        # Sem rodar deno/ffmpeg de verdade a cada janela: rápido e igual em
        # qualquer máquina. Os arquivos de teste se identificam por marcador.
        self._reais = (gui.find_js_runtime, gui.find_ffmpeg, gui.ejs_package_version,
                       library.read_video_id, library.read_tags)
        gui.find_js_runtime = lambda: "/fake/deno"
        gui.find_ffmpeg = lambda configured="": "/fake/ffmpeg"
        gui.ejs_package_version = lambda: "0.8.0"
        library.read_video_id = ler_id_do_dublê
        library.read_tags = lambda caminho: {}

        MainWindow.PASTA_DADOS = tempfile.mkdtemp()
        self.w = MainWindow()
        self.w.output_edit.setText(tempfile.mkdtemp())

    def tearDown(self):
        import pen_drive_maker.gui as gui
        from pen_drive_maker import library

        if self.w._tarefa is not None:
            self.w._tarefa.wait(20000)
        if self.w.store is not None:
            self.w.store.close()
        # deleteLater só age quando o laço de eventos roda, e aqui ele não roda:
        # sem forçar, as janelas se acumulam e cada troca de tema repinta todas.
        from PySide6.QtCore import QCoreApplication, QEvent

        self.w.deleteLater()
        QCoreApplication.sendPostedEvents(None, QEvent.Type.DeferredDelete)
        (gui.find_js_runtime, gui.find_ffmpeg, gui.ejs_package_version,
         library.read_video_id, library.read_tags) = self._reais

    def test_actions_were_created_on_the_window(self):
        for acao in self.w.ACOES:
            self.assertTrue(hasattr(self.w, acao.atributo), acao.atributo)

    def test_running_state_swaps_which_actions_are_enabled(self):
        self.w._definir_rodando(False)
        self.assertTrue(self.w.act_iniciar.isEnabled())
        self.assertFalse(self.w.act_parar.isEnabled())
        self.w._definir_rodando(True)
        self.assertFalse(self.w.act_iniciar.isEnabled())
        self.assertTrue(self.w.act_parar.isEnabled())
        self.assertFalse(self.w.url_edit.isEnabled(), "não editar a URL rodando")
        self.w._definir_rodando(False)

    def test_only_roles_the_theme_defines(self):
        """Papel inventado não pinta nada e passa despercebido."""
        import re

        from pen_drive_maker.assinatura import tema

        fonte = pathlib.Path("pen_drive_maker/assinatura/tema.py").read_text(encoding="utf-8")
        conhecidos = set(re.findall(r'role="([a-zA-Z]+)"', fonte))
        self.assertTrue(conhecidos)
        for widget in self.w.findChildren(object):
            papel = getattr(widget, "property", None) and widget.property("role")
            if papel:
                self.assertIn(papel, conhecidos, f"papel desconhecido: {papel}")
        self.assertTrue(tema.folha_estilo())

    def test_genre_preview_follows_the_chosen_source(self):
        esperados = {
            "online": "Gênero consultado",
            "playlist": "Nome da playlist",
            "metadata": "Gênero",
            "fixed": self.w.cfg.default_genre,
        }
        for fonte, esperado in esperados.items():
            self.w._selecionar(self.w.genre_source, fonte)
            self.assertEqual(self.w._genero_de_exemplo(), esperado, fonte)

    def test_folder_structure_selector_changes_the_preview(self):
        from pen_drive_maker.organizer import FOLDER_STRUCTURES

        vistos = {}
        for estrutura in FOLDER_STRUCTURES:
            self.w._selecionar(self.w.folder_structure, estrutura)
            vistos[estrutura] = self.w.estrutura.text()
        self.assertEqual(
            len(set(vistos.values())), len(FOLDER_STRUCTURES),
            f"duas opções com o mesmo resultado: {vistos}",
        )
        self.assertIn("Album", vistos["genre_artist_album"])
        self.assertNotIn("Album", vistos["genre_artist"])
        self.assertIn("Artista - Titulo", vistos["genre"])
        self.assertIn("01 - Artista - Titulo", vistos["album"])

    def test_the_selector_offers_every_structure(self):
        from pen_drive_maker.organizer import FOLDER_STRUCTURES

        oferecidas = {
            self.w.folder_structure.itemData(i)
            for i in range(self.w.folder_structure.count())
        }
        self.assertEqual(oferecidas, set(FOLDER_STRUCTURES))

    def test_typing_the_output_folder_updates_the_preview(self):
        self.w.output_edit.setText("/media/MEU_PENDRIVE")
        self.assertIn("MEU_PENDRIVE", self.w.estrutura.text())
        self.w.output_edit.setText("/outra/pasta")
        self.assertIn("outra", self.w.estrutura.text())
        self.assertNotIn("MEU_PENDRIVE", self.w.estrutura.text())

    def test_folder_structure_reaches_the_config(self):
        from pen_drive_maker.organizer import FOLDER_STRUCTURES

        for estrutura in FOLDER_STRUCTURES:
            self.w._selecionar(self.w.folder_structure, estrutura)
            self.assertEqual(self.w.config_atual().folder_structure, estrutura)

    # ---- fila x disco ---------------------------------------------------

    def _aguardar_tarefa(self):
        """As tarefas de biblioteca rodam numa thread; o teste espera o fim."""
        if self.w._tarefa is not None:
            self.assertTrue(self.w._tarefa.wait(20000), "tarefa não terminou")
        for _ in range(5):
            self.app.processEvents()

    def _fila_com_arquivos(self, quantidade=3):
        """Fila já baixada, com arquivos de verdade no disco."""
        from pen_drive_maker.store import QueueStore

        raiz = pathlib.Path(self.w.output_edit.text())
        cfg = self.w.config_atual()
        banco = QueueStore(cfg.db_path())
        arquivos = []
        for i in range(quantidade):
            caminho = raiz / "EDM" / "Artista" / f"m{i}.mp3"
            caminho.parent.mkdir(parents=True, exist_ok=True)
            caminho.write_text(f"PDMID:v{i}")  # o "arquivo" sabe de onde veio
            arquivos.append(caminho)
            banco.add_items([{"video_id": f"v{i}", "url": f"https://x/v{i}", "title": f"M{i}"}])
            banco.mark_done(f"v{i}", str(caminho), "EDM", "Artista", "", f"M{i}")
        banco.set_playlist("https://x/y", "EDM")
        banco.close()
        return raiz, arquivos

    def test_verify_requeues_deleted_files_and_clears_the_tree(self):
        """O caso relatado: apagar as pastas e a árvore continuar mostrando-as."""
        import shutil

        raiz, _ = self._fila_com_arquivos()
        self.w._carregar_estado_anterior()
        self.assertEqual(self.w.tree.topLevelItemCount(), 1, "a árvore deveria mostrar EDM")

        shutil.rmtree(raiz / "EDM")
        self.w.verificar_arquivos()
        self._aguardar_tarefa()

        self.assertEqual(self.w.tree.topLevelItemCount(), 0, "a pasta apagada continua na árvore")
        self.assertEqual(self.w.store.stats().pending, 3)
        self.assertIn("voltaram para a fila", self.w.log_view.toPlainText().lower())

    def test_verify_reports_when_everything_is_in_place(self):
        self._fila_com_arquivos()
        self.w.verificar_arquivos()
        self._aguardar_tarefa()
        self.assertIn("tudo no lugar", self.w.log_view.toPlainText())

    def test_identify_loose_files_links_sure_ones_and_asks_about_doubtful(self):
        import pen_drive_maker.gui as gui
        from pen_drive_maker import identify as ident, library

        raiz, _ = self._fila_com_arquivos()
        (raiz / "Sure - Song One.mp3").write_bytes(b"x")
        (raiz / "Maybe - Song Two.mp3").write_bytes(b"x")
        respostas = {
            "Sure Song One": [{"id": "ok1", "title": "Sure - Song One", "channel": "Sure"}],
            "Maybe Song Two": [{"id": "dv1", "title": "Song Two (cover)", "channel": "Other"}],
        }
        real = (gui.identify, library.read_video_id, gui.refinar_lote)
        infos = {"ok1": {"id": "ok1", "track": "Song One", "artist": "Sure", "album": "Alb"}}
        gui.refinar_lote = lambda store, raiz_, comb, cfg, **kw: ident.refinar_lote(
            store, raiz_, comb, cfg, ler_info=lambda url: infos.get(url.split("=")[-1], {}),
            progresso=kw.get("progresso"), stop=kw.get("stop"), pausa=0)
        self.w._perguntar = lambda *a: True
        gui.identify = lambda store, raiz_, rels, **kw: ident.identify(
            store, raiz_, rels, busca=lambda c: respostas.get(c, []), pausa=0,
            progresso=kw.get("progresso"), stop=kw.get("stop"))
        library.read_video_id = lambda c: (
            c.read_text().split(":")[1] if c.read_text().startswith("PDMID:") else None)
        perguntadas = []
        self.w._confirmar_duvidas = lambda duvidas: perguntadas.extend(duvidas) or duvidas
        try:
            self.w.identificar_soltos()
            self._aguardar_tarefa()
        finally:
            gui.identify, library.read_video_id, gui.refinar_lote = real
        organizado = self.w.store.get_item("ok1")
        self.assertNotEqual(organizado.relpath, "Sure - Song One.mp3", "deveria ter ido para a pasta ideal")
        self.assertIn("Sure", organizado.relpath)
        self.assertTrue((raiz / organizado.relpath).is_file())
        self.assertFalse((raiz / "Sure - Song One.mp3").exists())
        self.assertEqual(len(perguntadas), 1)
        self.assertIsNotNone(self.w.store.get_item("dv1"), "a dúvida confirmada deveria vincular")

    def test_identify_with_nothing_loose_says_so(self):
        self._fila_com_arquivos()
        self.w._perguntar = lambda *a: True
        self.w.identificar_soltos()
        self._aguardar_tarefa()
        self.assertIn("nenhum arquivo solto", self.w.log_view.toPlainText().lower())

    # ---- página da biblioteca ---------------------------------------------

    def _abrir_biblioteca(self):
        self._fila_com_arquivos()
        self.w.mostrar_biblioteca()
        return self.w.pagina_biblioteca

    def _selecionar_linhas(self, pagina, linhas):
        from PySide6.QtCore import QItemSelectionModel

        selecao = pagina.tabela.selectionModel()
        selecao.clearSelection()
        for linha in linhas:
            selecao.select(
                pagina.filtro.index(linha, 0),
                QItemSelectionModel.SelectionFlag.Select | QItemSelectionModel.SelectionFlag.Rows,
            )

    def test_page_buttons_show_which_page_is_visible(self):
        self.assertTrue(self.w.act_pg_baixar.isChecked())
        self.w.mostrar_biblioteca()
        self.assertTrue(self.w.act_pg_biblioteca.isChecked())
        self.assertFalse(self.w.act_pg_baixar.isChecked())
        self.assertIs(self.w.pilha.currentWidget(), self.w.pagina_biblioteca)
        self.w.act_pg_baixar.trigger()  # como um clique
        self.assertIs(self.w.pilha.currentWidget(), self.w.pagina_baixar)
        self.assertFalse(self.w.act_pg_biblioteca.isChecked())

    def test_table_starts_in_arrival_order(self):
        pagina = self._abrir_biblioteca()
        titulos = [pagina.filtro.index(i, 1).data() for i in range(pagina.filtro.rowCount())]
        self.assertEqual(titulos, ["M0", "M1", "M2"])

    def test_library_page_lists_every_track(self):
        pagina = self._abrir_biblioteca()
        self.assertIs(self.w.pilha.currentWidget(), pagina)
        self.assertEqual(pagina.filtro.rowCount(), 3)
        self.assertIn("3 faixa(s)", pagina.resumo.text())

    def test_search_filters_the_table(self):
        pagina = self._abrir_biblioteca()
        pagina.busca.setText("M1")
        self.assertEqual(pagina.filtro.rowCount(), 1)

    def test_selection_actions_need_a_selection(self):
        pagina = self._abrir_biblioteca()
        self.assertFalse(self.w.act_sel_mover.isEnabled())
        self._selecionar_linhas(pagina, [0])
        self.assertTrue(self.w.act_sel_mover.isEnabled())
        self.assertIn("1 faixa(s) selecionada", pagina.rotulo_selecao.text())

    def test_move_selection_into_a_folder_pins_it(self):
        pagina = self._abrir_biblioteca()
        raiz = pathlib.Path(self.w.output_edit.text())
        self._selecionar_linhas(pagina, [0])
        self.w._pedir_pasta = lambda titulo, inicio: str(raiz / "Carro")
        (raiz / "Carro").mkdir()
        self.w.mover_selecao()
        item = self.w.store.get_item("v0")
        self.assertEqual(item.relpath, "Carro/m0.mp3")
        self.assertTrue(item.pinned)
        self.assertTrue((raiz / "Carro" / "m0.mp3").exists())

    def test_moving_outside_the_library_is_refused(self):
        pagina = self._abrir_biblioteca()
        self._selecionar_linhas(pagina, [0])
        self.w._pedir_pasta = lambda titulo, inicio: tempfile.mkdtemp()
        avisos = []
        from PySide6.QtWidgets import QMessageBox

        original = QMessageBox.warning
        QMessageBox.warning = lambda *a, **k: avisos.append(a)
        try:
            self.w.mover_selecao()
        finally:
            QMessageBox.warning = original
        self.assertTrue(avisos)
        self.assertFalse(self.w.store.get_item("v0").pinned)

    def test_remove_selection_can_delete_the_files(self):
        pagina = self._abrir_biblioteca()
        raiz = pathlib.Path(self.w.output_edit.text())
        self._selecionar_linhas(pagina, [0])
        self.w._confirmar_remocao = lambda quantidade: True
        self.w.remover_selecao()
        self.assertFalse((raiz / "EDM" / "Artista" / "m0.mp3").exists())
        self.assertEqual(pagina.filtro.rowCount(), 2, "removidas somem da lista padrão")

    def test_removing_can_be_cancelled(self):
        pagina = self._abrir_biblioteca()
        self._selecionar_linhas(pagina, [0])
        self.w._confirmar_remocao = lambda quantidade: None
        self.w.remover_selecao()
        self.assertEqual(self.w.store.stats().done, 3)

    def test_export_and_import_through_the_window(self):
        self._abrir_biblioteca()
        arquivo = pathlib.Path(tempfile.mkdtemp()) / "bib.json"
        self.w._pedir_arquivo = lambda salvar: str(arquivo)
        self.w.exportar()
        self.assertTrue(arquivo.exists())

        self.w.output_edit.setText(tempfile.mkdtemp())
        self.w.importar()
        self.assertEqual(self.w.store.stats().pending, 3)
        self.assertIn("Clique em Iniciar", self.w.log_view.toPlainText())

    def test_copy_to_another_drive(self):
        self._abrir_biblioteca()
        destino = pathlib.Path(tempfile.mkdtemp())
        self.w._pedir_pasta = lambda titulo, inicio: str(destino)
        self.w._escolher_modo_copia = lambda: True
        self.w._perguntar = lambda *a, **k: True  # usar o destino depois
        self.w.copiar_para()
        self._aguardar_tarefa()
        self.assertTrue((destino / "EDM" / "Artista" / "m0.mp3").exists())
        self.assertEqual(pathlib.Path(self.w.output_edit.text()).resolve(), destino.resolve())
        self.assertEqual(self.w.store.stats().done, 3)

    def test_copy_into_the_library_itself_is_refused(self):
        self._abrir_biblioteca()
        raiz = pathlib.Path(self.w.output_edit.text())
        self.w._pedir_pasta = lambda titulo, inicio: str(raiz / "EDM")
        chamado = []
        self.w._escolher_modo_copia = lambda: chamado.append(1)
        from PySide6.QtWidgets import QMessageBox

        original = QMessageBox.warning
        QMessageBox.warning = lambda *a, **k: None
        try:
            self.w.copiar_para()
        finally:
            QMessageBox.warning = original
        self.assertEqual(chamado, [], "nem deveria perguntar o modo")

    def test_actions_are_disabled_while_a_library_task_runs(self):
        self._abrir_biblioteca()
        self.w._ocupado = True
        self.w.atualizar_acoes()
        self.assertFalse(self.w.act_iniciar.isEnabled())
        self.assertFalse(self.w.act_exportar.isEnabled())
        self.w._ocupado = False
        self.w.atualizar_acoes()
        self.assertTrue(self.w.act_iniciar.isEnabled())

    def test_status_column_follows_the_theme(self):
        from PySide6.QtCore import Qt

        pagina = self._abrir_biblioteca()
        indice = pagina.modelo.index(0, 0)
        antes = pagina.modelo.data(indice, Qt.ItemDataRole.ForegroundRole).name()
        self.w.alternar_tema()
        depois = pagina.modelo.data(indice, Qt.ItemDataRole.ForegroundRole).name()
        self.w.alternar_tema()
        self.assertNotEqual(antes, depois)

    def test_opening_the_program_shows_the_previous_queue_checked_against_disk(self):
        import shutil

        raiz, _ = self._fila_com_arquivos()
        shutil.rmtree(raiz / "EDM")
        self.w._carregar_estado_anterior()
        self.assertEqual(self.w.tree.topLevelItemCount(), 0)
        self.assertIn("0 de 3 músicas", self.w.contadores.text())
        self.assertIn("3 na fila", self.w.contadores.text())

    def test_reset_clears_queue_history_and_tree_but_keeps_the_files(self):
        raiz, arquivos = self._fila_com_arquivos()
        self.w._carregar_estado_anterior()
        self.w._perguntar = lambda *a, **k: True

        self.w.limpar_fila()

        self.assertEqual(self.w.store.stats().total, 0)
        self.assertEqual(self.w.tree.topLevelItemCount(), 0)
        self.assertIn("Aguardando o link", self.w.contadores.text())
        self.assertTrue(all(a.exists() for a in arquivos), "nenhum arquivo pode ser apagado")

    def test_reset_can_be_cancelled(self):
        self._fila_com_arquivos()
        self.w._carregar_estado_anterior()
        self.w._perguntar = lambda *a, **k: False
        self.w.limpar_fila()
        self.assertEqual(self.w.store.stats().done, 3)
        self.assertEqual(self.w.tree.topLevelItemCount(), 1)

    def test_reset_explains_that_files_are_kept(self):
        """A confirmação tem de dizer o que acontece, antes de o usuário aceitar."""
        self._fila_com_arquivos()
        mostrado = {}

        def espiao(titulo, texto, detalhe, seguir):
            mostrado.update(titulo=titulo, texto=texto, detalhe=detalhe)
            return False

        self.w._perguntar = espiao
        self.w.limpar_fila()
        self.assertIn("Nenhum arquivo é apagado", mostrado["detalhe"])
        self.assertIn("Verificar", mostrado["detalhe"], "deve indicar como evitar rebaixar")
        self.assertIn("baixadas outra vez", mostrado["detalhe"])

    def test_every_queue_action_explains_itself(self):
        for atributo in ("act_verificar", "act_requeue", "act_reextrair", "act_limpar_fila",
                         "act_reorganizar", "act_exportar", "act_importar", "act_copiar",
                         "act_sel_mover", "act_sel_remover"):
            acao = getattr(self.w, atributo)
            self.assertTrue(len(acao.toolTip()) > 30, f"{atributo} sem explicação")

    def test_a_store_deleted_behind_our_back_is_reopened(self):
        self._fila_com_arquivos()
        cfg = self.w.config_atual()
        self.w._abrir_store(cfg)
        self.w.store.close()
        cfg.db_path().unlink()
        for extra in cfg.db_path().parent.glob("queue.db-*"):
            extra.unlink()
        novo = self.w._abrir_store(cfg)
        self.assertEqual(novo.stats().total, 0)

    def test_log_is_repainted_when_the_theme_changes(self):
        from pen_drive_maker.assinatura import tema

        self.w.registrar("error", "falha de teste")
        antes = tema.atual().bad
        self.w.alternar_tema()
        depois = tema.atual().bad
        self.assertNotEqual(antes, depois, "a paleta deveria ter mudado")
        self.assertIn("falha de teste", self.w.log_view.toPlainText())
        self.w.alternar_tema()

    def test_log_escapes_html(self):
        self.w.registrar("info", "<b>não</b> é marcação & tal")
        self.assertIn("<b>não</b> é marcação & tal", self.w.log_view.toPlainText())

    def test_debug_lines_are_hidden_unless_asked(self):
        self.w.verbose_log.setChecked(False)
        self.w.registrar("debug", "detalhe interno")
        self.assertNotIn("detalhe interno", self.w.log_view.toPlainText())
        self.w.verbose_log.setChecked(True)
        self.w.registrar("debug", "detalhe interno")
        self.assertIn("detalhe interno", self.w.log_view.toPlainText())

    def test_advanced_options_round_trip(self):
        from pen_drive_maker.gui import OpcoesAvancadas

        cfg = self.w.config_atual()
        cfg.jitter = 7.0
        dialogo = OpcoesAvancadas(cfg, self.w)
        dialogo.jitter.setValue(42.0)
        dialogo.group_subgenres.setChecked(False)
        aplicado = dialogo.aplicar(cfg)
        self.assertEqual(aplicado.jitter, 42.0)
        self.assertFalse(aplicado.group_subgenres)

    def test_genre_groups_dialog_previews_and_saves_custom_rules(self):
        from pen_drive_maker.genre import GRUPOS, groups_to_text
        from pen_drive_maker.gui import GruposDeGenero

        dialogo = GruposDeGenero("", self.w)
        self.assertEqual(dialogo.editor.toPlainText(), groups_to_text(GRUPOS))
        self.assertEqual(dialogo.texto(), "", "as regras padrão não ficam congeladas na config")

        dialogo.exemplo.setText("Bollywood")
        self.assertEqual(dialogo.resultado.text(), "Bollywood", "ignorado: mostra o original")
        dialogo.editor.setPlainText("Balada: pop, rock\nDanca: dance, house")
        dialogo.exemplo.setText("Dance Pop")
        self.assertEqual(dialogo.resultado.text(), "Balada")
        self.assertEqual(dialogo.texto(), "Balada: pop, rock\nDanca: dance, house")

        dialogo._restaurar()
        self.assertEqual(dialogo.texto(), "")

    def test_options_carry_the_genre_rules_into_the_config(self):
        from pen_drive_maker.gui import OpcoesAvancadas

        cfg = self.w.config_atual()
        cfg.genre_groups = "Balada: pop, rock"
        dialogo = OpcoesAvancadas(cfg, self.w)
        self.assertEqual(dialogo._genre_groups, "Balada: pop, rock")
        dialogo.genre_per_artist.setChecked(False)
        dialogo.genre_keep_unmapped.setChecked(True)
        aplicado = dialogo.aplicar(cfg)
        self.assertEqual(aplicado.genre_groups, "Balada: pop, rock")
        self.assertFalse(aplicado.genre_per_artist)
        self.assertTrue(aplicado.genre_keep_unmapped)
        self.assertEqual(aplicado.genre_group_map(), {"Balada": ("pop", "rock")})

    def test_options_carry_the_concurrency_settings(self):
        from pen_drive_maker.gui import OpcoesAvancadas

        cfg = self.w.config_atual()
        dialogo = OpcoesAvancadas(cfg, self.w)
        self.assertEqual((dialogo.max_downloads.value(), dialogo.max_conversions.value()), (2, 2))
        dialogo.max_downloads.setValue(4)
        dialogo.max_conversions.setValue(3)
        aplicado = dialogo.aplicar(cfg)
        self.assertEqual((aplicado.max_downloads, aplicado.max_conversions), (4, 3))

    def test_the_bars_show_counts_and_what_is_happening_now(self):
        from pen_drive_maker.store import QueueStats

        self.w._ao_stats(QueueStats(total=10, done=3, failed=1, pending=6))
        self.assertIn("4 de 10 músicas", self.w.barra_playlist.text())
        self.w._ao_progresso(62.0, "2 baixando (62%) · 1 convertendo")
        self.assertEqual(self.w.barra_faixa.value(), 62)
        self.assertIn("2 baixando", self.w.barra_faixa.text())
        self.assertIn("1 convertendo", self.w.barra_faixa.text())

    def test_window_follows_the_megui_skeleton(self):
        from pen_drive_maker.assinatura.barra_titulo import BarraTitulo

        self.assertEqual(BarraTitulo.ALTURA, 44)
        self.assertEqual(self.w.faixa_abas.height(), 44)
        self.assertEqual(self.w.statusBar().maximumHeight(), 28)
        # ordem: abas -> ações -> conteúdo
        corpo = self.w.centralWidget().layout()
        self.assertIs(corpo.itemAt(0).widget(), self.w.faixa_abas)
        self.assertIs(corpo.itemAt(1).widget(), self.w.toolbar)

    def test_pages_are_tabs_not_toolbar_buttons(self):
        from PySide6.QtWidgets import QToolButton

        botoes = self.w.faixa_abas.findChildren(QToolButton)
        self.assertEqual([b.text() for b in botoes], ["Baixar", "Biblioteca"])
        self.assertTrue(all(b.isCheckable() for b in botoes))

    def test_primary_action_floats_and_mirrors_the_action(self):
        botao = self.w.botao_primario
        self.assertEqual(botao.objectName(), "acaoPrimaria")
        self.assertIs(botao.parentWidget(), self.w.area)
        self.assertIsNotNone(botao.graphicsEffect(), "o brilho é do acento")
        self.w._definir_rodando(True)
        self.assertFalse(botao.isEnabled(), "espelha a ação: parada ou rodando")
        self.w._definir_rodando(False)
        self.assertTrue(botao.isEnabled())
        self.assertEqual(botao.text(), "Iniciar / retomar")
        # só ela leva o acento cheio: nenhuma outra ação é flutuante
        self.assertEqual([a.atributo for a in self.w.ACOES if a.onde == "flutuante"],
                         ["act_iniciar"])

    # ---- página inicial: direta, sem layout de desenvolvedor --------------

    def test_home_shows_only_the_essentials_up_front(self):
        """Link, pasta e andamento. O resto fica à mão, mas não à vista."""
        self.w.show()
        self.app.processEvents()
        visiveis = (self.w.url_edit, self.w.output_edit, self.w.resumo_opcoes,
                    self.w.botao_ajustes, self.w.contadores, self.w.barra_playlist,
                    self.w.rotulo_status)
        for widget in visiveis:
            self.assertTrue(widget.isVisible(), widget.objectName() or type(widget).__name__)
        escondidos = (self.w.painel_ajustes, self.w.audio_format, self.w.folder_structure,
                      self.w.genre_source, self.w.cookies_mode, self.w.min_interval,
                      self.w.estrutura, self.w.caixa_log, self.w.log_view, self.w.tree,
                      self.w.barra_faixa)
        for widget in escondidos:
            self.assertFalse(widget.isVisible(), type(widget).__name__)

    def test_folder_tree_lives_in_a_dialog_not_on_the_page(self):
        self.assertFalse(self.w.pagina_baixar.isAncestorOf(self.w.tree))
        self.w.ver_pastas()
        try:
            self.assertIs(self.w.tree.window(), self.w._dialogo_pastas)
            self.assertTrue(self.w._dialogo_pastas.isVisible())
        finally:
            self.w._dialogo_pastas.close()

    def test_adjust_button_reveals_and_hides_the_details(self):
        self.w.show()
        self.w.botao_ajustes.setChecked(True)
        self.assertTrue(self.w.painel_ajustes.isVisible())
        self.assertEqual(self.w.botao_ajustes.text(), "Fechar ajustes")
        self.w.botao_ajustes.setChecked(False)
        self.assertFalse(self.w.painel_ajustes.isVisible())

    def test_one_line_summary_follows_the_options(self):
        self.w._selecionar(self.w.audio_format, "m4a")
        self.w._selecionar(self.w.folder_structure, "genre")
        self.w._selecionar(self.w.genre_source, "playlist")
        resumo = self.w.resumo_opcoes.text()
        self.assertIn("M4A", resumo)
        self.assertIn("Somente gênero", resumo)
        self.assertIn("nome da playlist", resumo)
        self.w._selecionar(self.w.cookies_mode, "browser")
        self.assertIn("cookies do navegador", self.w.resumo_opcoes.text())

    def test_an_error_opens_the_details_on_its_own(self):
        self.w.show()
        self.assertFalse(self.w.caixa_log.isVisible())
        self.w.registrar("error", "algo deu errado")
        self.assertTrue(self.w.caixa_log.isVisible(), "o que falhou não pode ficar escondido")
        self.assertEqual(self.w.botao_detalhes.text(), "Ocultar detalhes")

    def test_idle_status_reads_as_ready_not_as_a_state_machine(self):
        self.w._ao_status("Ocioso")
        self.assertEqual(self.w.rotulo_status.text(), "Pronto para baixar")
        self.w._ao_status("[2/5] Faded")
        self.assertEqual(self.w.rotulo_status.text(), "[2/5] Faded")

    def test_per_track_bar_appears_only_while_something_runs(self):
        self.w.show()
        self.assertFalse(self.w.barra_faixa.isVisible())
        self.w._definir_rodando(True)
        self.assertTrue(self.w.barra_faixa.isVisible())
        self.w._definir_rodando(False)
        self.assertFalse(self.w.barra_faixa.isVisible())

    def test_counters_say_it_in_plain_words(self):
        from pen_drive_maker.store import QueueStats

        self.w._ao_stats(QueueStats(total=10, done=7, failed=1, pending=2))
        self.assertEqual(self.w.contadores.text(),
                         "7 de 10 músicas baixadas · 2 na fila · 1 com falha")

    def test_the_column_is_narrow_and_centered(self):
        from pen_drive_maker.gui import COLUNA_MAX

        self.assertLessEqual(COLUNA_MAX, 1440)
        coluna = self.w.url_edit.parentWidget()
        while coluna is not None and coluna.maximumWidth() > 5000:
            coluna = coluna.parentWidget()
        self.assertIsNotNone(coluna)
        self.assertEqual(coluna.maximumWidth(), COLUNA_MAX)

    def test_footer_shows_the_version(self):
        from pen_drive_maker import __version__

        rotulos = [r.text() for r in self.w.statusBar().findChildren(QLabel)]
        self.assertIn("v%s" % __version__, rotulos)

    def test_options_open_when_preferences_come_back_as_text(self):
        """O QSettings do Windows devolve "true"/"false" como texto."""
        from pen_drive_maker.config import AppConfig
        from pen_drive_maker.gui import OpcoesAvancadas

        dados = {k: ("true" if v is True else "false" if v is False else v)
                 for k, v in AppConfig().to_dict().items()}
        dados["group_subgenres"] = "false"
        cfg = AppConfig.from_dict(dados)
        self.assertIs(cfg.group_subgenres, False, '"false" não pode virar verdadeiro')
        dialogo = OpcoesAvancadas(cfg, self.w)
        self.assertFalse(dialogo.group_subgenres.isChecked())

    def test_a_failure_opening_the_options_is_shown_not_swallowed(self):
        import pen_drive_maker.gui as gui

        real, avisos = gui.OpcoesAvancadas, []

        def quebra(*a, **k):
            raise TypeError("falha de teste")

        gui.OpcoesAvancadas = quebra
        self.w_critical = gui.QMessageBox.critical
        gui.QMessageBox.critical = staticmethod(lambda *a: avisos.append(a[2]))
        try:
            self.w.abrir_opcoes()
        finally:
            gui.OpcoesAvancadas = real
            gui.QMessageBox.critical = self.w_critical
        self.assertTrue(avisos and "falha de teste" in avisos[0])
        self.assertIn("falha de teste", self.w.log_view.toPlainText())


if __name__ == "__main__":
    unittest.main()
