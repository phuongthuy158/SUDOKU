# main_ui.py
import pygame as pg
import time
import os
import copy

# Import các hàm chức năng từ các Module phân rã khác độc lập
from core_algo import solve_sudoku, has_solution, validate_board
from data_manager import load_sudoku, save_sudoku

# KHỞI TẠO CÁC HẰNG SỐ CẤU HÌNH
pg.init()
WIDTH = 750
HEIGHT = 750
window = pg.display.set_mode((WIDTH, HEIGHT))
pg.display.set_caption("SUDOKU SOLVER")

# Kiểm tra file icon trước khi tải nhằm tránh lỗi vỡ luồng
if os.path.exists("iconsudoku.png"):
    ICON = pg.image.load("iconsudoku.png")
    pg.display.set_icon(ICON)

# Thiết lập hệ thống font chữ đồ họa
pg.font.init()
FONT_TITLE     = pg.font.SysFont("Times New Roman", 80, bold=True)
FONT_NAME      = pg.font.SysFont("Arial", 25, bold=True)
FONT_NUM       = pg.font.SysFont("Arial", 30)
FONT_TIME      = pg.font.SysFont("Arial", 22)
FONT_ERROR     = pg.font.SysFont("Arial", 28, bold=True)
FONT_MESSAGE   = pg.font.SysFont("Arial", 46, bold=True)
FONT_COMPLETE  = pg.font.SysFont("Arial", 80, bold=True)
FONT_TOTALTIME = pg.font.SysFont("Arial", 22)
FONT_INPUT       = pg.font.SysFont("Arial", 20)
FONT_INPUT_LABEL = pg.font.SysFont("Arial", 17, bold=True)
FONT_INPUT_ERROR = pg.font.SysFont("Arial", 12, bold=True)

# Khai báo bảng màu hiển thị bảng trạng thái
BACKGROUND  = (244, 240, 231)
BOARD_COLOR = (230, 216, 193)
LINE_COLOR  = (182, 169, 156)
NUM_COLOR   = (117, 108, 99)
EMPTY_COLOR = (210, 180, 140)

#Hệ thống các nút bấm
class Button:
    def __init__(self, x, y, image):
        self.image   = image
        self.rect    = self.image.get_rect(topleft=(x, y))
        self.clicked = False

    def draw(self, surface):
        surface.blit(self.image, self.rect)
        action = False
        if self.rect.collidepoint(pg.mouse.get_pos()):
            pressed = pg.mouse.get_pressed()[0]
            if pressed and not self.clicked:
                self.clicked = True
                action = True
            elif not pressed:
                self.clicked = False
        return action

def load_button(path, size):
    if os.path.exists(path):
        img = pg.image.load(path)
        return pg.transform.scale(img, size)
    else:
        # Tạo ảnh giả lập bề mặt nếu thiếu file nút vật lý bên ngoài thư mục
        surf = pg.Surface(size)
        surf.fill((100, 100, 100))
        return surf

# Khởi tạo danh sách các nút bấm chức năng
start_button      = Button(200, 580, load_button("start_button.png",      (70, 70)))
next_button       = Button(380, 580, load_button("next_button.png",       (70, 70)))
time_button       = Button(570, 200, load_button("time_button.png",       (60, 60)))
totaltime_button  = Button(570, 300, load_button("totaltime_button.png",  (60, 60)))
exit_button       = Button(290, 580, load_button("exit_button.png",       (70, 70)))
next2_button      = Button(380, 580, load_button("next2_button.png",      (70, 70)))


# Thiết lập ô nhập đề bài
INPUT_BOX_RECT = pg.Rect(570, 420, 150, 32)
inp = {"text": "", "active": False, "error": ""}
pg.key.stop_text_input()

def draw_input_box():
    label = FONT_INPUT_LABEL.render("SUDOKU FILE NUMBER", True, (80, 70, 60))
    window.blit(label, (565, 400))

    if inp["error"]:
        border_col, bg_col = (200, 30, 30), (255, 230, 230)
    elif inp["active"]:
        border_col, bg_col = (80, 130, 200), (255, 255, 255)
    else:
        border_col, bg_col = (150, 135, 120), (200, 188, 170)

    pg.draw.rect(window, bg_col,    INPUT_BOX_RECT, border_radius=5)
    pg.draw.rect(window, border_col, INPUT_BOX_RECT, width=2, border_radius=5)

    txt_surf = FONT_INPUT.render(inp["text"], True, (30, 30, 30))
    window.set_clip(INPUT_BOX_RECT.inflate(-6, -4))
    window.blit(txt_surf, (INPUT_BOX_RECT.x + 5, INPUT_BOX_RECT.y + 6))
    window.set_clip(None)

    if inp["active"] and (pg.time.get_ticks() // 500) % 2 == 0:
        cx = min(INPUT_BOX_RECT.x + 5 + txt_surf.get_width(), INPUT_BOX_RECT.right - 4)
        pg.draw.line(window, (30, 30, 30),
                     (cx, INPUT_BOX_RECT.y + 4),
                     (cx, INPUT_BOX_RECT.bottom - 4), 2)

    if inp["error"]:
        err_surf = FONT_INPUT_ERROR.render(inp["error"], True, (200, 30, 30))
        err_bg   = pg.Surface((err_surf.get_width() + 8, err_surf.get_height() + 4), pg.SRCALPHA)
        err_bg.fill((255, 200, 200, 220))
        window.blit(err_bg,   (563, INPUT_BOX_RECT.bottom + 3))
        window.blit(err_surf, (567, INPUT_BOX_RECT.bottom + 5))

def handle_input_submit():
    global board, board_original, solved, error_message, current_index, all_solved, loaded_from_input
    code = inp["text"].strip()
    if not code:
        inp["error"] = "PLEASE ENTER THE NUMBER!"
        return

    matched = next((f for f in sudoku_files if os.path.splitext(f)[0] == code), None)
    if matched is None:
        inp["error"] = "INVALID SUDOKU FILE NUMBER!"
        return

    raw = load_sudoku(os.path.join(sudoku_folder, matched))
    if isinstance(raw, str):
        error_message = raw
        return
    elif raw is None:
        return

    board_original   = raw
    board            = copy.deepcopy(raw)
    current_index    = sudoku_files.index(matched)
    solved           = False
    all_solved       = False
    loaded_from_input = True
    inp["error"] = ""
    inp["text"]  = ""

def load_index(idx):
    """
    Load sudoku tại vị trí idx trong sudoku_files.
    Trả về (board_original, board, error_message).
    """
    path = os.path.join(sudoku_folder, sudoku_files[idx])
    res  = load_sudoku(path)
    if isinstance(res, str):
        return None, None, res
    return res, copy.deepcopy(res), ""

# Thiết lập các hàm vẽ giao diện
def draw_background():
    window.fill(BACKGROUND)

def draw_title(window):
    text = FONT_TITLE.render("SUDOKU", True, (0, 0, 0))
    window.blit(text, (155, 25))
    text = FONT_NAME.render("SUDOKU", True, (0, 0, 0))
    window.blit(text, (580, 150))

def draw_sudoku_name(window, filename):
    name = os.path.basename(filename).replace(".txt", "")
    text = FONT_NAME.render(f"{name}", True, (0, 0, 0))
    window.blit(text, (680, 150))

def draw_board_lines(window):
    for i in range(10):
        w = 3 if i % 3 == 0 else 1
        pg.draw.line(window, LINE_COLOR, (100 + 50 * i, 120), (50 * i + 100, 570), w)
        pg.draw.line(window, LINE_COLOR, (100, 120 + 50 * i), (550, 50 * i + 120), w)

def draw_board_background():
    rect = pg.Rect(100, 120, 450, 450)
    pg.draw.rect(window, BOARD_COLOR, rect)

def fill_board(window, font, board, finish=False):
    for i in range(len(board)):
        for j in range(len(board[i])):
            if board[i][j] == 0:
                continue
            pg.draw.rect(window, EMPTY_COLOR, (100 + j * 50, 120 + i * 50, 50, 50))
            text      = FONT_NUM.render(str(board[i][j]), True, NUM_COLOR)
            text_rect = text.get_rect(center=(100 + j * 50 + 25, 120 + i * 50 + 25))
            window.blit(text, text_rect)

def draw_error_message(msg):
    """Vẽ overlay lỗi. Trả về (exit_clicked, next2_clicked)."""
    overlay = pg.Surface((WIDTH, HEIGHT), pg.SRCALPHA)
    overlay.fill((0, 0, 0, 160))
    window.blit(overlay, (0, 0))

    pg.draw.rect(window, (200, 30, 30),  (95, 250, 560, 220), border_radius=16)
    pg.draw.rect(window, (255, 80, 80),  (95, 250, 560, 220), width=3, border_radius=16)

    label = FONT_ERROR.render("! ERROR", True, (255, 200, 200))
    window.blit(label, label.get_rect(center=(375, 290)))

    text = FONT_MESSAGE.render(msg, True, (255, 255, 255))
    window.blit(text, text.get_rect(center=(375, 350)))

    exit_button.rect.center  = (300, 430)
    next2_button.rect.center = (450, 430)

    return exit_button.draw(window), next2_button.draw(window)

def draw_done(total):
    """Vẽ màn hình hoàn thành. Trả về True nếu nhấn EXIT."""
    overlay = pg.Surface((WIDTH, HEIGHT), pg.SRCALPHA)
    overlay.fill((0, 0, 0, 170))
    window.blit(overlay, (0, 0))

    pg.draw.rect(window, (34, 139, 34),   (85, 275, 580, 200), border_radius=18)
    pg.draw.rect(window, (100, 220, 100), (85, 275, 580, 200), width=3, border_radius=18)

    title = FONT_COMPLETE.render("COMPLETED!", True, (180, 255, 180))
    window.blit(title, title.get_rect(center=(375, 362)))

    total_msg = FONT_TOTALTIME.render(f"TOTAL TIME: {total:.4f}s", True, (200, 255, 200))
    window.blit(total_msg, total_msg.get_rect(center=(375, 440)))

    exit_button.rect.center = (375, 530)
    return exit_button.draw(window)

# Kiểm tra thư mục
sudoku_folder = "SUDOKU"
if not os.path.exists(sudoku_folder):
    os.makedirs(sudoku_folder)

sudoku_files = sorted(
    [f for f in os.listdir(sudoku_folder) if os.path.splitext(f)[1]], key=lambda x: int(os.path.splitext(x)[0]))
# Trạng thái 
solved           = False
solve_time       = 0.0
total_time       = 0.0
all_solved       = False
board            = None
board_original   = None
current_index    = 0
loaded_from_input = False
error_message    = ""

# Load đề đầu tiên
if sudoku_files:
    board_original, board, error_message = load_index(0)
else:
    error_message  = "FILE NOT EXIST"
    board          = [[0] * 9 for _ in range(9)]
    board_original = [[0] * 9 for _ in range(9)]

# VÒNG LẶP CHÍNH
running = True
while running:

    # ── Xử lý sự kiện ──────────────────────────
    for event in pg.event.get():
        if event.type == pg.QUIT:
            running = False

        elif event.type == pg.MOUSEBUTTONDOWN and event.button == 1:
            was_active  = inp["active"]
            inp["active"] = INPUT_BOX_RECT.collidepoint(event.pos)
            if inp["active"] and not was_active:
                inp["error"] = ""
                pg.key.start_text_input()
            elif not inp["active"] and was_active:
                pg.key.stop_text_input()

        elif event.type == pg.TEXTINPUT and inp["active"]:
            if len(inp["text"]) < 50:
                inp["text"] += event.text
                inp["error"] = ""

        elif event.type == pg.KEYDOWN and inp["active"]:
            if event.key == pg.K_BACKSPACE:
                inp["text"] = inp["text"][:-1]
                inp["error"] = ""
            elif event.key in (pg.K_RETURN, pg.K_KP_ENTER):
                handle_input_submit()

    # ── Vẽ nền và bảng ─────────────────────────
    draw_background()
    draw_title(window)

    if sudoku_files and not all_solved:
        draw_sudoku_name(window, sudoku_files[current_index])

    draw_board_background()

    if board is not None:
        fill_board(window, FONT_NUM, board, finish=solved)

    draw_board_lines(window)
    draw_input_box()

    # ── Nút START ──────────────────────────────
    # Chỉ xử lý khi không có overlay lỗi
    if not error_message and not all_solved:
        if start_button.draw(window):
            if not solved and board is not None:
                board = copy.deepcopy(board_original)
                start_time = time.perf_counter()

                if not has_solution(board):
                    error_message = "NO SOLUTION"
                else:
                    solve_sudoku(board)
                    solve_time  = time.perf_counter() - start_time
                    total_time += solve_time
                    solved      = True

                    # Ghi file lời giải tự động
                    output_folder = "SUDOKU_SOLVED"
                    if not os.path.exists(output_folder):
                        os.makedirs(output_folder)
                    if sudoku_files:
                        output_name = os.path.join(
                            output_folder,
                            f"SOLVED_SUDOKU_{sudoku_files[current_index]}"
                        )
                        save_sudoku(board, output_name)

    # ── Nút NEXT (chính) ───────────────────────
    # Chỉ xử lý khi không có overlay lỗi
    if not error_message and not all_solved:
        if next_button.draw(window):
            loaded_from_input = False
            current_index    += 1

            if current_index >= len(sudoku_files):
                all_solved    = True
                error_message = ""
            else:
                board_original, board, error_message = load_index(current_index)
                solved = False

    # ── Hiển thị thời gian ─────────────────────
    time_button.draw(window)
    window.blit(
        FONT_TIME.render(f"{solve_time:.6f}s", True, (0, 0, 0)),(635, 221))

    totaltime_button.draw(window)
    window.blit(
        FONT_TIME.render(f"{total_time:.6f}s", True, (0, 0, 0)),(635, 321))

    # ── Overlay lỗi ────────────────────────────
    if error_message:
        exit_clicked, next2_clicked = draw_error_message(error_message)

        if exit_clicked:
            running = False

        elif next2_clicked:
            error_message     = ""
            loaded_from_input = False
            current_index    += 1

            if current_index >= len(sudoku_files):
                all_solved = True
            else:
                board_original, board, error_message = load_index(current_index)
                solved = False

    # ── Màn hình hoàn thành ────────────────────
    elif all_solved:
        if draw_done(total_time):
            running = False

    pg.display.update()

pg.quit()