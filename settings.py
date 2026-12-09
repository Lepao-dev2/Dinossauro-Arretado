"""Configuracoes do Dinossauro Arretado.

Tudo que e distancia/velocidade esta em "unidades k": k = altura_da_tela / 720.
Assim o jogo fica igual em qualquer resolucao (1366x768, 1920x1080, 4K...).
"""

TITULO = "Dinossauro Arretado"
FPS = 60

# --- musica de fundo (arquivo dentro de assets/) ---
MUSICA_BASE = "musica_base.wav"            # zabumba, baixo e sanfona
MUSICA_TRIANGULO = "musica_triangulo.wav"  # so o triangulo (cala quando o dino pula)
MUSICA_VOLUME = 0.5              # 0.0 a 1.0 (tecla M liga/desliga)
BASE_H = 720                     # altura de referencia para a escala k
JANELA_TAMANHO = (1280, 720)     # usado com: python main.py --janela

# --- cores (papel de cordel + tinta) ---
PAPEL = (243, 230, 200)
PAPEL_ESCURO = (222, 205, 168)
TINTA = (24, 18, 14)
FERRUGEM = (178, 58, 28)
DOURADO = (214, 158, 46)

# --- fisica (em unidades k; por frame a 60 FPS) ---
GRAVIDADE = 0.85
VELOCIDADE_PULO = 19.5
BUFFER_PULO = 6                  # frames: pulo apertado um pouco antes de pousar ainda vale

# --- velocidade do cenario / dificuldade ---
VELOCIDADE_INICIAL = 8.5
VELOCIDADE_MAXIMA = 18.0
ACELERACAO = 0.0014              # ganho de velocidade por frame
VELOCIDADE_MENU = 5.0
PARALLAX_CEU = 0.25              # o ceu anda a 25% da velocidade do chao
PONTO_POR_PIXEL = 1 / 40.0       # 1 ponto a cada 40k pixels percorridos

# --- obstaculos: aparecem de forma aleatoria, mas sempre com jeito de pular ---
# Intervalo entre grupos (em frames de corrida) = INTERVALO_MIN + sorteio exponencial:
# muitos intervalos curtos, alguns longos, nenhum padrao fixo. INTERVALO_MIN precisa
# cobrir um pulo completo (~45 frames) + folga, senao o dino nao consegue pousar e pular de novo.
INTERVALO_MIN = 60
INTERVALO_EXTRA_MEDIO = 38       # media do sorteio exponencial somado ao minimo
INTERVALO_EXTRA_MAX = 160        # teto, para nao ficar tempo demais sem nada
PRIMEIRA_FOGUEIRA = (0.45, 0.95) # primeira fogueira aparece a essa fracao da largura da tela
CHANCE_DUPLA = 0.30              # chance de um grupo ter 2 fogueiras coladas
CHANCE_TRIPLA = 0.35             # ... e, dentro de uma dupla, de virar tripla
DUPLA_APARECE = 150              # pontos para comecarem a aparecer duplas
TRIPLA_APARECE = 500             # pontos para comecarem a aparecer triplas
ESPACO_GRUPO = (0.075, 0.095)    # distancia entre fogueiras de um grupo (fracao da altura)

# --- tamanhos e posicoes (fracao da altura da tela) ---
CHAO_Y = 0.855                   # linha dos pes
DINO_ALTURA = 0.27
FOGUEIRA_ALTURA = 0.19
SOL_ALTURA = 0.18
DINO_X = 0.16                    # fracao da LARGURA da tela

# caixas de colisao (fracao da altura da tela) - menores que o desenho, de proposito
DINO_HIT = (0.085, 0.155)        # largura, altura
FOGUEIRA_HIT = (0.06, 0.12)
