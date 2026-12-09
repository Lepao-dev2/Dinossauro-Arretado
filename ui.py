"""Componentes de interface: fontes, textos e botoes no estilo cordel (papel + tinta)."""
import pygame

from settings import DOURADO, FERRUGEM, PAPEL, TINTA

FONTES_TITULO = "impact,arialblack,haettenschweiler,dejavusansbold,arial"


class Fontes:
    """Cache de fontes. Tamanhos sao proporcionais a altura da tela."""

    def __init__(self, altura):
        self.h = altura
        self._cache = {}
        self._avisou = False

    def get(self, fracao):
        tam = max(10, int(self.h * fracao))
        if tam not in self._cache:
            self._cache[tam] = self._criar(tam)
        return self._cache[tam]

    def _criar(self, tam):
        """Cria a fonte e testa se ela desenha texto; se falhar, usa a fonte padrao do pygame."""
        try:
            fonte = pygame.font.SysFont(FONTES_TITULO, tam)
            fonte.render("Ag0", True, (0, 0, 0))          # teste: algumas fontes do Windows falham aqui
            return fonte
        except pygame.error as erro:
            if not self._avisou:
                print("Fonte do sistema falhou, usando a fonte padrao:", erro)
                self._avisou = True
            return pygame.font.Font(None, tam)


def texto(tela, msg, fonte, cor, centro=None, topleft=None, topright=None, sombra=None, contorno=None):
    """Desenha texto; devolve o retangulo ocupado."""
    surf = fonte.render(msg, True, cor)
    rect = surf.get_rect()
    if centro is not None:
        rect.center = centro
    elif topleft is not None:
        rect.topleft = topleft
    elif topright is not None:
        rect.topright = topright
    esp = max(2, fonte.get_height() // 16)
    if contorno is not None:
        borda = fonte.render(msg, True, contorno)
        for dx, dy in ((-esp, 0), (esp, 0), (0, -esp), (0, esp), (-esp, -esp), (esp, esp), (-esp, esp), (esp, -esp)):
            tela.blit(borda, rect.move(dx, dy))
    if sombra is not None:
        tela.blit(fonte.render(msg, True, sombra), rect.move(esp, esp))
    tela.blit(surf, rect)
    return rect


def painel(tela, rect, espessura, cor=PAPEL, sombra=True):
    """Retangulo de papel com borda grossa de tinta e sombra deslocada."""
    rect = pygame.Rect(rect)
    r = max(4, espessura * 2)
    if sombra:
        pygame.draw.rect(tela, TINTA, rect.move(espessura * 2, espessura * 2), border_radius=r)
    pygame.draw.rect(tela, TINTA, rect, border_radius=r)
    pygame.draw.rect(tela, cor, rect.inflate(-espessura * 2, -espessura * 2), border_radius=max(2, r - espessura))
    return rect


class Botao:
    def __init__(self, rotulo, rect, acao):
        self.rotulo = rotulo
        self.rect = pygame.Rect(rect)
        self.acao = acao

    def draw(self, tela, fonte, selecionado, esp):
        rect = self.rect.move(esp, esp) if selecionado else self.rect   # "afunda" quando selecionado
        cor = FERRUGEM if selecionado else PAPEL
        painel(tela, rect, esp, cor=cor, sombra=not selecionado)
        cor_texto = PAPEL if selecionado else TINTA
        texto(tela, self.rotulo, fonte, cor_texto, centro=rect.center)


def montar_botoes(rotulos_acoes, centro_x, topo, largura, altura, espaco):
    botoes = []
    for i, (rotulo, acao) in enumerate(rotulos_acoes):
        rect = (centro_x - largura // 2, topo + i * (altura + espaco), largura, altura)
        botoes.append(Botao(rotulo, rect, acao))
    return botoes


def etiqueta(tela, rotulo, valor, topleft, fontes, esp, destaque=False):
    """Plaquinha do HUD: 'PONTOS  00123'. destaque=True (dourada) quando bate o recorde."""
    f_peq, f_grande = fontes.get(0.026), fontes.get(0.05)
    sr = f_peq.render(rotulo, True, TINTA if destaque else FERRUGEM)
    sv = f_grande.render(valor, True, TINTA)
    pad = esp * 3
    largura = sr.get_width() + sv.get_width() + pad * 3
    altura = max(sr.get_height(), sv.get_height()) + pad * 2
    rect = pygame.Rect(topleft, (largura, altura))
    painel(tela, rect, esp, cor=DOURADO if destaque else PAPEL)
    tela.blit(sr, sr.get_rect(midleft=(rect.left + pad, rect.centery + esp)))
    tela.blit(sv, sv.get_rect(midright=(rect.right - pad, rect.centery)))
    return rect
