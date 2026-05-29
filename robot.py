import pandas as pd
import matplotlib.pyplot as plt

# 1. Đọc dữ liệu
try:
    df = pd.read_csv('velocity_data1.csv')
    
    # 2. Cấu hình biểu đồ
    plt.figure(figsize=(12, 6))
    
    # Vẽ đường vận tốc
    plt.plot(df['Time(s)'], df['Velocity_m_s'], 
             color='#1f77b4', linewidth=2, label='Vận tốc (m/s)')

    # --- PHẦN ZOOM OUT TRỤC TUNG (Y) ---
    # Bạn thay đổi giá trị 2.0 thành số lớn hơn nếu muốn zoom out xa hơn nữa
    plt.ylim(-0.2, 2.0) 
    # -----------------------------------

    # 3. Thêm các thông tin tiêu đề và nhãn
    plt.title('Biểu đồ Vận tốc (Zoom Out trục tung)', fontsize=14)
    plt.xlabel('Thời gian (s)', fontsize=12)
    plt.ylabel('Vận tốc (m/s)', fontsize=12)
    
    # Thêm lưới và chú thích
    plt.grid(True, linestyle='--', alpha=0.6)
    plt.legend()

    # 4. Hiển thị đồ thị
    plt.tight_layout()
    plt.show()

except FileNotFoundError:
    print("Lỗi: Không tìm thấy file 'velocity_data1.csv'.")
except Exception as e:
    print(f"Có lỗi xảy ra: {e}")