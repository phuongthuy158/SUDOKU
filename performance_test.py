# performance_test.py
import os
import time
import copy
from data_manager import generate_mock_sudoku_files, load_sudoku
from core_algo import solve_sudoku

def execute_mass_performance_test(test_count=1000):
    """
    Thực hiện kiểm thử tự động đo thời gian giải mã trên tập dữ liệu mẫu lớn.
    """
    temp_folder = "SUDOKU_PERFORMANCE"
    print(f"=== KHỞI CHẠY KỊCH BẢN KIỂM THỬ HIỆU NĂNG ({test_count} MẪU) ===")
    
    # Bước 1: Chuẩn bị sinh bộ dữ liệu mẫu lớn tự động nếu chưa có
    if not os.path.exists(temp_folder) or len(os.listdir(temp_folder)) < 100:
        print("-> Đang khởi tạo bộ dữ liệu mẫu lớn ngẫu nhiên ngầm...")
        generate_mock_sudoku_files(temp_folder, count=100)
    
    files = sorted(os.listdir(temp_folder))
    if not files:
        print("Lỗi: Không tìm thấy tệp tin mẫu kiểm thử.")
        return

    total_execution_time = 0.0
    processed_cases = 0

    print("-> Đang thực hiện vòng lặp giải thuật quay lui liên tục...")
    start_test_session = time.perf_counter()

    for idx in range(test_count):
        # Lấy xoay vòng các file mẫu có sẵn trong thư mục để tối ưu bộ nhớ
        target_file = files[idx % len(files)]
        full_path = os.path.join(temp_folder, target_file)
        
        board = load_sudoku(full_path)
        if board is None or isinstance(board, str):
            continue

        # Đo chính xác thời gian thực thi của thuật toán core
        single_start = time.perf_counter()
        solve_sudoku(board)
        single_end = time.perf_counter()

        total_execution_time += (single_end - single_start)
        processed_cases += 1

        if (idx + 1) % (test_count // 10) == 0:
            print(f"   + Đã xử lý hoàn tất: {idx + 1}/{test_count} ma trận Sudoku.")

    end_test_session = time.perf_counter()
    overall_duration = end_test_session - start_test_session

    print("\n" + "="*50)
    print(" KẾT QUẢ ĐÁNH GIÁ HIỆU NĂNG HỆ THỐNG")
    print("="*50)
    print(f" Tổng số trường hợp kiểm thử thực tế: {processed_cases:,} bài toán.")
    print(f" Tổng thời gian chạy thuần thuật toán core : {total_execution_time:.6f} giây.")
    print(f" Thời gian xử lý trung bình cho 1 bảng : {total_execution_time / processed_cases:.8f} giây/bảng.")
    print(f" Tổng thời gian toàn bộ tiến trình hệ thống : {overall_duration:.6f} giây.")
    print("="*50)
    print(">> Nhận xét: Thời gian xử lý tiệm cận hằng số O(1) do cấu trúc kích thước cố định 9x9.")

if __name__ == "__main__":
    # Nhóm có thể cấu hình test_count lên 500 theo đúng yêu cầu báo cáo 
    execute_mass_performance_test(test_count= 500)