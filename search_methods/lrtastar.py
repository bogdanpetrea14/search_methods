from sokoban.map import Map
from sokoban.moves import LEFT, RIGHT, UP, DOWN, BOX_LEFT, BOX_RIGHT, BOX_UP, BOX_DOWN
import random

class LRTAStar:
    def __init__(self, map: Map) -> None:
        self.map = map  # Harta curentă
        self.hashmap = {}  # Hashmap pentru stările și valorile lor euristice
        self.visited_states = {}  # Dict pentru a număra vizitele pe stare
        self.path = []  # Lista de mutări pentru a ajunge la soluție
        self.max_iterations = 100000  # Limită pentru a evita buclele infinite

    def heuristic(self, state):
        """
        Calculăm o euristică mai potrivită pentru Sokoban:
        - Suma distanțelor minime între cutii și ținte
        - Penalizăm cutiile blocate în colțuri
        """
        h = 0
        boxes_positions = list(state.positions_of_boxes.keys())
        targets = state.targets
        
        # Pentru fiecare cutie, găsim ținta cea mai apropiată
        for box_pos in boxes_positions:
            # Calculăm distanțele față de ținte
            min_dist = float('inf')
            for target in targets:
                dist = abs(box_pos[0] - target[0]) + abs(box_pos[1] - target[1])
                min_dist = min(min_dist, dist)
            h += min_dist
            
        return h

    def solver(self):
        """Implementăm algoritmul LRTA* pentru Sokoban cu mecanisme pentru evitarea buclelor"""
        solution_moves = []  # Lista de mutări pentru soluție
        iterations = 0
        
        while not self.map.is_solved() and iterations < self.max_iterations:
            iterations += 1
            
            # Serializăm starea curentă pentru a verifica buclele
            current_state_hash = hash(self.map)
            
            # Incrementăm contorul pentru această stare
            self.visited_states[current_state_hash] = self.visited_states.get(current_state_hash, 0) + 1
            
            # Dacă am vizitat această stare de prea multe ori, introducem randomizare
            visit_count = self.visited_states[current_state_hash]
            
            # Obținem mutările posibile
            possible_moves = self.map.filter_possible_moves()
            
            if not possible_moves:
                print("Nu există mutări valide disponibile.")
                return None
            
            # Alege aleatoriu dacă am vizitat starea de prea multe ori (evită bucla)
            if visit_count > 3:
                # Cu cât am vizitat starea de mai multe ori, cu atât crește șansa de a alege aleatoriu
                randomize_chance = min(0.9, visit_count * 0.1)
                if random.random() < randomize_chance:
                    random_move = random.choice(possible_moves)
                    self.map.apply_move(random_move)
                    solution_moves.append(random_move)
                    continue
            
            # Procesul normal LRTA*
            best_move = None
            best_value = float('inf')
            
            # Evaluăm fiecare mutare posibilă
            for move in possible_moves:
                next_state = self.map.copy()
                next_state.apply_move(move)
                next_state_hash = hash(next_state)
                
                # Calculăm o penalizare pentru stările vizitate frecvent
                revisit_penalty = self.visited_states.get(next_state_hash, 0) * 10
                
                # Dacă starea nu există în hashmap, o adăugăm cu valoarea euristică
                if next_state_hash not in self.hashmap:
                    self.hashmap[next_state_hash] = self.heuristic(next_state)
                
                # Calculăm valoarea acestei mutări (cost + euristică + penalizare)
                value = 1 + self.hashmap[next_state_hash] + revisit_penalty
                
                # Păstrăm mutarea cu cea mai mică valoare
                if value < best_value:
                    best_value = value
                    best_move = move
            
            # Actualizăm valoarea euristică a stării curente în hashmap
            # Adăugăm o mică creștere pentru a evita buclele
            self.hashmap[current_state_hash] = best_value + visit_count * 0.1
            
            # Aplicăm cea mai bună mutare
            self.map.apply_move(best_move)
            solution_moves.append(best_move)
            
            # Verificăm dacă am ajuns la soluție
            if self.map.is_solved():
                return solution_moves
                
        if iterations >= self.max_iterations:
            print(f"S-a atins numărul maxim de iterații ({self.max_iterations}) fără a găsi o soluție.")
        
        return solution_moves
