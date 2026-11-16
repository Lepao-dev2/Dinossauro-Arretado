"""Tira o fundo branco de uma imagem JPEG/PNG sem furar o desenho.

So mexe no que esta ligado a borda da imagem por pixels claros (o "lado de fora" do
desenho). Tudo que fica cercado pelo contorno preto da fogueira continua opaco. O brilho
laranja suave em volta das chamas vira transparencia parcial em vez de mancha opaca.
"""
import numpy as np
from PIL import Image
from scipy import ndimage


def remover_fundo_branco(img, limiar_lado_de_fora=150):
    rgb = np.array(img.convert("RGB")).astype(np.float32)
    mn = rgb.min(axis=2)

    claro = mn > limiar_lado_de_fora
    rotulos, _ = ndimage.label(claro)                       # componentes de pixels claros
    borda = np.unique(np.concatenate([rotulos[0], rotulos[-1], rotulos[:, 0], rotulos[:, -1]]))
    fora = np.isin(rotulos, borda[borda > 0])               # claros ligados a borda = fundo/brilho

    alfa = np.ones_like(mn)
    a_fora = np.clip((250.0 - mn) / 250.0, 0, 1)            # quanto "nao e branco" cada pixel e
    a_fora[a_fora < 0.04] = 0                               # ruido do JPEG vira transparente
    alfa[fora] = a_fora[fora]

    cor = rgb.copy()
    f = fora & (alfa > 0)
    # desfaz a mistura com o branco: cor_real = (pixel - 255*(1-a)) / a
    cor[f] = (rgb[f] - 255.0 * (1 - alfa[f, None])) / alfa[f, None]
    cor = np.clip(cor, 0, 255)

    out = np.dstack([cor, alfa * 255.0]).round().astype(np.uint8)
    return Image.fromarray(out, "RGBA")
