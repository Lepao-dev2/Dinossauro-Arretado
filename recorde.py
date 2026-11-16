"""Recorde de pontuacao salvo em disco (sem depender do pygame)."""
import json
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CAMINHOS = [
    os.path.join(BASE_DIR, "recorde.json"),
    os.path.join(os.path.expanduser("~"), ".dinossauro_arretado_recorde.json"),
]


class Recorde:
    def __init__(self, caminhos=None):
        self.caminhos = list(caminhos or CAMINHOS)
        self.valor = self._carregar()

    def _carregar(self):
        melhor = 0
        for caminho in self.caminhos:
            try:
                with open(caminho, "r", encoding="utf-8") as f:
                    melhor = max(melhor, int(json.load(f).get("recorde", 0)))
            except (OSError, ValueError, TypeError, AttributeError):
                continue
        return max(melhor, 0)

    def registrar(self, pontos):
        """Guarda a pontuacao se for recorde. Retorna True quando bateu o recorde."""
        pontos = int(pontos)
        if pontos <= self.valor:
            return False
        self.valor = pontos
        self._salvar()
        return True

    def _salvar(self):
        for caminho in self.caminhos:          # tenta a pasta do jogo, depois a pasta do usuario
            try:
                with open(caminho, "w", encoding="utf-8") as f:
                    json.dump({"recorde": self.valor}, f)
                return True
            except OSError:
                continue
        return False                            # sem permissao em lugar nenhum: segue sem salvar
