from solution_base import Solution 

# We have officially crossed into solutions taking minutes to run
# Part two takes ~2 minutes to run.

class DayFour(Solution): 
    def __init__(self) -> None: 
        super().__init__()
        self.puzzle_input = self.get_puzzle_input()

    def get_shortest_sequence_size(self, barcode: str) -> int:
        if len(barcode) == 0: return 0
        sequence_length = 1
        for i in range(1, len(barcode)):
            sequence = ["?"] * sequence_length
            j, sequence_broken = 0, False 
            while(j < len(barcode) and not sequence_broken):
                sequence_index = j % sequence_length
                if sequence[sequence_index] == "?": sequence[sequence_index] = barcode[j]
                elif barcode[j] != "?" and barcode[j] != sequence[sequence_index]: 
                    sequence_length += 1
                    sequence_broken = True
                j += 1
        return sequence_length

    def task_one(self) -> int: 
        total = 0
        for barcode in self.puzzle_input:
            total += self.get_shortest_sequence_size(barcode)
        return total
    
    def task_two(self) -> int: 
        combined_barcode = ""
        for barcode in self.puzzle_input: 
            combined_barcode += barcode 
        return self.get_shortest_sequence_size(combined_barcode)
        
if __name__ == "__main__": 
    s = DayFour() 
    print(f"Part 1: {s.task_one()}")
    print(f"Part 2: {s.task_two()}")
   