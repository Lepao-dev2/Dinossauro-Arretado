"""Prepara os assets do jogo a partir das imagens originais em ../imagens.

Uso (so e preciso se voce trocar os desenhos em imagens/):
    pip install pillow numpy scipy
    python tools/preparar_assets.py

Gera em ../assets:
  - dino.png / fogueira.png / sol.png : quadros alinhados (pes na mesma linha, centro
    no mesmo x), todos do mesmo tamanho, organizados em grade
  - ceu.png    : faixa de ceu (nuvens) - rola devagar (parallax)
  - chao.png   : montanhas + chao + arvores/cactos - rola na velocidade do jogo,
                 com a emenda do loop suavizada
  - manifest.json : tamanho das celulas, ancora e quantidade de quadros
"""
import json
import os
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from slicer import slice_sheet  # noqa: E402
from recorte_fundo import remover_fundo_branco  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "imagens")
OUT = os.path.join(ROOT, "assets")
UPSCALE = 2          # amplia 2x com LANCZOS (o jogo reduz de novo, fica mais nitido)
SKY_CUT = 311        # linha do fundo.2 onde so existe ceu liso (da pra separar em camadas)
TINT = (255, 236, 205)  # tom quente (papel de cordel) multiplicado no cenario
SEAM = 48            # largura do fade que esconde a emenda do loop do chao


def measure(frame):
    a = np.array(frame)[..., 3]
    strong = a > 200
    weak = a > 8
    ys, xs = np.where(strong)
    wy, wx = np.where(weak)
    return strong, (wx.min(), wx.max() + 1, wy.min(), wy.max() + 1), (xs, ys)


def pack(frames, anchors, cols, name, mode):
    """Cola cada quadro numa celula de tamanho unico, ancorado em (ax, ay)."""
    L = max(ax - b[0] for (ax, ay), b in anchors)
    R = max(b[1] - ax for (ax, ay), b in anchors)
    T = max(ay - b[2] for (ax, ay), b in anchors)
    B = max(b[3] - ay for (ax, ay), b in anchors)
    cw, ch = int(L + R), int(T + B)
    n = len(frames)
    rows = -(-n // cols)
    sheet = Image.new("RGBA", (cw * cols, ch * rows), (0, 0, 0, 0))
    for i, (fr, ((ax, ay), b)) in enumerate(zip(frames, anchors)):
        cell = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
        cell.alpha_composite(fr, (int(L - ax), int(T - ay)))
        sheet.alpha_composite(cell, ((i % cols) * cw, (i // cols) * ch))
    if UPSCALE != 1:
        sheet = sheet.convert("RGBa").resize(
            (sheet.width * UPSCALE, sheet.height * UPSCALE), Image.LANCZOS
        ).convert("RGBA")
    sheet.save(os.path.join(OUT, name + ".png"), optimize=True)
    return {
        "arquivo": name + ".png",
        "quadros": n,
        "colunas": cols,
        "celula": [cw * UPSCALE, ch * UPSCALE],
        # ancora = ponto da celula que fica em cima do "chao" (pes) ou do centro (sol)
        "ancora": [int(L) * UPSCALE, int(T) * UPSCALE],
    }


def anchor_feet(frame):
    strong, bbox, (xs, ys) = measure(frame)
    return (int(round(xs.mean())), int(ys.max()) + 1), bbox


def anchor_fire(frame):
    strong, bbox, (xs, ys) = measure(frame)
    bottom = ys.max() + 1
    low = ys > bottom - 0.4 * (bottom - ys.min())     # so as toras, sem as fagulhas
    return (int(round(xs[low].mean())), int(bottom)), bbox


def anchor_center(frame):
    strong, bbox, (xs, ys) = measure(frame)
    return (int(round((xs.min() + xs.max()) / 2)), int(round((ys.min() + ys.max()) / 2))), bbox


def seamless(img, k):
    """Deixa a imagem 'ladrilhavel' na horizontal: a ponta direita some num fade."""
    a = np.array(img).astype(np.float32)
    h, w, _ = a.shape
    out = a[:, : w - k].copy()
    t = (np.arange(k, dtype=np.float32) / k)[None, :, None]
    out[:, :k] = a[:, :k] * t + a[:, w - k:] * (1 - t)
    return Image.fromarray(out.round().astype(np.uint8))


def tint(img):
    a = np.array(img).astype(np.float32) * (np.array(TINT, dtype=np.float32) / 255.0)
    return Image.fromarray(a.round().astype(np.uint8))


def main():
    os.makedirs(OUT, exist_ok=True)
    manifest = {}

    dino = slice_sheet(os.path.join(SRC, "dino.png"), 9)           # 18 quadros
    manifest["dino"] = pack(dino, [anchor_feet(f) for f in dino], 6, "dino", "feet")

    # a fogueira vem em JPEG com fundo branco: tira o fundo antes de fatiar
    fogo_img = remover_fundo_branco(Image.open(os.path.join(SRC, "fogueira.jpg")))
    fogo = slice_sheet(fogo_img, 8)                                # 16 quadros
    manifest["fogueira"] = pack(fogo, [anchor_fire(f) for f in fogo], 8, "fogueira", "feet")

    sol = slice_sheet(os.path.join(SRC, "sol.png"), 8)             # 16 quadros
    manifest["sol"] = pack(sol, [anchor_center(f) for f in sol], 8, "sol", "center")

    bg = Image.open(os.path.join(SRC, "background.2.png")).convert("RGB")
    w, h = bg.size
    sky = tint(bg.crop((0, 0, w, SKY_CUT)))
    ground = tint(seamless(bg.crop((0, SKY_CUT, w, h)), SEAM))
    sky.save(os.path.join(OUT, "ceu.png"), optimize=True)
    ground.save(os.path.join(OUT, "chao.png"), optimize=True)
    manifest["cenario"] = {
        "altura_total": h,
        "ceu": {"arquivo": "ceu.png", "tamanho": list(sky.size)},
        "chao": {"arquivo": "chao.png", "tamanho": list(ground.size), "topo": SKY_CUT},
    }

    with open(os.path.join(OUT, "manifest.json"), "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2, ensure_ascii=False)
    print(json.dumps(manifest, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
