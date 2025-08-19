import json
import os
import random
from copy import deepcopy

KB_FILE = "kb.json"
STATS_FILE = "stats.json"

# -- Gestión de KB y Estadísticas --

def cargar_json(ruta, default):
    if os.path.exists(ruta):
        with open(ruta, "r", encoding="utf-8") as f:
            return json.load(f)
    return default

def guardar_json(ruta, contenido):
    with open(ruta, "w", encoding="utf-8") as f:
        json.dump(contenido, f, indent=2)

kb = cargar_json(KB_FILE, {})
stats = cargar_json(STATS_FILE, {"wins": 0, "losses": 0, "draws": 0, "games": 0})

# -- Funciones de Juego --

def estado_a_clave(tablero):
    return "".join(tablero)

def mostrar_tablero(tablero):
    print()
    for i in range(0, 9, 3):
        print(" {} | {} | {} ".format(*tablero[i:i+3]))
        if i < 6:
            print("---+---+---")
    print()

def casilla_libre(tablero, idx):
    return tablero[idx] == "_"

def turno_usuario(tablero, ficha):
    while True:
        try:
            pos = int(input(f"Tu turno ({ficha}). Ingresa 1–9: ")) - 1
            if pos not in range(9) or not casilla_libre(tablero, pos):
                print("Casilla inválida, prueba otra vez.")
            else:
                return pos
        except ValueError:
            print("Debes ingresar un número del 1 al 9.")

def minimax(tab, ficha, maxim=True):
    otro = "O" if ficha == "X" else "X"
    if revisar_victoria(tab, otro):
        return ((-1, 0) if maxim else (1, 0))
    if "_" not in tab:
        return (0, 0)
    mejor = (-2, None) if maxim else (2, None)
    for i in range(9):
        if tab[i] == "_":
            tab[i] = ficha if maxim else otro
            score, _ = minimax(tab, ficha, not maxim)
            tab[i] = "_"
            if (maxim and score > mejor[0]) or (not maxim and score < mejor[0]):
                mejor = (score, i)
    return mejor

def turno_maquina(tablero, ficha, history):
    key = estado_a_clave(tablero)
    entry = kb.get(key, {"moves": {}})
    moves = entry["moves"]
    if moves:
        best = max(
            moves.items(),
            key=lambda kv: kv[1]["wins"] / kv[1]["plays"]
        )
        jugada = int(best[0])
    else:
        _, jugada = minimax(tablero[:], ficha)
        if jugada is None:
            libres = [i for i, c in enumerate(tablero) if c == "_"]
            jugada = random.choice(libres)
    history.append((key, jugada))
    print(f"La máquina juega en {jugada+1}")
    return jugada

def revisar_victoria(tablero, ficha):
    combos = [
        (0,1,2), (3,4,5), (6,7,8),
        (0,3,6), (1,4,7), (2,5,8),
        (0,4,8), (2,4,6)
    ]
    return any(all(tablero[i] == ficha for i in combo) for combo in combos)

# -- Flujo de Partida --

def partida():
    tablero = ["_"] * 9
    history = []
    maquina_empieza = bool(random.getrandbits(1))
    jugador_ficha = "O" if maquina_empieza else "X"
    maquina_ficha = "X" if maquina_empieza else "O"
    turno = "maquina" if maquina_empieza else "usuario"

    print("La máquina empieza." if maquina_empieza else "Tú empiezas.")
    mostrar_tablero(tablero)

    while True:
        if turno == "usuario":
            idx = turno_usuario(tablero, jugador_ficha)
            tablero[idx] = jugador_ficha
            if revisar_victoria(tablero, jugador_ficha):
                mostrar_tablero(tablero)
                print("¡Has ganado!")
                resultado = "loss"
                break
            turno = "maquina"
        else:
            idx = turno_maquina(tablero, maquina_ficha, history)
            tablero[idx] = maquina_ficha
            if revisar_victoria(tablero, maquina_ficha):
                mostrar_tablero(tablero)
                print("La máquina gana.")
                resultado = "win"
                break
            turno = "usuario"

        mostrar_tablero(tablero)
        if "_" not in tablero:
            print("Empate.")
            resultado = "draw"
            break

    for state_key, move in history:
        kb.setdefault(state_key, {"moves": {}})
        mv = kb[state_key]["moves"].setdefault(str(move), {"plays": 0, "wins": 0})
        mv["plays"] += 1
        if resultado == "win":
            mv["wins"] += 1

    stats["games"] += 1
    if resultado == "win":
        stats["wins"] += 1
    elif resultado == "loss":
        stats["losses"] += 1
    else:
        stats["draws"] += 1

    guardar_json(KB_FILE, kb)
    guardar_json(STATS_FILE, stats)

def mostrar_estadisticas():
    print("\n=== Estadísticas Globales ===")
    print(f"Partidas jugadas: {stats['games']}")
    print(f"Victorias máquina: {stats['wins']}")
    print(f"Victorias usuario: {stats['losses']}")
    print(f"Empates: {stats['draws']}\n")

if __name__ == "__main__":
    while True:
        partida()
        mostrar_estadisticas()
        again = input("¿Jugar de nuevo? (s/n): ").strip().lower()
        if again != "s":
            print("¡Gracias por jugar!")
            break
