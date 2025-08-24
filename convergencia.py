##convergencia

import numpy as np
import matplotlib.pyplot as plt
import random

# Definir parâmetros do ambiente
traffic_levels = ['leve', 'moderado', 'pesado']
bus_status = ['nenhum', 'aproximando', 'no_cruzamento']
signal_phase = ['verde_carro', 'verde_onibus']

num_traffic_levels = len(traffic_levels)
num_bus_status = len(bus_status)
num_signal_phases = len(signal_phase)
num_states = num_traffic_levels * num_bus_status * num_signal_phases
num_actions = 2  # 0 = manter ou mudar para verde_carro, 1 = manter ou mudar para verde_onibus

def state_to_index(traffic, bus, signal):
    return (traffic_levels.index(traffic) * num_bus_status * num_signal_phases +
            bus_status.index(bus) * num_signal_phases +
            signal_phase.index(signal))

# Parâmetros do Q-learning
gamma = 0.9
alpha = 0.1
epsilon = 0.3
epsilon_decay = 0.995
episodes = 2000
convergence_threshold = 1e-4
converged_episode = None

Q = np.random.uniform(low=-1, high=1, size=(num_states, num_actions))

def choose_action(state_idx):
    if random.uniform(0, 1) < epsilon:
        return random.randint(0, num_actions - 1)
    else:
        return np.argmax(Q[state_idx])

def reward_function(state_idx, action):
    if action == 0:
        return -1
    elif action == 1:
        return 1
    return 0

reward_per_episode = []
epsilon_history = []

for episode in range(episodes):
    total_reward = 0
    delta_Q = 0
    old_Q = Q.copy()

    traffic = random.choice(traffic_levels)
    bus = random.choice(bus_status)
    signal = random.choice(signal_phase)
    state_idx = state_to_index(traffic, bus, signal)

    done = False
    while not done:
        action = choose_action(state_idx)
        reward = reward_function(state_idx, action)

        new_state = (random.choice(traffic_levels),
                     random.choice(bus_status),
                     random.choice(signal_phase))
        new_state_idx = state_to_index(new_state[0], new_state[1], new_state[2])

        old_value = Q[state_idx, action]
        Q[state_idx, action] += alpha * (reward + gamma * np.max(Q[new_state_idx]) - old_value)

        delta_Q += abs(Q[state_idx, action] - old_value)
        total_reward += reward
        state_idx = new_state_idx
        done = True

    reward_per_episode.append(total_reward / (episode + 1))
    epsilon_history.append(epsilon)
    epsilon = max(0.05, epsilon * epsilon_decay)

    avg_delta_Q = delta_Q / (num_states * num_actions)
    if converged_episode is None and avg_delta_Q < convergence_threshold:
        converged_episode = episode

# Resultados

# Convergência
if converged_episode is not None:
    print(f"\n✅ Convergência aproximada detectada no episódio {converged_episode} (mudança média em Q < {convergence_threshold}).")
else:
    print(f"\n⚠️ O algoritmo não convergiu completamente após {episodes} episódios (mudança média em Q ≥ {convergence_threshold}).")

# Gráfico de recompensa
plt.figure(figsize=(12, 6))
plt.plot(reward_per_episode)
plt.title('Curva de Recompensa Média por Episódio')
plt.xlabel('Episódios')
plt.ylabel('Recompensa Média')
plt.grid(True)
plt.show()

# Gráfico do epsilon
plt.figure(figsize=(12, 6))
plt.plot(epsilon_history)
plt.title('Evolução de Epsilon (Exploração vs Exploração)')
plt.xlabel('Episódios')
plt.ylabel('Epsilon')
plt.grid(True)
plt.show()

# Função Q
plt.figure(figsize=(12, 6))
plt.imshow(Q, cmap='coolwarm', aspect='auto')
plt.colorbar(label='Valor de Q(s, a)')
plt.title('Função de Valor Q(s, a) por Estado')
plt.xlabel('Ações')
plt.ylabel('Estados')
plt.grid(False)
plt.show()

# Política ótima
policy = np.argmax(Q, axis=1).reshape((num_traffic_levels, num_bus_status, num_signal_phases))

print("\nTabela da Política Ótima π*(s):")
print(f"{'Estado':<6} {'Tráfego':<10} {'Ônibus':<15} {'Semáforo':<15} {'Ação':<20}")
estado_id = 1
for i, traffic in enumerate(traffic_levels):
    for j, bus in enumerate(bus_status):
        for k, signal in enumerate(signal_phase):
            action = policy[i][j][k]
            if signal == "verde_carro":
                acao_str = "manter" if action == 0 else "alternar_onibus"
            else:
                acao_str = "manter" if action == 1 else "alternar_carro"
            print(f"{estado_id:<6} {traffic:<10} {bus:<15} {signal:<15} {acao_str:<20}")
            estado_id += 1

# Cobertura de priorização de ônibus
num_priorized = np.sum(policy == 1)
total_states = policy.size
percent_priorized = (num_priorized / total_states) * 100
print(f"\n🚌 O ônibus foi priorizado em {num_priorized} dos {total_states} estados possíveis ({percent_priorized:.1f}%).")
