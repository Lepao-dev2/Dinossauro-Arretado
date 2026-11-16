# Dinossauro Arretado

"Dinossauro arretado" é um jogo simples com estética 2D retrô do jogo do dinossauro,
porém com um diferencial: o dinossauro quer cuscuz!

A história do jogo é que o dinossaurinho foi convidado por sua mãe para comer cuscuz.

## Como jogar

### Windows (PowerShell)

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install pygame-ce
.\.venv\Scripts\python.exe main.py             # tela cheia
.\.venv\Scripts\python.exe main.py --janela    # em janela (1280x720)
```

### Linux/macOS

```bash
python3 -m pip install -r requirements.txt
python main.py             # tela cheia
python main.py --janela    # em janela (1280x720)
```

| Onde | Tecla / mouse |
|------|---------------|
| Menu | `↑` `↓` (ou `W` `S`) escolhem, `ENTER` confirma, ou clique com o mouse. `ESC` sai |
| Jogo | `ESPAÇO`, `↑` ou `W` (ou clique) pulam. `ESC` ou `P` pausam |
| Pausa / Game over | mesmos controles do menu |

- O **recorde** fica salvo em `recorde.json` (se a pasta não permitir gravar, vai para a pasta do usuário).
- A velocidade aumenta aos poucos. As fogueiras aparecem de forma aleatória (intervalos variados, sozinhas ou em grupos de 2 a 3 depois de 150 e 500 pontos), sempre com jeito de pular.
- O jogo se adapta a qualquer resolução (tudo é proporcional à altura da tela).

## Estrutura

```
main.py            ponto de entrada
game.py            loop, estados (menu / jogando / pausa / fim) e telas
sprites.py         dino, fogueira, sol e cenário em camadas (parallax)
assets.py          carrega e escala as imagens para a resolução da tela
ui.py              botões, painéis e HUD
recorde.py         recorde salvo em disco
settings.py        todos os números de ajuste (velocidade, pulo, tamanhos...)
imagens/           desenhos originais (folhas de sprites; a fogueira é um JPEG de fundo branco)
assets/            imagens já recortadas/alinhadas que o jogo usa
tools/             preparar_assets.py: gera assets/ a partir de imagens/
tests/             python -m unittest discover -s tests
```

### Trocou algum desenho em `imagens/`?

No Windows (PowerShell):

```powershell
.\.venv\Scripts\python.exe -m pip install pillow numpy scipy
.\.venv\Scripts\python.exe tools/preparar_assets.py
```

No Linux/macOS:

```bash
python3 -m pip install pillow numpy scipy
python3 tools/preparar_assets.py
```

O script recorta cada quadro pelas lacunas reais da folha, alinha o dino e a fogueira pelos
pés (e o sol pelo centro), separa o céu do chão do cenário e deixa o loop sem emenda.
