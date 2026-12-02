import math
from solution_base import Solution 

class DayOne(Solution): 
    def __init__(self) -> None: 
        super().__init__()
        self.num_ids_to_check = 3

    def search_container_ids(self, sort_ascending:bool=False) -> int:
        puzzle_input = [int(container_id) for container_id in self.get_puzzle_input()]
        
        container_id_to_total = {}
        for container_id in puzzle_input: 
            if container_id not in container_id_to_total: 
                container_id_to_total[container_id] = 1 
            else: container_id_to_total[container_id] += 1

        sorted_container_ids = [ 
            k for k, _ in sorted(container_id_to_total.items(), 
                                 key=lambda kv: kv[1], 
                                 reverse=not sort_ascending)
            ]
        return math.prod(sorted_container_ids[0:self.num_ids_to_check])

    def task_one(self) -> int: 
        return self.search_container_ids(sort_ascending=False)

    def task_two(self) -> int:
        return self.search_container_ids(sort_ascending=True)
        
if __name__ == "__main__": 
    s = DayOne() 
    print(f"Part 1: {s.task_one()}")
    print(f"Part 2: {s.task_two()}")
