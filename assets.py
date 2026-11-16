"""Carrega e escala imagens para a resolucao da tela."""
import json
import os

import pygame

from settings import CHAO_Y, DINO_ALTURA, FOGUEIRA_ALTURA, SOL_ALTURA

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PASTA = os.path.join(BASE_DIR, "assets")


class Quadros:
    """Lista de quadros de uma animacao, todos do mesmo tamanho, com o ponto de ancora."""

    def __init__(self, frames, ancora):
        self.frames = frames
        self.ancora = ancora                      # (x, y) dentro do quadro
        self.largura, self.altura = frames[0].get_size()


def _carregar_tira(info, altura_alvo):
    folha = pygame.image.load(os.path.join(PASTA, info["arquivo"])).convert_alpha()
    cw, ch = info["celula"]
    esc = altura_alvo / ch
    nw, nh = max(1, round(cw * esc)), max(1, round(ch * esc))
    frames = []
    for i in range(info["quadros"]):
        col, lin = i % info["colunas"], i // info["colunas"]
        recorte = folha.subsurface((col * cw, lin * ch, cw, ch))
        frames.append(pygame.transform.smoothscale(recorte, (nw, nh)))
    return Quadros(frames, (round(info["ancora"][0] * esc), round(info["ancora"][1] * esc)))


class Assets:
    def __init__(self, largura, altura):
        self.W, self.H = largura, altura
        self.k = altura / 720.0
        self.chao_y = round(altura * CHAO_Y)

        with open(os.path.join(PASTA, "manifest.json"), encoding="utf-8") as f:
            m = json.load(f)

        self.dino = _carregar_tira(m["dino"], altura * DINO_ALTURA)
        self.fogueira = _carregar_tira(m["fogueira"], altura * FOGUEIRA_ALTURA)
        self.sol = _carregar_tira(m["sol"], altura * SOL_ALTURA)

        # cenario: duas camadas (ceu devagar / chao na velocidade do jogo)
        esc = altura / m["cenario"]["altura_total"]
        topo = round(m["cenario"]["chao"]["topo"] * esc)
        ceu = pygame.image.load(os.path.join(PASTA, m["cenario"]["ceu"]["arquivo"])).convert()
        chao = pygame.image.load(os.path.join(PASTA, m["cenario"]["chao"]["arquivo"])).convert()
        # pygame.transform.scale (sem suavizar) mantem o visual "pixel art" nitido
        self.ceu = pygame.transform.scale(ceu, (round(ceu.get_width() * esc), topo))
        self.chao = pygame.transform.scale(chao, (round(chao.get_width() * esc), altura - topo))
        self.chao_topo = topo

        # sombra suave que fica embaixo dos personagens
        self.sombra = pygame.Surface((200, 40), pygame.SRCALPHA)
        pygame.draw.ellipse(self.sombra, (20, 12, 6, 85), self.sombra.get_rect())
