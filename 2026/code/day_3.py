from solution_base import Solution 


# NOTE: The most significant time saver is the various grid[i][j] == "#" expressions. 
#       These simply prevent redundant iterations by not exploring "empty" grid positions that don't make a valid square. 

# NOTE: Another time saver is the result of lazy evaluation.
#       Lazy evaluation means when evaluating a conditional e.g x AND Y
#       If expression x evaluates to false, then expression y is never evaluated (as there would be no point).
#       Consider the conditional -> grid[i][j] == "#" AND self.is_square([(x, y), (x, y), (x, y), (x, y)]).
#       Whenever grid[i][j] == "#" evaluates to False, the function self.is_square() is not called.
#       When, self.is_square() is not called, the array [(x, y), (x, y), (x, y), (x, y)] is never constructed. 
#       Creating this array incurs some overhead but lazy evaluation avoids this overhead when grid[i][j] == "#" is False.
#       This saves a significant amount of time compared to creating the array on every iteration. 

# NOTE: Due to these time savers Parts One and Two take ~15ms and ~1 second to finish respectively.
#       Removing these time savers results in Part One take a few seconds to finish. 
#       For Part Two it is unclear how long it would take to finish, possibly taking minutes to complete.   

class DayThree(Solution): 
    def __init__(self) -> None: 
        super().__init__()
        self.puzzle_input = self.get_puzzle_input()

    def is_square(self, points : list) -> bool:
        if len(points) != 4: return False
        
        num_rows = len(self.puzzle_input)
        num_cols = len(self.puzzle_input[0])

        for (x, y) in points: 
            if not (0 <= x < num_cols): return False
            if not (0 <= y < num_rows): return False

        for (x, y) in points: 
            if self.puzzle_input[y][x] != "#": return False

        return True

    def task_one(self) -> int: 
        num_squares = 0
        for i, row in enumerate(self.puzzle_input): 
            for j, char in enumerate(row):
                if char == "#": 
                    for k in range(j + 1, len(row)):                  
                        if(
                            self.puzzle_input[i][k] == "#" and 
                            self.is_square([(j, i), (k, i), (j, i + (k - j)), (k, i + (k - j))])
                        ): num_squares += 1
        return num_squares
    
    def task_two(self) -> int: 
        num_cols = len(self.puzzle_input[0])
        num_squares = 0
        for i, row in enumerate(self.puzzle_input): 
            for j, char in enumerate(row): 
                if char == "#":
                    for k in range(0, num_cols - i):
                        for x in range(j + 1, num_cols): 
                            if(
                                self.puzzle_input[i + k][x] == "#" and 
                                self.is_square([(j, i), (x, i + k), (j - k, i + x - j), (x - k, i + k + x - j)])
                            ): num_squares += 1
        return num_squares
        
if __name__ == "__main__": 
    s = DayThree() 
    print(f"Part 1: {s.task_one()}")
    print(f"Part 2: {s.task_two()}")
    