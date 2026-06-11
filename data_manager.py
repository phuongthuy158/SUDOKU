# data_manager.py
import os
import random
import copy
from core_algo import validate_board

def load_sudoku(filename):
    """
    Đọc cấu trúc đề bài Sudoku từ file văn bản và bắt lỗi định dạng.
    """
    if not os.path.exists(filename):
        return None
        
    board = []
    with open(filename, "r", encoding="utf-8") as f:
        lines = [line.strip().split() for line in f if line.strip()]

    if len(lines) == 0:
        return "FILE ERROR"

    if len(lines) != 9 or any(len(r) != 9 for r in lines):
        return "SIZE ERROR"

    for row in lines:
        for x in row:
            if not x.lstrip("-").isdigit():
                return "CHAR ERROR"

    for row in lines:
        row = list(map(int, row))
        for num in row:
            if num < 0 or num > 9:
                return "NUMBER ERROR"
        board.append(row)

    logic_error = validate_board(board)
    if logic_error:
        return "LOGIC ERROR"

    return board

def save_sudoku(board, filename):
    """
    Lưu bảng kết quả Sudoku đã giải hoàn chỉnh ra file văn bản bên ngoài.
    """
    try:
        with open(filename, "w", encoding="utf-8") as f:
            for row in board:
                f.write(" ".join(map(str, row)) + "\n")
        return True
    except Exception:
        return False

def generate_mock_sudoku_files(folder_path, count=100):
    """
    Hàm bổ trợ: Tự động sinh hàng loạt file ma trận Sudoku hợp lệ (có thể giải được)
    để phục vụ bài toán kiểm thử hiệu năng trên tập dữ liệu lớn.
    """
    if not os.path.exists(folder_path):
        os.makedirs(folder_path)
        
    # Một khung ma trận mẫu chuẩn ban đầu
    base_board = [
        [5, 3, 0, 0, 7, 0, 0, 0, 0],
        [6, 0, 0, 1, 9, 5, 0, 0, 0],
        [0, 9, 8, 0, 0, 0, 0, 6, 0],
        [8, 0, 0, 0, 6, 0, 0, 0, 3],
        [4, 0, 0, 8, 0, 3, 0, 0, 1],
        [7, 0, 0, 0, 2, 0, 0, 0, 6],
        [0, 6, 0, 0, 0, 0, 2, 8, 0],
        [0, 0, 0, 4, 1, 9, 0, 0, 5],
        [0, 0, 0, 0, 8, 0, 0, 7, 9]
    ]
    
    for idx in range(1, count + 1):
        filename = os.path.join(folder_path, f"mock_{idx:03d}.txt")
        # Hoán vị ngẫu nhiên một số vị trí ô trống để tạo đề bài khác biệt
        current_board = copy.deepcopy(base_board)
        for _ in range(5):
            r1, r2 = random.randint(0, 8), random.randint(0, 8)
            c1, c2 = random.randint(0, 8), random.randint(0, 8)
            if current_board[r1][c1] != 0 and current_board[r2][c2] == 0:
                current_board[r2][c2] = current_board[r1][c1]
                current_board[r1][c1] = 0
                
        # Đảm bảo ma trận sinh ra không dính lỗi logic hệ thống
        if validate_board(current_board) is None:
            with open(filename, "w", encoding="utf-8") as f:
                for row in current_board:
                    f.write(" ".join(map(str, row)) + "\n")