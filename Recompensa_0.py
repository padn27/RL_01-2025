##Recompensa por ação

import matplotlib.pyplot as plt

# Exemplo de estrutura de dados com recompensas acumuladas por ação ao longo dos episódios
# Substitua esses dados pelos seus reais
rewards_by_action = {
    "manter":     [3, 7, 10, 12, 15, 17, 18],
    "alternar_onibus": [0, 5, 9, 13, 20, 28, 35],
    "alternar_carro":  [1, 3, 5, 6, 6, 7, 8],
    "intermitente":    [0, 0, 1, 1, 1, 2, 2],
    "prolongado_onibus": [0, 2, 6, 10, 15, 20, 25]
}

episodes = list(range(1, len(next(iter(rewards_by_action.values()))) + 1))

# Plotando
plt.figure(figsize=(10, 6))

for action, rewards in rewards_by_action.items():
    plt.plot(episodes, rewards, label=action)

plt.title("Recompensas Acumuladas por Tipo de Ação")
plt.xlabel("Episódio")
plt.ylabel("Recompensa Acumulada")
plt.legend()
plt.grid(True)
plt.tight_layout()
plt.show()
