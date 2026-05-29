import numpy as np
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D

def bezier_curve(A, P_corner, B, num_points):
    """Mô phỏng hàm Bezier bậc 2 từ controller"""
    curve = []
    for t in np.linspace(0, 1, num_points):
        point = ((1 - t)**2) * A + (2 * (1 - t) * t) * P_corner + (t**2) * B
        curve.append(point)
    return np.array(curve)

def generate_plot_path(P1, P2, P3, P4, radius):
    """Mô phỏng quy hoạch quỹ đạo Fillet"""
    P1, P2, P3, P4 = np.array(P1), np.array(P2), np.array(P3), np.array(P4)
    
    # Tính các điểm tiếp giáp A, B cho 2 góc bo
    v1, v2, v3 = P2 - P1, P3 - P2, P4 - P3
    A1 = P2 - (v1 / np.linalg.norm(v1)) * radius
    B1 = P2 + (v2 / np.linalg.norm(v2)) * radius
    A2 = P3 - (v2 / np.linalg.norm(v2)) * radius
    B2 = P3 + (v3 / np.linalg.norm(v3)) * radius

    # Tạo các đoạn thẳng và đường cong
    path = []
    path.extend(np.linspace(P1, A1, 20))           # Đoạn P1 -> A1
    path.extend(bezier_curve(A1, P2, B1, 35))      # Bo góc tại P2
    path.extend(np.linspace(B1, A2, 20))           # Đoạn B1 -> A2
    path.extend(bezier_curve(A2, P3, B2, 35))      # Bo góc tại P3
    path.extend(np.linspace(B2, P4, 20))           # Đoạn B2 -> P4
    
    return np.array(path), (P1, P2, P3, P4)

# --- THIẾT LẬP THÔNG SỐ (Lấy từ code 3D của bạn) ---
P1, P2 = [0.3, 0.3, 0.2], [0.5, 0.3, 0.4]
P3, P4 = [0.5, -0.3, 0.4], [0.3, -0.3, 0.2]
R = 0.08  # Bán kính bo góc

full_path, points = generate_plot_path(P1, P2, P3, P4, R)

# --- VẼ ĐỒ THỊ 3D ---
fig = plt.figure(figsize=(10, 8))
ax = fig.add_subplot(111, projection='3d')

# Vẽ quỹ đạo Fillet
ax.plot(full_path[:, 0], full_path[:, 1], full_path[:, 2], 'b-', linewidth=2, label='Quỹ đạo Fillet 3D')

# Vẽ các điểm Waypoints gốc để đối chiếu
pts = np.array(points)
ax.scatter(pts[:, 0], pts[:, 1], pts[:, 2], color='red', s=50, label='Waypoints (P1-P4)')

# Chú thích tên điểm
for i, txt in enumerate(['P1', 'P2', 'P3', 'P4']):
    ax.text(pts[i,0], pts[i,1], pts[i,2], txt, size=12, color='darkred')

# Thiết lập trục
ax.set_xlabel('Trục X (m)')
ax.set_ylabel('Trục Y (m)')
ax.set_zlabel('Trục Z (m)')
ax.set_title('Mô phỏng Quỹ đạo Đường đi 3D cho UR5e')
ax.legend()

# Cân bằng tỉ lệ hiển thị
max_dim = np.max(full_path, axis=0)
min_dim = np.min(full_path, axis=0)
ax.set_box_aspect((max_dim[0]-min_dim[0], max_dim[1]-min_dim[1], max_dim[2]-min_dim[2]))

plt.show()