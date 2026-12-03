from solution_base import Solution 


class DayTwo(Solution): 
    def __init__(self) -> None: 
        super().__init__() 
        self.starting_colour = "r"
        self.colour_array = ["r", "o", "y", "g", "b", "v"]
        self.colour_to_position = {colour : i for i, colour in enumerate(self.colour_array)} 
        self.puzzle_input = self.get_puzzle_input()[0]

    def calculate_distance_walked(self, colour_instructions : list) -> int:
        current_colour = self.starting_colour
        distance_walked = 0

        for colour_instuction in colour_instructions:             
            if self.colour_to_position[colour_instuction] > self.colour_to_position[current_colour]:
                distance_walked += self.colour_to_position[colour_instuction] - self.colour_to_position[current_colour] 
            elif self.colour_to_position[colour_instuction] < self.colour_to_position[current_colour]:
                distance_walked += len(self.colour_to_position) - \
                    (self.colour_to_position[current_colour] - self.colour_to_position[colour_instuction])
            elif current_colour == colour_instuction: 
                distance_walked += len(self.colour_to_position) 
            current_colour = colour_instuction
        
        return distance_walked

    def task_one(self) -> int: 
        return self.calculate_distance_walked(self.puzzle_input)
    
    def task_two(self) -> int:
        colour_to_frequency = {colour : 0 for colour in self.colour_array}
        current_colour, rearranged_sequence = "r", ""        
        colour_instructions = self.puzzle_input

        for colour_instruction in colour_instructions: 
            colour_to_frequency[colour_instruction] += 1 

        for colour_instruction in colour_instructions: 
            colour_index = self.colour_to_position[current_colour]
            i, next_colour_found = 0, False 
            # NOTE: Can calculate distance walked here rather than creating a rearranged sequence
            while(i < len(self.colour_array) and not next_colour_found):
                colour_to_check = self.colour_array[(colour_index - i) % len(self.colour_array)]
                if colour_to_frequency[colour_to_check]: 
                    colour_to_frequency[colour_to_check] -= 1 
                    rearranged_sequence += colour_to_check 
                    next_colour_found = True
                i += 1

        return self.calculate_distance_walked(rearranged_sequence)
            
if __name__ == "__main__": 
    s = DayTwo() 
    print(f"Part 1: {s.task_one()}")
    print(f"Part 2: {s.task_two()}")
