import keyboard
import os
from collections import deque
import time
from IPython.display import clear_output


# -------------------------------------------------------------------------------------------------------------
# THE SOKOBAN ENGINE:

key_to_dir = {
    'w': 'U',
    's': 'D',
    'a': 'L',
    'd': 'R',
    'q': 'Quit'
}

def get_input():
    while True:
        event = keyboard.read_event()
        if event.event_type == keyboard.KEY_DOWN:
            if event.name.lower() in key_to_dir:
                return key_to_dir[event.name.lower()] 
            

def clear_screen():
    os.system('cls' if os.name == 'nt' else 'clear')
    clear_output(wait=True)

class SakobanEngine:
    def __init__(self, level_str):
        # 1. Parsing the data properly
        input_parts = level_str.split(':')
        self.width = int(input_parts[0])
        initial_chars = list(input_parts[1])

        # 2. Creating the 'World Seed' (Walls and Goals)
        self.seed = []
        for char in initial_chars:
            if char in ['.', '+', '*']:
                self.seed.append('.')
            elif char == '#':
                self.seed.append('#')
            else:
                self.seed.append(" ")

        # 3. Creating the 'Dynamic State' (Changing Positions: Pusher and Boxes)
        self.dyn_state = []
        for char in initial_chars:
            if char in ['@', '+']:
                self.dyn_state.append('@')
            elif char in ['$', '*']:
                self.dyn_state.append('$')
            else:
                self.dyn_state.append(' ')
    
    def get_pos(self, state_list, char):
        return state_list.index(char) if char in state_list else -1
    
    def move(self, curr_dyn_state, direction):

        new_dyn_state = list(curr_dyn_state)

        Pos_Change = {
            'L': -1,
            'R': +1,
            'U': -self.width,
            'D': self.width
        }
        if direction not in Pos_Change: return new_dyn_state
        
        current_loc = self.get_pos(new_dyn_state, '@')
        target_loc = current_loc + Pos_Change[direction]
        beyond_targetloc = target_loc + Pos_Change[direction]

        if self.seed[target_loc] == '#':
            return new_dyn_state
        
        if new_dyn_state[target_loc] == '$':
            if self.seed[beyond_targetloc] != '#' and new_dyn_state[beyond_targetloc] == ' ':
                new_dyn_state[beyond_targetloc] = '$'
                new_dyn_state[target_loc] = '@'
                new_dyn_state[current_loc] = ' '
            return new_dyn_state
        if new_dyn_state[target_loc] == ' ':
            new_dyn_state[target_loc] = '@'
            new_dyn_state[current_loc] = ' '

        return new_dyn_state
    
    def render(self):
        output = ""
        for i in range(len(self.dyn_state)):
            seed = self.seed[i]
            state = self.dyn_state[i]
            render_result = ''

            if seed == '#' and state == ' ':
                render_result = '#'
            elif seed == '.' and state == '@':
                render_result = '+'
            elif seed == ' ' and state == '@':
                render_result = '@'
            elif seed == '.' and state == '$':
                render_result = '*'
            elif seed == ' ' and state == '$':
                render_result = '$'
            elif seed == '.' and state == ' ':
                render_result = '.'
            elif seed == ' ' and state == ' ':
                render_result = ' '
            
            output = output + render_result
            
            if (i + 1)%self.width == 0:
                output = output + "\n"
        
        print(output)
    
    def get_state_key(self, dyn_stateLIST):
        dyn_state_STR = ""
        for e in dyn_stateLIST:
            dyn_state_STR += e
        return dyn_state_STR

    
    def is_won(self, gamestate):
        for i in range(len(gamestate)):
            if gamestate[i] == '$':
                if self.seed[i] != '.':
                    return False
        return True
    
    def is_deadlocked(self, state):
        for idx in range(len(state)):
            if state[idx] == '$':
                if self.seed[idx] == '.':
                    continue
                else:
                    idx_up = idx - self.width
                    idx_down = idx + self.width
                    idx_left = idx - 1
                    idx_right = idx + 1

                    wall_up    = self.seed[idx_up] == '#'
                    wall_down  = self.seed[idx_down] == '#'
                    wall_left  = self.seed[idx_left] == '#'
                    wall_right = self.seed[idx_right] == '#'

                    if (
                        (wall_up and wall_left) or
                        (wall_up and wall_right) or
                        (wall_down and wall_left) or
                        (wall_down and wall_right)
                    ):
                        return True
        return False


                    

                        
    
    def solve_board(self, world_seed, start_state):
        BFS_queue = deque([(start_state, "")])
        visited = {self.get_state_key(start_state)}
        while BFS_queue: 
            current_state, path = BFS_queue.popleft()

            if self.is_won(current_state):
                return path
            
            for Direction in ['U', 'D', 'L', 'R']:
                next_state = self.move(current_state, Direction)
                next_state_key = self.get_state_key(next_state)

                if next_state_key not in visited:
                    if not self.is_deadlocked(next_state): # To make sure we are avoiding adding deadlocked states to our tree
                        new_path = path + Direction
                        BFS_queue.append((next_state, new_path))
                        visited.add(next_state_key)
        return None

# ---------------------------------------------------------------------------------------------------------------------------------------------------
# PLAYING THE GAME


def manual_gameplay(level_string):
    game = SakobanEngine(level_string)
    current_board_state = game.dyn_state

    while not game.is_won(current_board_state):
        clear_screen()
        game.render()
        action = input().lower
        if action == 'q': break
        current_board_state = game.move(current_board_state, key_to_dir[action])
        game.dyn_state = current_board_state
        
    
    if game.is_won(current_board_state):
        game.render()
        print("Level Cleared!")
       
def solution_playback(level_string, lurd_string):
    if lurd_string is None:
        print("No solution found")
        return
    
    print(f"Found solution: {lurd_string}")
    print("Playing the solution... ")
    time.sleep(4)

    game = SakobanEngine(level_string)
    current_state = game.dyn_state
    game.render()
    time.sleep(2)

    for move_char in lurd_string:
        clear_screen()

        current_state = game.move(current_state, move_char)
        game.dyn_state = current_state
        game.render()
        time.sleep(2)
    
    print("Level Clear!")

def automated_gameplay(level_string):
    game = SakobanEngine(level_string)
    print("Solving...")
    solution = game.solve_board(game.seed, game.dyn_state)
    time.sleep(0.5)
    solution_playback(level_string, solution)



if __name__ == "__main__":

    while True:
        print("___ SOKOBAN GAME ___")
        print("1. Manually Playable Version")
        print("2. Automated Solving & Playback")
        print("3. quit")

        option = input("What do you want to do? (1, 2 or 3): ")

        if option == '1':
            lev_str = input("Input the level string of the board you want to play: ")
            print("Starting Manual Game... Use W, A, S, D to move and Q to quit.")
            manual_gameplay(lev_str)

        elif option == '2':
            lev_str = input("Input the level string of the board you want to solve and playback: ")
            automated_gameplay(lev_str)
        
        elif option == '3':
            print("Exiting...")
            break
        else: print("Invalid choice.")
    
