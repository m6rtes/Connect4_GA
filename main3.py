# Martín Gerardo Tánori Sitten - A01252900
# April 20, 2026
# 
# Connect 4 with Genetic Algorithms

def create_board():
    return [[' ' for _ in range(6)] for _ in range(6)]

def display_board(board):
    print("\n   " + "   ".join(str(i) for i in range(1, 7)))
    print(" " + "+---" * 6 + "+")
    for i, row in enumerate(board):
        print(f" | {' | '.join(row)} |")
        print(" " + "+---" * 6 + "+")

def check_win(board, player):
    # Check rows
    for row in board:
        for c in range(3): # Check for 4 in a row in 6 columns
            if all(s == player for s in row[c:c+4]):
                return True
    # Check columns
    for col in range(6):
        for r in range(3): # Check for 4 in a column in 6 rows
            if all(board[r+i][col] == player for i in range(4)):
                return True
    # Check diagonals (top-left to bottom-right)
    for r in range(3):
        for c in range(3):
            if all(board[r+i][c+i] == player for i in range(4)):
                return True
    # Check diagonals (top-right to bottom-left)
    for r in range(3):
        for c in range(3, 6):
            if all(board[r+i][c-i] == player for i in range(4)):
                return True
    return False

def check_draw(board):
    return all(cell != ' ' for row in board for cell in row)

def play_game():
    board = create_board()
    current_player = 'X'
    game_over = False

    print("¡Bienvenido al juego 6x6 (Cuatro en línea)!\n")
    print("Jugador 'X' vs Jugador 'O'")
    print("Para hacer un movimiento, introduce el número de la columna (ej. 1 para Columna 1).")

    while not game_over:
        display_board(board)
        try:
            col_input = input(f"Jugador {current_player}, introduce tu movimiento (columna): ")
            col = int(col_input) - 1

            if not (0 <= col < 6):
                print("¡Columna fuera del tablero! Intenta de nuevo. Debe ser entre 1 y 6.")
                continue

            # Find the lowest available row in the chosen column
            row = -1
            for r in range(5, -1, -1): # Start from bottom row (5) to top (0)
                if board[r][col] == ' ':
                    row = r
                    break
            
            if row == -1:
                print("¡Esa columna está llena! Intenta de nuevo.")
                continue

            board[row][col] = current_player

            if check_win(board, current_player):
                display_board(board)
                print(f"¡Felicidades, Jugador {current_player}! ¡Has ganado!")
                game_over = True
            elif check_draw(board):
                display_board(board)
                print("¡Es un empate!")
                game_over = True
            else:
                current_player = 'O' if current_player == 'X' else 'X'
        except ValueError:
            print(f"Entrada inválida. Asegúrate de introducir un número entero para la columna.")
        except Exception as e:
            print(f"Ocurrió un error inesperado: {e}.")

    print("Fin del juego.")

CONFIG = {
    "POPULATION_SIZE": 50,
    "GENERATIONS": 10,
    "MUTATION_RATE": 0.15,
    "CROSSOVER_RATE": 0.8,
    "TOURNAMENT_SIZE": 3,
    "ELITISM": 2,
    "MATCHES_PER_FITNESS": 5
}

# evaluation + movement
import random

def get_valid_moves(board):
    return [c for c in range(6) if board[0][c] == ' ']

def simulate_move(board, col, player):
    new_board = [row[:] for row in board]
    for r in range(5, -1, -1):
        if new_board[r][col] == ' ':
            new_board[r][col] = player
            break
    return new_board

def evaluate_window(window, player, genome):
    opponent = 'O' if player == 'X' else 'X'
    score = 0

    if window.count(player) == 4:
        score += genome["w4"]
    elif window.count(player) == 3 and window.count(' ') == 1:
        score += genome["w3"]
    elif window.count(player) == 2 and window.count(' ') == 2:
        score += genome["w2"]

    if window.count(opponent) == 3 and window.count(' ') == 1:
        score -= genome["block"]

    return score

def evaluate_board(board, player, genome):
    score = 0

    # Centro
    center_col = 3
    center_count = [board[r][center_col] for r in range(6)].count(player)
    score += center_count * genome["center"]

    # Horizontal
    for r in range(6):
        for c in range(3):
            window = [board[r][c+i] for i in range(4)]
            score += evaluate_window(window, player, genome)

    # Vertical
    for c in range(6):
        for r in range(3):
            window = [board[r+i][c] for i in range(4)]
            score += evaluate_window(window, player, genome)

    # Diagonales
    for r in range(3):
        for c in range(3):
            window = [board[r+i][c+i] for i in range(4)]
            score += evaluate_window(window, player, genome)

    for r in range(3):
        for c in range(3,6):
            window = [board[r+i][c-i] for i in range(4)]
            score += evaluate_window(window, player, genome)

    return score

def minimax(board, depth, alpha, beta, maximizing, player, genome):
    valid_moves = get_valid_moves(board)
    opponent = 'O' if player == 'X' else 'X'

    if depth == 0 or check_win(board, player) or check_win(board, opponent):
        return evaluate_board(board, player, genome), None

    if maximizing:
        value = float('-inf')
        best_col = random.choice(valid_moves)
        for col in valid_moves:
            new_board = simulate_move(board, col, player)
            score, _ = minimax(new_board, depth-1, alpha, beta, False, player, genome)
            if score > value:
                value = score
                best_col = col
            alpha = max(alpha, value)
            if alpha >= beta:
                break
        return value, best_col
    else:
        value = float('inf')
        for col in valid_moves:
            new_board = simulate_move(board, col, opponent)
            score, _ = minimax(new_board, depth-1, alpha, beta, True, player, genome)
            value = min(value, score)
            beta = min(beta, value)
            if beta <= alpha:
                break
        return value, None


def choose_move(board, player, genome):
    valid = get_valid_moves(board)
    opponent = 'O' if player == 'X' else 'X'

    # Gana inmediato
    for col in valid:
        if check_win(simulate_move(board, col, player), player):
            return col

    # Bloquea derrota inmediata
    for col in valid:
        if check_win(simulate_move(board, col, opponent), opponent):
            return col

    # Si no, minimax
    _, col = minimax(board, 4, -1e9, 1e9, True, player, genome)
    return col

def choose_move_fast(board, player, genome):
    valid = get_valid_moves(board)
    opponent = 'O' if player == 'X' else 'X'

    # Gana inmediato
    for col in valid:
        if check_win(simulate_move(board, col, player), player):
            return col

    # Bloquea derrota inmediata
    for col in valid:
        if check_win(simulate_move(board, col, opponent), opponent):
            return col

    # Greedy heurístico
    best_score = float('-inf')
    best_col = random.choice(valid)

    for col in valid:
        new_board = simulate_move(board, col, player)
        score = evaluate_board(new_board, player, genome)
        if score > best_score:
            best_score = score
            best_col = col

    return best_col

# genetics
def random_genome():
    return {
        "w2": random.uniform(0, 3),
        "w3": random.uniform(3, 10),
        "w4": random.uniform(50, 150),
        "block": random.uniform(2, 10),
        "center": random.uniform(0, 5),
    }

def create_population(size):
    return [random_genome() for _ in range(size)]

# game rounds
def play_ai_vs_ai(g1, g2):
    board = create_board()
    current = 'X'

    while True:
        if current == 'X':
            col = choose_move(board, 'X', g1)
        else:
            col = choose_move(board, 'O', g2)

        board = simulate_move(board, col, current)

        if check_win(board, current):
            return current
        if check_draw(board):
            return None

        current = 'O' if current == 'X' else 'X'

def play_ai_vs_random_detailed(genome):
    board = create_board()
    current_player = 'X'
    moves = 0
    ai_threats = 0
    blocks = 0

    while True:
        valid_moves = get_valid_moves(board)

        if current_player == 'X':
            # IA
            col = choose_move_fast(board, 'X', genome)
        else:
            # Random
            col = random.choice(valid_moves)

        # Detectar bloqueo
        if current_player == 'X':
            for c in valid_moves:
                if check_win(simulate_move(board, c, 'O'), 'O') and c == col:
                    blocks += 1

        board = simulate_move(board, col, current_player)
        moves += 1

        # Detectar amenazas creadas
        if current_player == 'X':
            score = evaluate_board(board, 'X', genome)
            if score > 50:
                ai_threats += 1

        if check_win(board, current_player):
            if current_player == 'X':
                return "win", moves, ai_threats, blocks
            else:
                return "loss", moves, ai_threats, blocks

        if check_draw(board):
            return "draw", moves, ai_threats, blocks

        current_player = 'O' if current_player == 'X' else 'X'


# fitness
def evaluate_fitness(genome):
    score = 0

    for _ in range(CONFIG["MATCHES_PER_FITNESS"]):
        result, moves, threats, blocks = play_ai_vs_random_detailed(genome)

        # Resultado principal
        if result == "win":
            score += 120
        elif result == "draw":
            score += 30
        else:
            score -= 80

        # Calidad del juego
        score += moves * 0.5          # partidas más largas son mejores
        score += threats * 10         # crear amenazas
        score += blocks * 15          # bloquear es MUY valioso

    return score


# selection
def tournament_selection(population, fitnesses):
    selected = random.sample(list(zip(population, fitnesses)), CONFIG["TOURNAMENT_SIZE"])
    selected.sort(key=lambda x: x[1], reverse=True)
    return selected[0][0]

def crossover(p1, p2):
    return {k: random.choice([p1[k], p2[k]]) for k in p1}

def mutate(genome):
    for k in genome:
        if random.random() < CONFIG["MUTATION_RATE"]:
            genome[k] += random.uniform(-1, 1)
            genome[k] = max(0, genome[k])
    return genome

# training 
def train_ai():
    population = create_population(CONFIG["POPULATION_SIZE"])

    for gen in range(CONFIG["GENERATIONS"]):
        fitnesses = [evaluate_fitness(ind) for ind in population]

        new_population = []

        # Elitismo
        sorted_pairs = sorted(zip(fitnesses, population), key=lambda x: x[0], reverse=True)
        sorted_pop = [x for _, x in sorted_pairs]
        new_population.extend(sorted_pop[:CONFIG["ELITISM"]])

        while len(new_population) < CONFIG["POPULATION_SIZE"]:
            p1 = tournament_selection(population, fitnesses)
            p2 = tournament_selection(population, fitnesses)

            child = crossover(p1, p2)
            child = mutate(child)

            new_population.append(child)

        population = new_population
        print(f"Generación {gen} | Mejor fitness: {max(fitnesses)}")

    # Mejor individuo final
    fitnesses = [evaluate_fitness(ind) for ind in population]
    best = population[fitnesses.index(max(fitnesses))]

    return best

# play vs ai
def play_vs_ai(ai_genome):
    board = create_board()
    current_player = 'X'

    while True:
        display_board(board)

        if current_player == 'X':
            col = int(input("Tu turno (1-6): ")) - 1
        else:
            col = choose_move(board, 'O', ai_genome)
            print(f"IA juega columna {col+1}")

        if not (0 <= col < 6) or board[0][col] != ' ':
            print("Movimiento inválido")
            continue

        for r in range(5, -1, -1):
            if board[r][col] == ' ':
                board[r][col] = current_player
                break

        if check_win(board, current_player):
            display_board(board)
            print("Ganador:", current_player)
            break

        if check_draw(board):
            display_board(board)
            print("Empate")
            break

        current_player = 'O' if current_player == 'X' else 'X'

print("Entrenando IA...")

best_ai = train_ai()

print("\nJuega contra la IA entrenada")

play_vs_ai(best_ai)