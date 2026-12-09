import random

import pygame

from settings import (
    BUFFER_PULO, DINO_HIT, DINO_X, EASTER_INTERVALO, FOGUEIRA_HIT, FPS, GRAVIDADE,
    VELOCIDADE_INICIAL, VELOCIDADE_PULO,
)

QUADRO_PULO = 7            # quadro da corrida usado no ar (passada aberta)


class CamadaRolante:
    """Imagem que rola na horizontal em loop infinito."""

    def __init__(self, imagem, y):
        self.imagem = imagem
        self.y = y
        self.deslocamento = 0.0

    def update(self, velocidade):
        self.deslocamento = (self.deslocamento + velocidade) % self.imagem.get_width()

    def draw(self, tela):
        w = self.imagem.get_width()
        x = -int(self.deslocamento)
        while x < tela.get_width():
            tela.blit(self.imagem, (x, self.y))
            x += w


class Cenario:
    """Ceu (parallax lento) + chao (velocidade do jogo)."""

    def __init__(self, assets, parallax):
        self.ceu = CamadaRolante(assets.ceu, 0)
        self.chao = CamadaRolante(assets.chao, assets.chao_topo)
        self.parallax = parallax

    def update(self, velocidade):
        self.ceu.update(velocidade * self.parallax)
        self.chao.update(velocidade)

    def draw_fundo(self, tela):
        self.ceu.draw(tela)

    def draw_chao(self, tela):
        self.chao.draw(tela)


class Sol(pygame.sprite.Sprite):
    def __init__(self, assets):
        super().__init__()
        self.q = assets.sol
        self.quadro = 0.0
        self.image = self.q.frames[0]
        cx, cy = int(assets.W * 0.91), int(assets.H * 0.16)
        self.rect = self.image.get_rect(topleft=(cx - self.q.ancora[0], cy - self.q.ancora[1]))

    def update(self):
        self.quadro = (self.quadro + 0.12) % len(self.q.frames)
        self.image = self.q.frames[int(self.quadro)]


class Dinossauro(pygame.sprite.Sprite):
    def __init__(self, assets):
        super().__init__()
        self.a = assets
        self.q = assets.dino
        self.k = assets.k
        self.x = assets.W * DINO_X          # centro horizontal do corpo
        self.chao = assets.chao_y           # linha dos pes
        self.y = float(self.chao)
        self.vy = 0.0
        self.no_chao = True
        self.sequencia = 0                  # pulos seguidos sem demorar demais entre um e outro
        self.quadros_no_chao = 10 ** 9      # quadros que o dino esta no chao desde que pousou
        self.buffer = 0
        self.quadro = 0.0
        self.image = self.q.frames[0]
        self.rect = self.image.get_rect()
        w, h = DINO_HIT[0] * assets.H, DINO_HIT[1] * assets.H
        self.hitbox = pygame.Rect(0, 0, int(w), int(h))
        self._posicionar()

    @property
    def altura_no_ar(self):
        return self.chao - self.y

    def pular(self):
        if self.no_chao:
            self.vy = -VELOCIDADE_PULO * self.k
            self.no_chao = False
            # passou do limite no chao desde que pousou? recomeca a contagem
            if self.quadros_no_chao > round(EASTER_INTERVALO * FPS):
                self.sequencia = 0
            self.sequencia += 1
            self.buffer = 0
        else:
            self.buffer = BUFFER_PULO       # lembra o pedido e pula assim que pousar

    def _posicionar(self):
        ax, ay = self.q.ancora
        self.rect.topleft = (round(self.x - ax), round(self.y - ay))
        self.hitbox.midbottom = (round(self.x + 0.02 * self.a.H), round(self.y - 0.01 * self.a.H))

    def update(self, velocidade=VELOCIDADE_INICIAL):
        if self.no_chao:
            self.quadros_no_chao += 1               # tempo no chao desde que pousou
        self.vy += GRAVIDADE * self.k
        self.y += self.vy
        if self.y >= self.chao:
            self.y = float(self.chao)
            self.vy = 0.0
            if not self.no_chao:
                self.no_chao = True
                self.quadros_no_chao = 0            # pousou: comeca a contar o tempo no chao
                if self.buffer > 0:
                    self.pular()
        self.buffer = max(0, self.buffer - 1)

        if self.no_chao:
            ritmo = 0.30 * (max(velocidade, 4 * self.k) / (VELOCIDADE_INICIAL * self.k)) ** 0.6
            self.quadro = (self.quadro + ritmo) % len(self.q.frames)
            self.image = self.q.frames[int(self.quadro)]
        else:
            self.image = self.q.frames[QUADRO_PULO]
        self._posicionar()


class Fogueira(pygame.sprite.Sprite):
    def __init__(self, assets, x):
        super().__init__()
        self.q = assets.fogueira
        self.x = float(x)                   # centro horizontal
        self.chao = assets.chao_y
        self.quadro = random.uniform(0, len(self.q.frames))     # cada fogueira em uma fase
        self.image = self.q.frames[int(self.quadro)]
        self.rect = self.image.get_rect()
        w, h = FOGUEIRA_HIT[0] * assets.H, FOGUEIRA_HIT[1] * assets.H
        self.hitbox = pygame.Rect(0, 0, int(w), int(h))
        self._posicionar()

    def _posicionar(self):
        ax, ay = self.q.ancora
        self.rect.topleft = (round(self.x - ax), round(self.chao - ay))
        self.hitbox.midbottom = (round(self.x), self.chao)

    def update(self, velocidade):
        self.x -= velocidade
        self.quadro = (self.quadro + 0.25) % len(self.q.frames)
        self.image = self.q.frames[int(self.quadro)]
        self._posicionar()
        if self.rect.right < 0:
            self.kill()
