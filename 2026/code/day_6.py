from __future__ import annotations
import math
from solution_base import Solution 
from typing import Dict, Iterable, Set, Tuple

STARTING_COORDS = (0, 0)
RIGHT = (1, 0)
BELOW = (0, 1)
LEFT = (-1, 0)
TOP = (0, -1)
# Right, Below, Left, Top
DIRECTION_OFFSETS = [RIGHT, BELOW, LEFT, TOP]

PART_TWO_LIGHT = 2026

# TODO: Generalise part two so that it can work for different orientations/puzzle inputs
# TODO: Brush up on linear algebra and clean up part two as it is very messy
# NOTE: Simultaneously some of the best and worst code I have written 
#       Part One is pretty well done, being an adaptation of BFS to construct the grid
#       Part Two on the overhand is quite poor and is a result of me wanting to finish quickly.
#       It needs some adapting and cleaning up.

class Light(): 
    def __init__(self, id : int):
        self.id = id  
        self.coords = None 
        self.neighbours : Set[Light] = set() 
        self.valid_directions = []

    def __eq__(self, light : Light):
        if light is None: return False
        return self.id == light.id

    def __hash__(self):
        return hash(self.id)

    def add_neighbour(self, light : Light) -> None: 
        self.neighbours.add(light) 

    def get_degree(self) -> int: 
        return len(self.neighbours)  

    def get_assigned_neighbours(self) -> int: 
        return len([x for x in self.neighbours if x.coords])

    def calculate_valid_directions(self, bottom_right_corner_coords : Tuple[int, int]) -> None:
        if self.coords is None: return
        max_x, max_y = bottom_right_corner_coords
        direction_key = (*self.coords, self.get_degree())
        match direction_key: 
            # Bottom left
            case (0, 0, 2): self.valid_directions = [RIGHT, BELOW] 
            # Top left 
            case (_, 0, 2): self.valid_directions = [LEFT, BELOW] 
            # Top middle 
            case (_, 0, 3): self.valid_directions = [LEFT, RIGHT, BELOW]
            # Bottom Left 
            case (0, y, 2) if y == max_y: self.valid_directions = [RIGHT, TOP]
            # Left-most column
            case (0, _, 3): self.valid_directions = [BELOW, TOP, RIGHT]
            # Bottom right 
            case(x, y, 2) if x == max_x and y == max_y: self.valid_directions = [LEFT, TOP]
            # Right-most column
            case (x, _, 3) if x == max_x: self.valid_directions = [LEFT, BELOW, TOP]
            # Bottom row
            case (_, y, 3) if y == max_y: self.valid_directions = [LEFT, RIGHT, TOP] 
            # Anything else
            case _: self.valid_directions = DIRECTION_OFFSETS

    def assign_neighbour_direction(self, connected_light : Light) -> tuple:
        assigned_directions = [(neighbour.coords[0] - self.coords[0], neighbour.coords[1] - self.coords[1]) 
                               for neighbour in self.neighbours if neighbour.coords ]        
        remaining_direction = [x for x in self.valid_directions if x not in assigned_directions][0]
        connected_light.coords = (self.coords[0] + remaining_direction[0], self.coords[1] + remaining_direction[1])

class DaySix(Solution): 
    def __init__(self) -> None: 
        super().__init__()
        self.lights : Dict[int, Light] = {}

    def parse_line(self, line : str) -> tuple: 
        light_number, connected_lights = line.split("-")
        return (int(light_number), [int(light_ID) for light_ID in connected_lights.split(",")])

    def choose_starting_light(self, lights: Iterable[Light]) -> Light:
        for light in lights: 
            if light.get_degree() == 2: return light 
        raise ValueError("Unable to find a starting light. No light exists with a degree of 2, something has gone horribly wrong.")

    def get_next_edge_light(self, light : Light, prev_light : Light) -> Light: 
        for connected_light in light.neighbours: 
            if connected_light.get_degree() == 2 and connected_light != prev_light: 
                return connected_light
            elif connected_light.get_degree() == 3 and connected_light != prev_light: 
                return connected_light
        raise ValueError("Unable to select next light. Something has gone horribly wrong")

    def fill_corners(self, starting_light : Light) -> None:  
        i = 0
        direction_offset = DIRECTION_OFFSETS[i]
        
        light = self.get_next_edge_light(starting_light, None) 
        prev_light = starting_light
        light.coords = (starting_light.coords[0] + direction_offset[0], starting_light.coords[1] + direction_offset[1])

        while(light != starting_light): 
            next_light = self.get_next_edge_light(light, prev_light)            
            next_light.coords = (light.coords[0] + direction_offset[0], light.coords[1] + direction_offset[1])
            
            if next_light.get_degree() == 2: 
                i = (i + 1) % len(DIRECTION_OFFSETS)
                direction_offset = DIRECTION_OFFSETS[i]

            prev_light = light 
            light = next_light

    def select_next_light(self, light_queue : Set[Light]) -> Light:
        lowest_degree = float("inf")
        assigned_neighbours = 0
        next_light = None

        for light in light_queue: 
            if light.get_degree() < lowest_degree: 
                lowest_degree = light.get_degree() 
                next_light = light   
                assigned_neighbours = light.get_assigned_neighbours() 
            elif lowest_degree == 4 and light.get_degree() == 4 and light.get_assigned_neighbours() > assigned_neighbours: 
                assigned_neighbours = light.get_assigned_neighbours()
                next_light = light
                        
        light_queue.remove(next_light)
        return next_light

    def get_bottom_right_corner_coords(self, lights : Iterable[Light]) -> tuple: 
        for light in lights: 
            if light.get_degree() == 2: 
                x, y = coords = light.coords
                if x != 0 and y != 0: return coords

    def task_one(self) -> int:      
        for line in self.get_puzzle_input(): 
            light_number, connected_lights = self.parse_line(line) 
            light = self.lights.setdefault(light_number, Light(light_number))
            for light_id in connected_lights: 
                connected_light = self.lights.setdefault(light_id, Light(light_id))
                light.add_neighbour(connected_light)
                connected_light.add_neighbour(light)

        starting_light = self.choose_starting_light(self.lights.values())
        starting_light.coords = STARTING_COORDS 
        self.fill_corners(starting_light)   
        
        bottom_right_corner_coords = self.get_bottom_right_corner_coords(self.lights.values())
        light_queue = set([starting_light])
        visited_lights = set()

        while(light_queue): 
            light = self.select_next_light(light_queue) 
            light.calculate_valid_directions(bottom_right_corner_coords)
            visited_lights.add(light)

            for connected_light in light.neighbours:
                if not connected_light.coords: light.assign_neighbour_direction(connected_light)
                if connected_light not in visited_lights and connected_light not in light_queue: 
                    light_queue.add(connected_light)  

        centre_coords = (bottom_right_corner_coords[0] // 2, bottom_right_corner_coords[1] // 2)
        for light in self.lights.values(): 
            if light.coords == centre_coords: return light.id
        raise ValueError(f"Unable to find a light at centre {centre_coords}. Grid has likely not been generated correctly")

    def find_coordinates_to_map(self) -> Tuple[int, int, int]: 
        for light_id, light in self.lights.items(): 
            if light_id == PART_TWO_LIGHT: 
                return [*light.coords, 1]

    def generate_mapping_matrix(self, transformed_light_coords : Light[Light], inverse_matrix : Light[Light]) -> Light[Light]:
        # Create matrix M to map new points onto
        mapping_matrix = [] 
        for i, row in enumerate(transformed_light_coords):
            mapping_matrix_row = []
            for j in range(len(row)):
                res = 0
                for k in range(len(inverse_matrix)):
                    res += transformed_light_coords[k][j] * inverse_matrix[i][k] 
                mapping_matrix_row.append(math.ceil(res) if res > 0.5 else math.floor(res))
            mapping_matrix.append(mapping_matrix_row) 
        return mapping_matrix

    def task_two(self) -> int: 
        # I calculated this using an online tool, implementing a solver would take too long :/
        # It's the inverse of the matrix A = [[4, 13, 1], [33, 31, 1], [[9, 4, 1]] 
        # Where matrix A is the coordinates of the Lights 1, 2 and 3 from the grid produced in part one
        # NOTE: This is hardcoded to a specific orientation of the grid and specific puzzle input. 
        #       Different puzzle inputs and orientations (ie. choosing a different corner as (0,0)) won't work   
        # TODO implement a solver and brush up on linear algebra
        # TODO implement a better matrix multiplication algortithm
        inverse_matrix = [
            [-1/13, 1/39, 2/39], 
            [8/117, 5/351, -29/351], 
            [49/117, -101/351, 305/351]
        ]

        # Coordinates of lights 1, 2 and 3 in the new coordinate space 
        transformed_light_coords = [
            [47, 30], 
            [29, 59], 
            [56, 35]
        ]

        coordinates_to_map = self.find_coordinates_to_map()
        mapping_matrix = self.generate_mapping_matrix(transformed_light_coords, inverse_matrix)

        return (
            coordinates_to_map[0] * mapping_matrix[0][0] +\
            coordinates_to_map[1] * mapping_matrix[1][0] +\
            coordinates_to_map[2] * mapping_matrix[2][0], 
            coordinates_to_map[0] * mapping_matrix[0][1] +\
            coordinates_to_map[1] * mapping_matrix[1][1] +\
            coordinates_to_map[2] * mapping_matrix[2][1]
        )

if __name__ == "__main__": 
    s = DaySix() 
    print(f"Part 1: {s.task_one()}")
    print(f"Part 2: {s.task_two()}")
    