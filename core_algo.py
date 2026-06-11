# core_algo.py
import copy

def is_valid_number(board, row, col, num):
    """
    Kiểm tra xem việc điền một số vào tọa độ (row, col) có hợp lệ hay không[cite: 155].
    """
    # Kiểm tra hàng và cột [cite: 155-156]
    for i in range(9):
        if board[row][i] == num and i != col:
            return False
        if board[i][col] == num and i != row:
            return False

    # Kiểm tra khối miền vuông 3x3 [cite: 156-157]
    start_row = (row // 3) * 3
    start_col = (col // 3) * 3
    for r in range(start_row, start_row + 3):
        for c in range(start_col, start_col + 3):
            if board[r][c] == num and (r, c) != (row, col):
                return False

    return True

def validate_board(board):
    """
    Kiểm tra tính hợp lý ban đầu của đề bài (không trùng lặp số sẵn có)[cite: 157].
    Trả về chuỗi thông báo lỗi nếu vi phạm, ngược lại trả về None [cite: 158-161].
    """
    for i in range(9):
        row_seen = set()
        col_seen = set()
        for j in range(9):
            value_row = board[i][j]
            value_col = board[j][i]
            if value_row != 0:
                if value_row in row_seen:
                    return "LOGIC ERROR"
                row_seen.add(value_row)
            if value_col != 0:
                if value_col in col_seen:
                    return "LOGIC ERROR"
                col_seen.add(value_col)

    for block_row in range(0, 9, 3):
        for block_col in range(0, 9, 3):
            block_seen = set()
            for r in range(block_row, block_row + 3):
                for c in range(block_col, block_col + 3):
                    value = board[r][c]
                    if value != 0:
                        if value in block_seen:
                            return "LOGIC ERROR"
                        block_seen.add(value)
    return None

def find_empty_cell(board):
    """
    Tìm ô trống đầu tiên (có giá trị bằng 0) trên bảng[cite: 161].
    """
    for i in range(9):
        for j in range(9):
            if board[i][j] == 0:
                return i, j
    return None

def solve_sudoku(board):
    """
    Giải Sudoku bằng thuật toán quay lui (Backtracking) [cite: 161-162, 180].
    """
    empty = find_empty_cell(board)
    if empty is None:
        return True

    row, col = empty
    for num in range(1, 10):
        if is_valid_number(board, row, col, num):
            board[row][col] = num
            if solve_sudoku(board):
                return True
            board[row][col] = 0  # Quay lui trạng thái cũ [cite: 162]

    return False

def has_solution(board):
    """
    Kiểm tra xem bảng Sudoku hiện tại có tồn tại lời giải hay không [cite: 162-163].
    """
    if board is None:
        return False
    trial_board = copy.deepcopy(board)
    return solve_sudoku(trial_board)