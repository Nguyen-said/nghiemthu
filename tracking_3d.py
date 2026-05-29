import pandas as pd
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D
import numpy as np

# 1. Đọc dữ liệu
df = pd.read_csv('tracking_data_3D.csv')

# Tính toán sai số tổng hợp (Euclidean Error)
df['Error_X'] = df['Exp_X'] - df['Act_X']
df['Error_Y'] = df['Exp_Y'] - df['Act_Y']
df['Error_Z'] = df['Exp_Z'] - df['Act_Z']
df['Total_Error'] = np.sqrt(df['Error_X']**2 + df['Error_Y']**2 + df['Error_Z']**2)

# 2. Vẽ biểu đồ so sánh quỹ đạo 3D và tọa độ theo thời gian
fig = plt.figure(figsize=(15, 10))

# --- Biểu đồ 3D ---
ax1 = fig.add_subplot(221, projection='3d')
ax1.plot(df['Exp_X'], df['Exp_Y'], df['Exp_Z'], label='Quỹ đạo mong muốn', linestyle='--', color='blue')
ax1.plot(df['Act_X'], df['Act_Y'], df['Act_Z'], label='Quỹ đạo thực tế', color='red', alpha=0.7)
ax1.set_xlabel('X')
ax1.set_ylabel('Y')
ax1.set_zlabel('Z')
ax1.set_title('So sánh quỹ đạo 3D')
ax1.legend()

# --- Tọa độ X theo thời gian ---
ax2 = fig.add_subplot(222)
ax2.plot(df['Time(s)'], df['Exp_X'], '--b', label='Mong muốn X')
ax2.plot(df['Time(s)'], df['Act_X'], '-r', label='Thực tế X')
ax2.set_ylabel('Vị trí X')
ax2.set_title('Tọa độ X theo thời gian')
ax2.legend()
ax2.grid(True)

# --- Tọa độ Y & Z theo thời gian ---
ax3 = fig.add_subplot(223)
ax3.plot(df['Time(s)'], df['Exp_Y'], '--g', label='Mong muốn Y')
ax3.plot(df['Time(s)'], df['Act_Y'], '-y', label='Thực tế Y')
ax3.plot(df['Time(s)'], df['Exp_Z'], '--m', label='Mong muốn Z')
ax3.plot(df['Time(s)'], df['Act_Z'], '-k', label='Thực tế Z')
ax3.set_xlabel('Thời gian (s)')
ax3.set_ylabel('Vị trí Y & Z')
ax3.set_title('Tọa độ Y và Z theo thời gian')
ax3.legend()
ax3.grid(True)

# --- Sai số tổng hợp ---
ax4 = fig.add_subplot(224)
ax4.plot(df['Time(s)'], df['Total_Error'], color='purple')
ax4.set_xlabel('Thời gian (s)')
ax4.set_ylabel('Sai số Euclidean')
ax4.set_title('Tổng sai số theo thời gian')
ax4.grid(True)

plt.tight_layout()
plt.show()

# 3. Vẽ biểu đồ chi tiết sai số từng trục
fig2, axes = plt.subplots(3, 1, figsize=(10, 8), sharex=True)
axes[0].plot(df['Time(s)'], df['Error_X'], 'r')
axes[0].set_title('Sai số trục X')
axes[1].plot(df['Time(s)'], df['Error_Y'], 'g')
axes[1].set_title('Sai số trục Y')
axes[2].plot(df['Time(s)'], df['Error_Z'], 'b')
axes[2].set_title('Sai số trục Z')
axes[2].set_xlabel('Thời gian (s)')

for ax in axes:
    ax.grid(True)

plt.tight_layout()
plt.show()