import numpy as np
import random
import matplotlib.pyplot as plt

# Definições dos estados
traffic_levels = ['leve', 'moderado', 'pesado']
bus_status = ['nenhum', 'aproximando', 'no_cruzamento']
signal_phase = ['verde_carro', 'verde_onibus']

num_traffic_levels = len(traffic_levels)
num_bus_status = len(bus_status)
num_signal_phases = len(signal_phase)
num_states = num_traffic_levels * num_bus_status * num_signal_phases

actions = ['manter', 'alternar_carro', 'alternar_onibus', 'intermitente', 'prolongado_onibus']
num_actions = len(actions)

def state_to_index(traffic, bus, signal):
    return (traffic_levels.index(traffic) * num_bus_status * num_signal_phases +
            bus_status.index(bus) * num_signal_phases +
            signal_phase.index(signal))

# Parâmetros do Q-learning 
gamma = 0.9
alpha = 0.5
epsilon = 0.6
epsilon_decay = 0.99
min_epsilon = 0.05
episodes = 2000
max_steps_per_episode = 100

Q = np.random.uniform(low=-1, high=1, size=(num_states, num_actions))

def choose_action(state_idx, epsilon_local):
    if random.uniform(0, 1) < epsilon_local:
        return random.randint(0, num_actions - 1)
    else:
        return np.argmax(Q[state_idx])

def reward_function(traffic, bus, signal, action):
    # Ação 0: manter
    if action == 0:
        if signal == 'verde_onibus':
            return 5
        elif signal == 'verde_carro':
            return 2
        else:
            return 0
    
    # Ação 1: alternar_carro
    elif action == 1:
        if bus == 'nenhum':
            return 5
        else:
            return -10
    
    # Ação 2: alternar_onibus
    elif action == 2:
        if bus == 'no_cruzamento':
            if traffic == 'pesado':
                return 25
            elif traffic == 'moderado':
                return 20
            else:  # leve
                return 10
        elif bus == 'aproximando':
            if traffic == 'pesado':
                return 18
            elif traffic == 'moderado':
                return 15
            else:  # leve
                return 10
        else:  # nenhum ônibus
            return -5
    
    # Ação 3: intermitente
    elif action == 3:
        return -3
    
    # Ação 4: prolongado_onibus
    elif action == 4:
        if bus in ['aproximando', 'no_cruzamento']:
            return 15
        else:
            return -10
    
    return 0

def next_bus_status(current_status):
    if current_status == 'nenhum':
        return 'aproximando' if random.random() < 0.2 else 'nenhum'
    elif current_status == 'aproximando':
        return 'no_cruzamento' if random.random() < 0.4 else 'aproximando'
    elif current_status == 'no_cruzamento':
        return 'nenhum'
    return 'nenhum'

def next_traffic_level(current_level):
    return current_level if random.random() < 0.8 else random.choice(traffic_levels)

# Treinamento 
reward_per_episode = []

for episode in range(episodes):
    total_reward = 0
    traffic = random.choice(traffic_levels)
    bus = random.choice(bus_status)
    signal = random.choice(signal_phase)
    state_idx = state_to_index(traffic, bus, signal)

    for step in range(max_steps_per_episode):
        action = choose_action(state_idx, epsilon)
        reward = reward_function(traffic, bus, signal, action)
        total_reward += reward

        # Atualização dos estados
        bus = next_bus_status(bus)
        traffic = next_traffic_level(traffic)

        # Atualiza sinal conforme ação tomada
        if action == 1:
            signal = 'verde_carro'
        elif action in [2, 4]:
            signal = 'verde_onibus'
        elif action == 3:
            signal = random.choice(signal_phase)

        new_state_idx = state_to_index(traffic, bus, signal)

        # Atualização da função Q
        Q[state_idx, action] += alpha * (reward + gamma * np.max(Q[new_state_idx]) - Q[state_idx, action])

        state_idx = new_state_idx

    # Recompensa média por passo neste episódio
    reward_per_episode.append(total_reward / max_steps_per_episode)

    # Decaimento epsilon
    epsilon = max(min_epsilon, epsilon * epsilon_decay)

    if (episode + 1) % 500 == 0:
        print(f"Episódio {episode + 1} - Recompensa média: {reward_per_episode[-1]:.3f} - Epsilon: {epsilon:.3f}")

# Avaliação da política aprendida
test_episodes = 100
total_test_reward = 0

for _ in range(test_episodes):
    total_reward = 0
    traffic = random.choice(traffic_levels)
    bus = random.choice(bus_status)
    signal = random.choice(signal_phase)
    state_idx = state_to_index(traffic, bus, signal)

    for step in range(max_steps_per_episode):
        action = choose_action(state_idx, epsilon_local=0)  # Exploração desligada (greedy)
        reward = reward_function(traffic, bus, signal, action)
        total_reward += reward

        bus = next_bus_status(bus)
        traffic = next_traffic_level(traffic)

        if action == 1:
            signal = 'verde_carro'
        elif action in [2, 4]:
            signal = 'verde_onibus'
        elif action == 3:
            signal = random.choice(signal_phase)

        new_state_idx = state_to_index(traffic, bus, signal)
        state_idx = new_state_idx

    total_test_reward += total_reward / max_steps_per_episode

print(f"\nRecompensa média na avaliação final (epsilon=0) após {test_episodes} episódios: {total_test_reward / test_episodes:.3f}")

# Plot da curva de recompensa média
def moving_average(data, window_size=50):
    return np.convolve(data, np.ones(window_size)/window_size, mode='same')

plt.figure(figsize=(12,6))
plt.plot(moving_average(reward_per_episode))
plt.title('Recompensa Média por Episódio (média móvel)')
plt.xlabel('Episódios')
plt.ylabel('Recompensa Média')
plt.grid(True)
plt.show()

# Imprime a matriz ótima
print("\nTabela Ótima (Estado → Ação Ótima Aprendida):")
print("ID\tTráfego\tÔnibus\tSemáforo\tMelhor Ação")

state_id = 1
for t in traffic_levels:
    for b in bus_status:
        for s in signal_phase:
            idx = state_to_index(t, b, s)
            best_action = np.argmax(Q[idx])
            print(f"{state_id}\t{t.capitalize()}\t{b.capitalize()}\t{s}\t{actions[best_action]}")
            state_id += 1
