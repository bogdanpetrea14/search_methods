from sokoban.map import Map
from sokoban.moves import LEFT, RIGHT, UP, DOWN, BOX_LEFT, BOX_RIGHT, BOX_UP, BOX_DOWN
import random
from typing import List, Tuple

random.seed(0)

class BeamSearch:
    def __init__(self, map: Map, beam_width: int = 50, max_iterations: int = 100000):
        """
        Inițializează algoritmul Beam Search pentru Sokoban.

        Args:
            map: Harta inițială a jocului
            beam_width: Lățimea beam-ului - câte stări sunt explorate la fiecare nivel
            max_iterations: Limita de iterații pentru a preveni buclele infinite
        """
        self.map = map  # Harta principală
        self.beam_width = beam_width
        self.max_iterations = max_iterations
        self.visited = set()  # Set pentru a urmări stările vizitate

    def combined_push_heuristic(self, state: Map) -> float:
        """
        Calculează o euristică pentru Sokoban pe baza distanței Manhattan între cutii și ținte.
        """
        total_distance = 0
        boxes_positions = list(state.positions_of_boxes.keys())
        targets = state.targets
        
        for box_pos in boxes_positions:
            min_distance = float('inf')
            for target in targets:
                distance = abs(box_pos[0] - target[0]) + abs(box_pos[1] - target[1])
                min_distance = min(min_distance, distance)
            total_distance += min_distance
        return total_distance

    def solve(self):
        """
        Algoritmul Beam Search pentru Sokoban.
        
        Returns:
            Lista de mutări care rezolvă problema sau None dacă nu s-a găsit soluție.
        """
        initial_state = self.map.copy()

        # Începem cu beam-ul care conține doar starea inițială
        beam = [(initial_state, [], 0)]  # (state, path, cost)
        self.visited.add(str(initial_state))  # Mark the initial state as visited

        solution_moves = []  # Mișcările care duc la soluție

        for iteration in range(self.max_iterations):
            candidate_list = []  # Lista de candidați pentru beam

            for current_state, path, current_cost in beam:
                if current_state.is_solved():
                    print(f"Soluție găsită în {iteration} iterații!")
                    solution_moves = path  # Salvăm mișcările care ne-au dus la soluție
                    break

                # Obține toate mișcările posibile din această stare
                possible_moves = current_state.filter_possible_moves()

                for move in possible_moves:
                    next_state = current_state.copy()

                    next_state.apply_move(move)
                    state_key = str(next_state)

                    # Verificăm dacă noua stare a fost deja vizitată
                    if state_key in self.visited:
                        continue

                    # Marcăm starea ca vizitată
                    self.visited.add(state_key)

                    # Calculăm costul noii stări folosind euristica
                    cost = self.combined_push_heuristic(next_state)

                    # Salvăm starea și calea ei pentru beam-ul următor
                    new_path = path + [move]
                    candidate_list.append((next_state, new_path, cost))

            if not candidate_list:
                continue  # Dacă nu există candidați, continuăm cu următoarea iterație

            # Sortează candidații după valoarea euristică
            candidate_list.sort(key=lambda x: x[2])

            # Păstrăm doar cele mai bune `beam_width` stări
            beam = [(state, path, cost) for state, path, cost in candidate_list[:self.beam_width]]

            if solution_moves:  # Dacă soluția este găsită, oprim căutarea
                break

        if solution_moves:
            # Aplicăm mișcările pe harta principală
            for move in solution_moves:
                print(f"Aplicăm mișcarea: {move}")
                self.map.apply_move(move)  # Aplicăm mișcarea pe harta principală
            return solution_moves

        print("Nu s-a găsit soluția în numărul maxim de iterații.")
        return None
