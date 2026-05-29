import matplotlib.pyplot as plt

# Dữ liệu từ Bảng 2.2
d_doc = [6, 12, 18, 22, 28]
d_do = [6.00544, 12.0855, 18.8295, 22.7882, 27.8399]
sai_so = [0.00544, 0.0855, 0.8295, 0.7882, 0.1601]

# Tạo figure với 2 đồ thị con (subplots)
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6))

# --- ĐỒ THỊ 1: d (đo) theo d (đọc) ---
ax1.plot(d_doc, d_do, marker='o', color='blue', linestyle='-', linewidth=2, label='Khoảng cách đo d(đo)')
ax1.plot(d_doc, d_doc, color='black', linestyle=':', linewidth=2, label='Đường lý tưởng (d(đo) = d(đọc))')

ax1.set_title('Khoảng cách đo được theo Khoảng cách chuẩn', fontsize=13, fontweight='bold')
ax1.set_xlabel('Khoảng cách đọc d(đọc)', fontsize=11)
ax1.set_ylabel('Khoảng cách đo d(đo)', fontsize=11)
ax1.legend(fontsize=10)
ax1.grid(True, linestyle=':', alpha=0.7)

# --- ĐỒ THỊ 2: Sai số theo d (đọc) ---
ax2.plot(d_doc, sai_so, marker='s', color='red', linestyle='--', linewidth=2, label='Sai số')

ax2.set_title('Sai số đo theo Khoảng cách chuẩn', fontsize=13, fontweight='bold')
ax2.set_xlabel('Khoảng cách đọc d(đọc)', fontsize=11)
ax2.set_ylabel('Sai số tuyệt đối', fontsize=11)
ax2.legend(fontsize=10)
ax2.grid(True, linestyle=':', alpha=0.7)

# Căn chỉnh và hiển thị
plt.tight_layout()
plt.show()