import pygame
import random
import time

# Inicializar o Pygame
pygame.init()

# Definir dimensões da tela
largura_tela = 800
altura_tela = 600
tela = pygame.display.set_mode((largura_tela, altura_tela))

# Definir cores
PRETO = (0, 0, 0)
VERDE = (0, 255, 0)
VERMELHO = (255, 0, 0)
AMARELO = (255, 255, 0)
AZUL = (0, 0, 255)
BRANCO = (255, 255, 255)
CINZA = (100, 100, 100)
ROXO = (128, 0, 128)
LARANJA = (255, 140, 0)

# Fonte
fonte = pygame.font.SysFont('Arial', 24)

# Estados e ações
estados = [
    (t, b, l) for t in ["leve", "moderado", "pesado"]
    for b in ["nenhum", "aproximando", "no_cruzamento"]
    for l in ["verde_carro", "verde_ônibus"]
]
acoes = ["manter", "alternar_onibus", "alternar_carro", "intermitente", "prolongado_onibus"]

Q = {estado: {acao: 0.0 for acao in acoes} for estado in estados}

def recompensa(estado, acao):
    t, b, l = estado
    b_success = 1 if (b == "no_cruzamento" and acao == "alternar_onibus") else 0
    atraso = 1 if acao == "alternar_carro" and t == "pesado" else 0
    fluxo = 1 if acao == "alternar_carro" and t == "leve" else 0
    acao_especial = 1 if acao in ["intermitente", "prolongado_onibus"] else 0
    return 10 * b_success - 5 * atraso + 2 * fluxo + 1 * acao_especial

def escolher_acao(estado, epsilon=0.1):
    return random.choice(acoes) if random.uniform(0, 1) < epsilon else max(Q[estado], key=Q[estado].get)

def desenhar_semaforo(cor, pos_x, pos_y):
    pygame.draw.circle(tela, cor, (pos_x, pos_y), 30)

def desenhar_cruzamento():
    # Desenhando os dois cruzamentos duplicados
    pygame.draw.rect(tela, BRANCO, (0, 250, largura_tela, 100))  # Cruzamento superior
    pygame.draw.rect(tela, BRANCO, (350, 0, 100, altura_tela))  # Cruzamento superior
    pygame.draw.rect(tela, BRANCO, (0, 450, largura_tela, 100))  # Cruzamento inferior
    pygame.draw.rect(tela, BRANCO, (350, 300, 100, altura_tela))  # Cruzamento inferior

def desenhar_semaforos(carro_verde):
    # Semáforos para o cruzamento superior
    desenhar_semaforo(VERDE if carro_verde else VERMELHO, 300, 200)  # Carros (lado superior)
    
    # Semáforos para o cruzamento inferior
    desenhar_semaforo(VERDE if carro_verde else VERMELHO, 200, 600)  # Carros (lado inferior)

    # Semáforo para o lado esquerdo
    desenhar_semaforo(VERDE if not carro_verde else VERMELHO, 400, 200)  # Carros (lado esquerdo)

    # Semáforo para o lado direito
    desenhar_semaforo(VERDE if carro_verde else VERMELHO, 600, 300)  # Carros (lado direito)

def desenhar_veiculos(veiculos):
    for v in veiculos:
        pygame.draw.rect(tela, v['cor'], (v['pos'][0], v['pos'][1], 50, 30))

def q_learning(alpha=0.1, gamma=0.9, epsilon=0.1, episodes=1000):
    for _ in range(episodes):
        estado = random.choice(estados)
        for _ in range(100):
            acao = escolher_acao(estado, epsilon)
            r = recompensa(estado, acao)
            prox = random.choice(estados)
            max_q = max(Q[prox].values())
            Q[estado][acao] += alpha * (r + gamma * max_q - Q[estado][acao])
            estado = prox

def atualizar_tela(estado, acao, veiculos, carro_verde):
    tela.fill(PRETO)
    desenhar_cruzamento()
    desenhar_semaforos(carro_verde)
    desenhar_veiculos(veiculos)
   ## texto = fonte.render(f"Estado: {estado} | Ação: {acao}", True, BRANCO)
    ## tela.blit(texto, (30, 30))
    pygame.display.update()

def veiculo_no_cruzamento(veiculos):
    for v in veiculos:
        x, y = v['pos']
        if 300 < x < 500 and 250 < y < 350:  # Cruzamento superior
            return True
        if 300 < x < 500 and 450 < y < 550:  # Cruzamento inferior
            return True
    return False

def simular():
    q_learning()

    # Distribuindo veículos em todas as vias
    veiculos = [
        {'cor': AZUL, 'pos': [140, 275]},      # Carro 1 (via superior esquerda)
        {'cor': VERMELHO, 'pos': [190, 275]},  # Carro 2 (via superior esquerda)
        {'cor': VERDE, 'pos': [20, 275]},      # Carro 3 (via superior esquerda)
        {'cor': AMARELO, 'pos': [380, 50]},    # Ônibus 1 (via superior direita)
        {'cor': ROXO, 'pos': [380, 700]},      # Ônibus 2 (via inferior direita)
        {'cor': LARANJA, 'pos': [380, 950]},   # Ônibus 3 (via inferior direita)
        {'cor': CINZA, 'pos': [380, 275]},     # Carro 4 (via direita)
        {'cor': AZUL, 'pos': [100, 475]},      # Carro 5 (via direita)
        {'cor': VERDE, 'pos': [700, 475]},     # Carro 6 (via direita)
    ]

    carro_verde = True
    last_change_time = time.time()

    clock = pygame.time.Clock()
    running = True
    while running:
        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                running = False

        agora = time.time()

        if agora - last_change_time > 10:
            if not veiculo_no_cruzamento(veiculos):
                carro_verde = not carro_verde
                last_change_time = agora

        estado = random.choice(estados)
        acao = escolher_acao(estado, epsilon=0.1)

        for v in veiculos:
            if v['cor'] in [AZUL, VERMELHO, VERDE]:  # Carros
                if carro_verde:
                    v['pos'][0] += 5
                    if v['pos'][0] > largura_tela:
                        v['pos'][0] = -60
            else:  # Ônibus
                if not carro_verde:
                    v['pos'][1] -= 5
                    if v['pos'][1] < -30:
                        v['pos'][1] = altura_tela + random.randint(0, 200)

        atualizar_tela(estado, acao, veiculos, carro_verde)
        clock.tick(60)

    pygame.quit()

simular()
