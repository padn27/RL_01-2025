
import matplotlib.pyplot as plt
import numpy as np

# Dados de desempenho (controle fixo vs MDP)
criteria = ['Trocas por minuto', 'Espera do ônibus (segundos)', 'Verde para ônibus (%)', 'Eficiência energética (%)']
fixo_values = [12, 240, 60, 40]  # Valores para controle fixo
mdp_values = [7, 0, 100, 90]  # Valores para MDP

# Configuração do gráfico
x = np.arange(len(criteria))  # Posicionamento das barras
width = 0.35  # Largura das barras

# Criar o gráfico de barras
fig, ax = plt.subplots(figsize=(10, 6))

# Barras para controle fixo e MDP
rects1 = ax.bar(x - width/2, fixo_values, width, label='Controle Fixo', color='b')
rects2 = ax.bar(x + width/2, mdp_values, width, label='MDP', color='g')

# Adicionar textos no gráfico
ax.set_xlabel('Critérios')
ax.set_ylabel('Valores')
ax.set_title('Desempenho: Controle Fixo vs MDP')
ax.set_xticks(x)
ax.set_xticklabels(criteria)
ax.legend()

# Exibir os valores nas barras
def add_labels(rects):
    for rect in rects:
        height = rect.get_height()
        ax.annotate('{}'.format(height),
                    xy=(rect.get_x() + rect.get_width() / 2, height),
                    xytext=(0, 3),  # Deslocamento do texto
                    textcoords="offset points",
                    ha='center', va='bottom')

# Adicionar labels às barras
add_labels(rects1)
add_labels(rects2)

# Mostrar o gráfico
plt.tight_layout()
plt.show()

