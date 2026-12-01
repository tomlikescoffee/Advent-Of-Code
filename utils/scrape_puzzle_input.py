import json 
import os
import socket 
import ssl 
from argparse import ArgumentParser
from datetime import datetime, timedelta
from pathlib import Path


class PuzzleInputScraper(): 
    request_config_path = Path(__file__).parent.parent / "data" / "request_config.json"
    date_format = "%Y-%m-%y %H:%M:%S" 
    
    rate_limit_path = Path(__file__).home() / "rate_limit_path.txt"
    request_limit_mins = 15
    buf_len = 4096 

    first_aoc_year = 2015
    latest_aoc_year = datetime.now().year if datetime.now().month == 12 else datetime.now().year - 1 
    min_aoc_day = 1
    max_aoc_day = 25

    @staticmethod
    def is_rate_limit_exceeded() -> bool: 
        if not PuzzleInputScraper.rate_limit_path.exists(): return False
        
        with open(PuzzleInputScraper.rate_limit_path) as f: 
            logs = f.readlines() 
        
        last_run_time = datetime.strptime(logs[-1].split(" - ")[0], PuzzleInputScraper.date_format)
        if last_run_time >= datetime.now() - timedelta(minutes=PuzzleInputScraper.request_limit_mins): return False
        else:
            minutes_remaining = PuzzleInputScraper.request_limit_mins - ((datetime.now() - last_run_time).seconds / 60)
            print(f"ERROR: Request Limit exceeded. Please try again in {round(minutes_remaining, 2)} minutes.")
            return True

    @staticmethod
    def load_request_config_data(): 
        with open(PuzzleInputScraper.request_config_path) as f: 
            request_config_data = json.load(f)
        return (request_config_data["socket_data"], request_config_data["request_data"])

    @staticmethod
    def prepare_request(year : str, day : str) -> tuple[dict, bytes]: 
        socket_data, request_data = PuzzleInputScraper.load_request_config_data()  
        session_cookie = os.getenv("SESSION_COOKIE", "")
        if not session_cookie: 
            raise KeyError(f"Required evironment variable `SESSION_COOKIE` is missing or empty.") 
        else: request_data["headers"]["Cookie"] += session_cookie

        resource_path = f"/{year}/day/{day}/input"
        request = f"{request_data['method']} {resource_path} {request_data['protocol']}\r\n"
        
        for header, metadata in request_data["headers"].items(): 
            request += f"{header}: {metadata}\r\n"
        request += "\r\n" + request_data["body"]
        
        return (socket_data, request.encode("utf-8"))   

    @staticmethod
    def log_action(msg : str) -> None: 
        log_msg = f"{datetime.today().strftime(PuzzleInputScraper.date_format)} - {msg}\n"
        with open(PuzzleInputScraper.rate_limit_path, "a") as f:  
            f.write(log_msg)
    
    @staticmethod
    def handle_request(socket_data : dict, request : bytes) -> str:  
        print("SCRAPING-DATA: Attempting to scrape puzzle data from the AOC website. "
              f"Check the log file ({PuzzleInputScraper.rate_limit_path}) for more information.")
        PuzzleInputScraper.log_action(f"Attempting to connect to {socket_data["host_url"]} ...")

        context = ssl.create_default_context() 
        sock = socket.create_connection((socket_data["host_url"], socket_data["port"]), 
                                        timeout=socket_data["timeout"]) 
        ssl_sock = context.wrap_socket(sock, server_hostname=socket_data["host_url"]) 
        ssl_sock.sendall(request)

        PuzzleInputScraper.log_action(f"Sending request for puzzle input...")

        data = ""
        while data_chunk := ssl_sock.recv(PuzzleInputScraper.buf_len):
            data += data_chunk.decode("utf-8")

        ssl_sock.close() 
        sock.close() 

        PuzzleInputScraper.log_action(f"Response received from {socket_data["host_url"]}. Closing connection...")
        print("SCRAPE-COMPLETE: Puzzle input appears to have been successfully scraped from the AOC website.")

        return data

    @staticmethod
    def parse_request_data(request_data : str) -> str:  
        request_data = request_data.replace("\r\n", "\n")
        puzzle_data = request_data.split("\n\n", 1)[1]
        return puzzle_data.strip()

    @staticmethod
    def cache_puzzle_input(puzzle_input : str, year : str, day : str) -> None: 
        project_root = Path(__file__).parent.parent 
        year_puzzle_input_dir = project_root / year / "puzzle_inputs" 
        if not year_puzzle_input_dir.exists(): text_file_path = project_root / f"day_{day}.txt" 
        else: text_file_path = year_puzzle_input_dir / f"day_{day}.txt" 

        with open(text_file_path, "w") as f: 
            f.write(puzzle_input)

        print(f"SAVED: Scraped puzzle input saved to `{text_file_path}`.")
    
    @staticmethod
    def scrape_puzzle_input(year:int=None, day:int=None) -> None:  
        if year is None: year = PuzzleInputScraper.latest_aoc_year
        if day is None: day = int(datetime.today().strftime("%d"))   

        if not (PuzzleInputScraper.first_aoc_year <= year <= PuzzleInputScraper.latest_aoc_year):
            print(f"ERROR: {year} is an invalid year for Advent Of Code.\n"
                  f"Valid years are between {PuzzleInputScraper.first_aoc_year} and {PuzzleInputScraper.latest_aoc_year}.")
            return 
        
        if day < PuzzleInputScraper.min_aoc_day: 
            print("SKIPPING: No puzzle as date preceeds the 1st")
            return
        if day > PuzzleInputScraper.max_aoc_day: 
            print("ERROR: No puzzle as date exceeds the 25th.")
            return 

        if PuzzleInputScraper.is_rate_limit_exceeded(): 
            print(f"RATE-LIMIT: Last request to AOC server was less than {PuzzleInputScraper.request_limit_mins} minutes ago. " 
                  "Please do not hammer the AOC servers and try again later.")
            return
        
        socket_data, request = PuzzleInputScraper.prepare_request(str(year), str(day))
        data = PuzzleInputScraper.handle_request(socket_data, request)  
        puzzle_input = PuzzleInputScraper.parse_request_data(data)
        PuzzleInputScraper.cache_puzzle_input(puzzle_input, str(year), str(day))

def main() -> None: 
    args_parser = ArgumentParser()
    args_parser.add_argument("-y", "--year", type=int, default=None, help=f"What year to scrape puzzle input for. "
                             f"Min: {PuzzleInputScraper.first_aoc_year} Max: {PuzzleInputScraper.latest_aoc_year}")
    args_parser.add_argument("-d", "--day", type=int, default=None, help=f"What day to scrape puzzle input for. "
                             f"Min: {PuzzleInputScraper.min_aoc_day} Max: {PuzzleInputScraper.max_aoc_day}")
    args = args_parser.parse_args()


if __name__ == "__main__": main()