import pandas as pd
import matplotlib.pyplot as plt

# 1. Đọc dữ liệu từ file của bạn
try:
    df = pd.read_csv('frontal_walk.csv')
except FileNotFoundError:
    print("Lỗi: Không tìm thấy file 'frontal_walk.csv'.")
    exit()

# 2. Khởi tạo khung hình gồm 4 biểu đồ (2 hàng x 2 cột)
fig, axes = plt.subplots(2, 2, figsize=(14, 10))
axes = axes.flatten() # Trải phẳng để dễ dùng vòng lặp

# Danh sách 4 chân trong dữ liệu của bạn
legs = ['FL', 'FR', 'RL', 'RR']
leg_titles = {
    'FL': 'Front Left ', 
    'FR': 'Front Right ', 
    'RL': 'Rear Left ', 
    'RR': 'Rear Right '
}

# 3. Vòng lặp để vẽ đồ thị cho từng chân
for i, leg in enumerate(legs):
    leg_data = df[df['leg'] == leg]
    
    # Vẽ quỹ đạo lý tưởng (Desired Path) - Đường nét đứt màu đỏ
    axes[i].plot(leg_data['desired_x'], leg_data['desired_z'], 
                 label='Desired Path', linestyle='--', color='red', linewidth=2)
    
    # Vẽ quỹ đạo thực tế (Actual Path) - Đường nét liền màu xanh
    axes[i].plot(leg_data['actual_x'], leg_data['actual_z'], 
                 label='Actual Path', linestyle='-', color='blue', alpha=0.7)
    
    # Cấu hình giao diện cho từng ô
    axes[i].set_title(leg_titles[leg], fontsize=12, fontweight='bold')
    axes[i].set_xlabel('Vị trí X (m)', fontsize=10)
    axes[i].set_ylabel('Vị trí Z (m)', fontsize=10)
    axes[i].grid(True, linestyle='--', alpha=0.5)
    axes[i].legend(loc='lower right')
    
    # Cố định tỷ lệ trục X và Y để đường cong không bị bóp méo
    axes[i].set_aspect('equal', adjustable='datalim')
    
    # Đặt giới hạn trục giống nhau cho cả 4 ô để dễ so sánh
    axes[i].set_xlim([-0.07, 0.05])
    axes[i].set_ylim([-0.36, -0.26])

# 4. Tiêu đề tổng và hiển thị
plt.suptitle('Bezier Foot Trajectory: Desired Z vs. Desired X', fontsize=16, fontweight='bold')
plt.tight_layout()
plt.subplots_adjust(top=0.92) # Dịch xuống một chút để không đè vào Suptitle

plt.show()