from __future__ import annotations
import math
import re 
from solution_base import Solution 

# We are back with solutions running quickly :) 
# Part One and Part Two take ~1 MS and ~100 MS respectively

class DayFive(Solution): 
    def __init__(self) -> None: 
        super().__init__()
        self.buttons = []
        self.button_to_operation = {} 
        self.parse_puzzle_input()

    def map_button_to_operation(self, operation_match : re.Match, operation : str, button : str) -> None: 
        match operation: 
            case "+":
                self.button_to_operation[button] = {
                    "operation" : self.append, 
                    "operands" : (int(button[1:-1]),)
                }
            case "*":
                self.button_to_operation[button] = {
                    "operation" : self.multiply, 
                    "operands" : (int(button[operation_match.start() + 1:-1]),)
                } 
            case "/": 
                self.button_to_operation[button] = {
                    "operation" : self.divide, 
                    "operands" : (int(button[operation_match.start() + 1: -1]),)    
                } 
            case "->": 
                self.button_to_operation[button] = {
                    "operation" : self.replace, 
                    "operands" : (button[1:operation_match.start()], button[operation_match.end(): -1])
                }    
            case "oct": 
                self.button_to_operation[button] = {
                    "operation" : self.get_octal_value, 
                    "operands" : ()
                }    
            case "bksp" : 
                self.button_to_operation[button] = {
                    "operation" : self.remove_right_most_digit, 
                    "operands" : ()
                }   
            case _: pass  

    def parse_puzzle_input(self) -> dict: 
        for button in self.get_puzzle_input()[0].split():  
            self.buttons.append(button)
            operation_match = re.search(r"\*|/|->|oct|bksp", button)
            if operation_match is None: self.map_button_to_operation(None, "+", button)
            else: self.map_button_to_operation(operation_match, operation_match.group(), button)
         
    def append(self, displayed_value : int, operand : int) -> str: 
        return (displayed_value * 10) + operand

    def multiply(self, displayed_value : int, operand : int) -> str:
        if displayed_value == 0: return displayed_value
        return displayed_value * operand

    def divide(self, displayed_value : int, operand : int) -> str: 
        if operand == 0: raise ZeroDivisionError("Unable to divide by zero :(")
        return displayed_value // operand

    def replace(self, displayed_value : int, a: str, b : str) -> str:
        if displayed_value == 0 and a == "0": return int(b)
        return int(str(displayed_value).replace(a, b))

    def get_octal_value(self, displayed_value : int) -> str: 
        return int(oct(displayed_value)[2:])

    def remove_right_most_digit(self, displayed_value : int) -> str: 
        return displayed_value // 10 

    def get_number_digits(self, n : int) -> int: 
        if n == 0: return 1 
        return math.floor(math.log10(n)) + 1

    def task_one(self) -> int: 
        root = (0, 0)
        node_queue = [root]
        nodes = set(node_queue)
        
        while(node_queue): 
            (node_value, node_level) = node_queue.pop()  

            for button in self.buttons: 
                operation = self.button_to_operation[button]["operation"]
                operands = self.button_to_operation[button]["operands"]

                new_displayed_value = operation(node_value, *operands)
                new_node = new_displayed_value, node_level + 1
                
                if node_level + 1 < 3: 
                    node_queue.append(new_node) 

                if new_node not in nodes:
                    nodes.add(new_node)

        total = 0
        for (node_value, node_level) in nodes: 
            if node_level == 3: total += node_value
        return total

    def task_two(self) -> int:
        distinct_numbers = set()
        root = (0, 0)
        
        node_queue = [root]
        nodes = set(node_queue)
        
        while(node_queue): 
            (node_value, node_level) = node_queue.pop() 
            for button in self.buttons: 
                operation = self.button_to_operation[button]["operation"]
                operands = self.button_to_operation[button]["operands"]

                new_displayed_value = operation(node_value, *operands)
       
                if self.get_number_digits(new_displayed_value) <= 4 and new_displayed_value not in distinct_numbers: 
                    node_queue.append((new_displayed_value, node_value + 1)) 
                    distinct_numbers.add(new_displayed_value)
        return sum(distinct_numbers)
        
if __name__ == "__main__": 
    s = DayFive() 
    print(f"Part 1: {s.task_one()}")
    print(f"Part 2: {s.task_two()}") 
    print(s.get_execution_times())
    