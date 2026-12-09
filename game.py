import os
import random
import sys

import pygame

import settings as S
from assets import Assets
from recorde import Recorde
from sprites import Cenario, Dinossauro, Fogueira, Sol
from ui import Fontes, etiqueta, montar_botoes, painel, texto

MENU, JOGANDO, PAUSA, FIM = "menu", "jogando", "pausa", "fim"


class Game:
    def __init__(self, tela_cheia=True):
        pygame.init()
        pygame.display.set_caption(S.TITULO)
        self.tela = None
        if tela_cheia:
            try:
                self.tela = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
            except pygame.error as erro:
                # Windows sem memoria de video/GDI para a tela cheia: abre em janela
                print("Tela cheia falhou, abrindo em janela:", erro)
        if self.tela is None:
            self.tela = pygame.display.set_mode(S.JANELA_TAMANHO)
        self.W, self.H = self.tela.get_size()
        self.clock = pygame.time.Clock()

        self.assets = Assets(self.W, self.H)
        self.k = self.assets.k
        self.fontes = Fontes(self.H)
        self.esp = max(3, round(self.H / 270))          # espessura das bordas
        self.recorde = Recorde()

        self.escurecer = pygame.Surface((self.W, self.H), pygame.SRCALPHA)
        self.escurecer.fill((10, 6, 2, 150))

        self.cenario = Cenario(self.assets, S.PARALLAX_CEU)
        self.sol = Sol(self.assets)
        self.dino = Dinossauro(self.assets)
        self.obstaculos = pygame.sprite.Group()

        self._iniciar_musica()
        self._iniciar_easter()

        self.rodando = True
        self.estado = MENU
        self.botoes, self.sel = [], 0
        self.ir_para_menu()

    # ------------------------------------------------------------------ musica
    def _iniciar_musica(self):
        """Toca a musica em loop em duas trilhas: base (zabumba, baixo, sanfona) e triangulo."""
        self.musica_ligada = False
        self.musica_muda = False
        self.canal_base = None
        self.canal_tri = None
        pasta = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")
        arq_base = os.path.join(pasta, getattr(S, "MUSICA_BASE", "musica_base.wav"))
        arq_tri = os.path.join(pasta, getattr(S, "MUSICA_TRIANGULO", "musica_triangulo.wav"))
        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init()
            pygame.mixer.set_num_channels(max(8, pygame.mixer.get_num_channels()))
            for arq in (arq_base, arq_tri):
                if not os.path.exists(arq):
                    print("Sem musica: nao achei o arquivo:", arq)
                    print("Arquivos que existem nessa pasta:", os.listdir(pasta))
                    return
            self.som_base = pygame.mixer.Sound(arq_base)
            self.som_tri = pygame.mixer.Sound(arq_tri)
            self.canal_base = self.som_base.play(loops=-1)     # -1 = repete para sempre
            self.canal_tri = self.som_tri.play(loops=-1)
            self.musica_ligada = True
            vol = getattr(S, "MUSICA_VOLUME", 0.5)
            self.canal_base.set_volume(vol)
            self.canal_tri.set_volume(vol)
            print("Musica tocando (base + triangulo)")
        except pygame.error as erro:
            print("Sem musica (erro do pygame):", erro)

    def _ajustar_musica(self):
        if self.som_easter is not None:
            self.som_easter.set_volume(0.0 if self.musica_muda else 1.0)
        # Aplica o volume: M muda tudo; o triangulo cala enquanto o dino esta no ar;
        # durante o easter egg a musica de fundo cala.
        if not self.musica_ligada:
            return
        vol = 0.0 if (self.musica_muda or self.easter_ativo) else getattr(S, "MUSICA_VOLUME", 0.5)
        no_ar = self.estado == JOGANDO and not self.dino.no_chao
        self.canal_base.set_volume(vol)
        self.canal_tri.set_volume(0.0 if no_ar else vol)

    # ------------------------------------------------------------------ easter egg
    def _iniciar_easter(self):
        """Carrega a imagem (4x2 quadros) e o som do easter egg 'six seven'."""
        self.easter_ativo = False
        self.easter_t0 = 0
        self.easter_dur = 4.0
        self.easter_quadros = []
        self.som_easter = None
        pasta = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")
        try:
            folha = pygame.image.load(os.path.join(pasta, S.EASTER_IMAGEM)).convert_alpha()
            cw, ch = folha.get_width() // 4, folha.get_height() // 2
            alt = int(self.H * 0.80)
            larg = int(cw * alt / ch)
            for i in range(8):
                col, lin = i % 4, i // 4
                q = folha.subsurface((col * cw, lin * ch, cw, ch))
                self.easter_quadros.append(pygame.transform.scale(q, (larg, alt)))
        except (pygame.error, FileNotFoundError) as erro:
            print("Easter egg sem imagem:", erro)
        for ext in (".wav", ".ogg", ".mp3"):
            caminho = os.path.join(pasta, S.EASTER_SOM + ext)
            if os.path.exists(caminho):
                try:
                    self.som_easter = pygame.mixer.Sound(caminho)
                    self.easter_dur = min(15.0, max(2.0, self.som_easter.get_length()))
                except pygame.error as erro:
                    print("Easter egg sem som:", erro)
                break

    def _ativar_easter(self):
        self.easter_ativo = True
        self.easter_t0 = pygame.time.get_ticks()
        if self.som_easter is not None:
            self.som_easter.play()

    def _parar_easter(self):
        if self.easter_ativo and self.som_easter is not None:
            self.som_easter.stop()
        self.easter_ativo = False

    def _desenhar_easter(self):
        if not self.easter_quadros:
            return
        self.tela.blit(self.escurecer, (0, 0))
        quadro = int((pygame.time.get_ticks() - self.easter_t0) / 1000 * 6) % len(self.easter_quadros)
        img = self.easter_quadros[quadro]
        self.tela.blit(img, img.get_rect(center=(self.W // 2, int(self.H * 0.55))))

    def alternar_musica(self):
        """Tecla M: liga/desliga a musica."""
        self.musica_muda = not self.musica_muda
        self._ajustar_musica()

    # ------------------------------------------------------------------ estados
    def ir_para_menu(self):
        self._parar_easter()
        self.estado = MENU
        pygame.mouse.set_visible(True)
        self.dino = Dinossauro(self.assets)
        self.obstaculos.empty()
        self._botoes([("JOGAR", self.novo_jogo), ("SAIR", self.sair)], topo=0.40)

    def novo_jogo(self):
        self._parar_easter()
        self.estado = JOGANDO
        pygame.mouse.set_visible(False)
        self.dino = Dinossauro(self.assets)
        self.obstaculos.empty()
        self.pontos = 0.0
        self.velocidade = S.VELOCIDADE_INICIAL * self.k
        self.falta_para_spawn = self.W * random.uniform(*S.PRIMEIRA_FOGUEIRA)
        self.bateu_recorde = False
        self.recorde_inicial = self.recorde.valor

    def pausar(self):
        self.estado = PAUSA
        pygame.mouse.set_visible(True)
        self._botoes([("CONTINUAR", self.continuar), ("MENU", self.ir_para_menu)], topo=0.42)

    def continuar(self):
        self.estado = JOGANDO
        pygame.mouse.set_visible(False)

    def fim_de_jogo(self):
        self.estado = FIM
        self.tempo_fim = pygame.time.get_ticks()
        self.bateu_recorde = self.recorde.registrar(int(self.pontos))
        if self.dino.sequencia == S.EASTER_PULOS:    # easter egg: 7 pulos seguidos e morreu na fogueira
            self._ativar_easter()
        pygame.mouse.set_visible(True)
        self._botoes([("JOGAR DE NOVO", self.novo_jogo), ("MENU", self.ir_para_menu)], topo=0.56)

    def sair(self):
        self.rodando = False

    def _botoes(self, itens, topo):
        H = self.H
        self.botoes = montar_botoes(
            itens, self.W // 2, int(H * topo), int(H * 0.62), int(H * 0.105), int(H * 0.03)
        )
        self.sel = 0

    # ------------------------------------------------------------------ loop
    def run(self):
        while self.rodando:
            self.clock.tick(S.FPS)
            self.eventos()
            self.atualizar()
            self.desenhar()
            pygame.display.flip()
        pygame.quit()
        sys.exit()

    # ------------------------------------------------------------------ entrada
    def eventos(self):
        for ev in pygame.event.get():
            if ev.type == pygame.QUIT:
                self.sair()
                return
            if ev.type == getattr(pygame, "WINDOWFOCUSLOST", -1) and self.estado == JOGANDO:
                self.pausar()
                continue
            if ev.type == pygame.KEYDOWN and ev.key == pygame.K_m:
                self.alternar_musica()
                continue

            if self.estado == JOGANDO:
                self._evento_jogo(ev)
            else:
                self._evento_menu(ev)

    def _evento_jogo(self, ev):
        if ev.type == pygame.KEYDOWN:
            if ev.key in (pygame.K_SPACE, pygame.K_UP, pygame.K_w):
                self.dino.pular()
            elif ev.key in (pygame.K_ESCAPE, pygame.K_p):
                self.pausar()
        elif ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
            self.dino.pular()

    def _evento_menu(self, ev):
        # logo depois da morte ignora entradas para o "espaco" do pulo nao reiniciar sem querer
        if self.estado == FIM and pygame.time.get_ticks() - self.tempo_fim < 700:
            return
        if ev.type == pygame.KEYDOWN:
            if ev.key in (pygame.K_UP, pygame.K_w):
                self.sel = (self.sel - 1) % len(self.botoes)
            elif ev.key in (pygame.K_DOWN, pygame.K_s):
                self.sel = (self.sel + 1) % len(self.botoes)
            elif ev.key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE):
                self.botoes[self.sel].acao()
            elif ev.key == pygame.K_p and self.estado == PAUSA:
                self.continuar()
            elif ev.key == pygame.K_ESCAPE:
                if self.estado == MENU:
                    self.sair()
                elif self.estado == PAUSA:
                    self.continuar()
                else:
                    self.ir_para_menu()
        elif ev.type == pygame.MOUSEMOTION:
            for i, b in enumerate(self.botoes):
                if b.rect.collidepoint(ev.pos):
                    self.sel = i
        elif ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
            for b in self.botoes:
                if b.rect.collidepoint(ev.pos):
                    b.acao()
                    break

    # ------------------------------------------------------------------ logica
    def atualizar(self):
        if self.estado == MENU:
            self.cenario.update(S.VELOCIDADE_MENU * self.k)
            self.sol.update()
            self.dino.update(S.VELOCIDADE_MENU * self.k)
        elif self.estado == JOGANDO:
            self._atualizar_jogo()
        if self.easter_ativo and pygame.time.get_ticks() - self.easter_t0 > self.easter_dur * 1000:
            self._parar_easter()
        self._ajustar_musica()

    def _atualizar_jogo(self):
        v = self.velocidade
        self.cenario.update(v)
        self.sol.update()
        self.dino.update(v)
        self.obstaculos.update(v)

        self.pontos += v * S.PONTO_POR_PIXEL / self.k
        self.velocidade = min(S.VELOCIDADE_MAXIMA * self.k, v + S.ACELERACAO * self.k)

        self.falta_para_spawn -= v
        if self.falta_para_spawn <= 0:
            self._gerar_obstaculos()

        for ob in self.obstaculos:
            if self.dino.hitbox.colliderect(ob.hitbox):
                self.fim_de_jogo()
                return

    def _gerar_obstaculos(self):
        """Sorteia um grupo de 1 a 3 fogueiras e quando vem o proximo grupo."""
        qtd = 1
        if self.pontos >= S.DUPLA_APARECE and random.random() < S.CHANCE_DUPLA:
            qtd = 2
            if self.pontos >= S.TRIPLA_APARECE and random.random() < S.CHANCE_TRIPLA:
                qtd = 3
        x0 = self.W + self.assets.fogueira.largura
        x = x0
        for i in range(qtd):
            if i:
                x += random.uniform(*S.ESPACO_GRUPO) * self.H
            self.obstaculos.add(Fogueira(self.assets, x))
        largura_grupo = x - x0                      # distancia da primeira a ultima do grupo

        extra = min(random.expovariate(1.0 / S.INTERVALO_EXTRA_MEDIO), S.INTERVALO_EXTRA_MAX)
        self.falta_para_spawn = (S.INTERVALO_MIN + extra) * self.velocidade + largura_grupo

    # ------------------------------------------------------------------ desenho
    def desenhar(self):
        tela = self.tela
        self.cenario.draw_fundo(tela)
        tela.blit(self.sol.image, self.sol.rect)
        self.cenario.draw_chao(tela)

        for ob in self.obstaculos:
            self._sombra(tela, ob.x, 0.11)
        self._sombra(tela, self.dino.x + 0.02 * self.H, 0.15, self.dino.altura_no_ar)
        for ob in self.obstaculos:
            tela.blit(ob.image, ob.rect)
        tela.blit(self.dino.image, self.dino.rect)

        if self.estado == MENU:
            self._desenhar_menu()
        elif self.estado in (JOGANDO, PAUSA, FIM):
            self._desenhar_hud()
            if self.estado == PAUSA:
                self._desenhar_pausa()
            elif self.estado == FIM:
                self._desenhar_fim()
                if self.easter_ativo:
                    self._desenhar_easter()

    def _sombra(self, tela, cx, largura, altura_no_ar=0.0):
        """Sombra no chao; encolhe e some um pouco quando o dino esta no ar."""
        fator = max(0.45, 1 - altura_no_ar / (0.5 * self.H))
        w = max(4, int(self.H * largura * fator))
        h = max(2, int(w * 0.18))
        s = pygame.transform.scale(self.assets.sombra, (w, h))
        tela.blit(s, (int(cx - w / 2), self.assets.chao_y - h // 2))

    def _desenhar_hud(self):
        pontos = int(self.pontos)
        margem = int(self.H * 0.04)
        r1 = etiqueta(self.tela, "PONTOS", f"{pontos:05d}", (margem, margem), self.fontes, self.esp)
        novo = pontos > self.recorde_inicial and self.recorde_inicial > 0
        valor = max(pontos, self.recorde.valor)
        etiqueta(self.tela, "RECORDE", f"{valor:05d}", (margem, r1.bottom + self.esp * 4),
                 self.fontes, self.esp, destaque=novo)

    def _desenhar_menu(self):
        tela, H, W, esp = self.tela, self.H, self.W, self.esp
        # faixa do titulo
        largura = int(min(W * 0.66, H * 1.45))            # largura fixa: nunca cobre o sol
        frac = 0.115
        fonte_t = self.fontes.get(frac)
        w_texto = fonte_t.size("DINOSSAURO ARRETADO")[0]
        if w_texto > largura - H * 0.08:                  # encolhe o titulo para caber no painel
            frac *= (largura - H * 0.08) / w_texto
            fonte_t = self.fontes.get(frac)
        sub = self.fontes.get(0.034)
        rect = pygame.Rect(0, 0, largura, int(H * 0.25))
        rect.center = (W // 2, int(H * 0.19))
        painel(tela, rect, esp)
        texto(tela, "DINOSSAURO ARRETADO", fonte_t, S.TINTA, centro=(rect.centerx, rect.top + int(rect.h * 0.40)))
        texto(tela, "o dinossauro quer cuscuz!", sub, S.FERRUGEM, centro=(rect.centerx, rect.top + int(rect.h * 0.80)))

        self._desenhar_botoes()

        # recorde
        f = self.fontes.get(0.045)
        msg = f"RECORDE: {self.recorde.valor:05d}"
        w, h = f.size(msg)
        placa = pygame.Rect(0, 0, w + int(H * 0.07), h + int(H * 0.035))
        placa.center = (W // 2, int(H * 0.40 + 2 * H * 0.105 + 2 * H * 0.03 + H * 0.06))
        painel(tela, placa, esp, cor=S.DOURADO)
        texto(tela, msg, f, S.TINTA, centro=placa.center)

        texto(tela, "SETAS + ENTER  |  MOUSE  |  ESC SAI", self.fontes.get(0.028), S.TINTA,
              centro=(W // 2, H - int(H * 0.035)), contorno=S.PAPEL)

    def _desenhar_botoes(self):
        fonte = self.fontes.get(0.058)
        for i, b in enumerate(self.botoes):
            b.draw(self.tela, fonte, i == self.sel, self.esp)

    def _desenhar_pausa(self):
        self.tela.blit(self.escurecer, (0, 0))
        texto(self.tela, "PAUSADO", self.fontes.get(0.12), S.PAPEL,
              centro=(self.W // 2, int(self.H * 0.25)), contorno=S.TINTA)
        self._desenhar_botoes()

    def _desenhar_fim(self):
        tela, H, W, esp = self.tela, self.H, self.W, self.esp
        tela.blit(self.escurecer, (0, 0))
        rect = pygame.Rect(0, 0, int(H * 1.05), int(H * 0.44))
        rect.center = (W // 2, int(H * 0.33))
        painel(tela, rect, esp)
        texto(tela, "GAME OVER", self.fontes.get(0.115), S.FERRUGEM, centro=(rect.centerx, rect.top + int(rect.h * 0.24)))
        f = self.fontes.get(0.056)
        texto(tela, f"PONTOS  {int(self.pontos):05d}", f, S.TINTA, centro=(rect.centerx, rect.top + int(rect.h * 0.55)))
        if self.bateu_recorde:
            texto(tela, "NOVO RECORDE!", f, S.DOURADO, centro=(rect.centerx, rect.top + int(rect.h * 0.82)),
                  contorno=S.TINTA)
        else:
            texto(tela, f"RECORDE  {self.recorde.valor:05d}", f, S.TINTA,
                  centro=(rect.centerx, rect.top + int(rect.h * 0.82)))
        self._desenhar_botoes()
