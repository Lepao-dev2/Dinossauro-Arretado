import sys

from game import Game

if __name__ == "__main__":
    # tela cheia por padrao; use "python main.py --janela" para jogar em janela
    Game(tela_cheia="--janela" not in sys.argv).run()
