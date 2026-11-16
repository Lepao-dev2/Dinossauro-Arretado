"""Fatiador de folhas de sprites por lacunas reais (nao por grade fixa)."""
from PIL import Image
import numpy as np


def _runs(mask):
    out, s = [], None
    for i, v in enumerate(mask):
        if v and s is None:
            s = i
        if not v and s is not None:
            out.append((s, i)); s = None
    if s is not None:
        out.append((s, len(mask)))
    return out


def slice_sheet(path, expected_cols, strong_thr=128, min_band_h=20):
    """Aceita um caminho de arquivo ou uma imagem PIL ja carregada (RGBA)."""
    """Devolve lista de quadros (PIL RGBA, em ordem de leitura) e a mascara forte de cada um."""
    sheet = (path if isinstance(path, Image.Image) else Image.open(path)).convert("RGBA")
    A = np.array(sheet)[..., 3]
    strong = A > strong_thr
    bands = [b for b in _runs(strong.sum(1) > 0) if b[1] - b[0] >= min_band_h]
    # limites verticais de cada linha: ponto medio entre faixas
    vcuts = [0] + [(bands[i][1] + bands[i + 1][0]) // 2 for i in range(len(bands) - 1)] + [A.shape[0]]
    frames = []
    for bi, (r0, r1) in enumerate(bands):
        segs = _runs(strong[r0:r1].sum(0) > 0)
        merged = []
        for c in segs:
            if merged and c[0] - merged[-1][1] < 6:
                merged[-1] = (merged[-1][0], c[1])
            else:
                merged.append(c)
        # separa segmentos colados (largura muito acima da mediana)
        while len(merged) < expected_cols:
            widths = [c[1] - c[0] for c in merged]
            med = float(np.median(widths))
            k = int(np.argmax(widths))
            if widths[k] < 1.5 * med:
                break
            c0, c1 = merged[k]
            lo, hi = c0 + int(0.35 * (c1 - c0)), c0 + int(0.65 * (c1 - c0))
            colsum = strong[r0:r1, lo:hi].sum(0)
            cut = lo + int(np.argmin(colsum))
            merged[k:k + 1] = [(c0, cut), (cut, c1)]
        assert len(merged) == expected_cols, (path, bi, len(merged))
        # cortes entre quadros: coluna com menos tinta (inclui tracos finos) na lacuna
        weak = (A[r0:r1] > 20).sum(0)
        hcuts = [0]
        for i in range(len(merged) - 1):
            g0, g1 = merged[i][1], merged[i + 1][0]
            if g1 <= g0:
                hcuts.append(g0)
            else:
                hcuts.append(g0 + int(np.argmin(weak[g0:g1 + 1])))
        hcuts.append(A.shape[1])
        for i in range(expected_cols):
            fr = sheet.crop((hcuts[i], vcuts[bi], hcuts[i + 1], vcuts[bi + 1]))
            frames.append(fr)
    return frames
