from controller import Robot
import numpy as np
import tempfile
import os
import csv
import warnings

warnings.filterwarnings("ignore", message="A module that was compiled using NumPy 1.x")

try:
    import ikpy.chain
except ImportError:
    print("LỖI: Chưa cài thư viện ikpy. Chạy: sudo pip3 install ikpy")

class UR3eYaskawaController:
    def __init__(self):
        self.robot = Robot()
        self.timestep = int(self.robot.getBasicTimeStep())
        self.dt = self.timestep / 1000.0
        
        joint_names = ['shoulder_pan_joint', 'shoulder_lift_joint', 'elbow_joint',
                       'wrist_1_joint', 'wrist_2_joint', 'wrist_3_joint']
        self.motors = []
        self.position_sensors = []
        
        for name in joint_names:
            motor = self.robot.getDevice(name)
            self.motors.append(motor)
            ps = motor.getPositionSensor()
            ps.enable(self.timestep)
            self.position_sensors.append(ps)

        urdf_string = self.robot.getUrdf()
        with tempfile.NamedTemporaryFile(mode='w', suffix='.urdf', delete=False) as temp_file:
            temp_file.write(urdf_string)
            self.urdf_path = temp_file.name
        
        self.arm_chain = ikpy.chain.Chain.from_urdf_file(
            self.urdf_path, 
            active_links_mask=[False, True, True, True, True, True, True]
        )
        os.remove(self.urdf_path)

        self.log_time, self.log_exp_x, self.log_exp_y, self.log_exp_z = [], [], [], []
        self.log_act_x, self.log_act_y, self.log_act_z = [], [], []
        self.data_exported = False

    def bezier_curve(self, A, P_corner, B, num_points=30):
        curve = []
        for t in np.linspace(0, 1, num_points):
            point = ((1 - t)**2) * A + (2 * (1 - t) * t) * P_corner + (t**2) * B
            curve.append(point)
        return curve

    def generate_linear_fillet_path(self, wpts, radius=0.04, speed=0.08):
        """
        Tạo quỹ đạo theo các điểm liên tiếp, bo góc tại các đỉnh giữa.
        """
        path = []
        step_dist = speed * self.dt
        
        def get_line_pts(start, end):
            d = np.linalg.norm(end - start)
            n = max(1, int(d / step_dist))
            return [start + (end - start) * (t / n) for t in range(n)]

        # Điểm đầu tiên
        curr_pt = np.array(wpts[0])
        
        for i in range(1, len(wpts) - 1):
            P_prev = np.array(wpts[i-1])
            P_curr = np.array(wpts[i])
            P_next = np.array(wpts[i+1])

            v_in = P_curr - P_prev
            v_out = P_next - P_curr

            # Nếu khoảng cách quá ngắn, giảm bán kính bo góc
            r_actual = min(radius, np.linalg.norm(v_in)/2.2, np.linalg.norm(v_out)/2.2)

            A = P_curr - (v_in / np.linalg.norm(v_in)) * r_actual
            B = P_curr + (v_out / np.linalg.norm(v_out)) * r_actual

            # Đi thẳng đến điểm A
            path.extend(get_line_pts(curr_pt, A))
            
            # Bo cong từ A -> P_curr -> B
            path.extend(self.bezier_curve(A, P_curr, B))
            
            # Cập nhật điểm hiện tại là B cho vòng lặp sau
            curr_pt = B

        # Đi thẳng đoạn cuối cùng từ B cuối đến điểm P cuối
        path.extend(get_line_pts(curr_pt, np.array(wpts[-1])))
        return path

    def export_data(self):
        print("\n--- Đang xuất dữ liệu CSV ---")
        with open('ur3e_yaskawa_tracking_final.csv', 'w', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(['Time', 'ExpX', 'ExpY', 'ExpZ', 'ActX', 'ActY', 'ActZ'])
            for i in range(len(self.log_time)):
                writer.writerow([self.log_time[i], self.log_exp_x[i], self.log_exp_y[i], self.log_exp_z[i], 
                                 self.log_act_x[i], self.log_act_y[i], self.log_act_z[i]])
        print("Đã lưu xong file CSV.")

    def run(self):
        # Thiết lập các Waypoints CỰC KỲ AN TOÀN cho UR3e (Ngay phía trước mặt)
        # Tọa độ: X (Trước/Sau), Y (Trái/Phải), Z (Lên/Xuống)
        P0 = [0.250, 0.000, 0.300] # Home
        
        # Hình chữ nhật nằm dọc phía trước robot
        P1 = [0.300,  0.150, 0.180]  # Góc gần, bên trái
        P2 = [0.150, -0.100, 0.180]  # Góc xa, bên trái (Đi thẳng về trước 200mm)
        P3 = [0.400, -0.300, 0.180]  # Góc xa, bên phải (Đi ngang sang phải 250mm)
        P4 = [0.200, -0.300, 0.180]  # Góc gần, bên phải (Đi lùi về lại 200mm)
        
        # Chuỗi đường đi mô phỏng file JOB: P0 -> P1 -> P2 -> P3 -> P4 -> P1 -> P0
        waypoints = [P0, P1, P2, P3, P4, P1, P0]

        # 1. Giải IK cho tất cả các điểm
        self.robot.step(self.timestep)
        initial_q = [0] + [s.getValue() for s in self.position_sensors]
        
        # Đưa robot về tư thế ban đầu chuẩn để IK không bị kẹt
        initial_q[1] = 0.0 # Khớp vai pan
        initial_q[2] = -1.57 # Khớp vai lift (gập lên)
        initial_q[3] = 1.57  # Khớp khuỷu
        
        q_wpts = []
        curr_q = initial_q
        for p in waypoints:
            sol = self.arm_chain.inverse_kinematics(p, initial_position=curr_q)
            q_wpts.append(sol)
            curr_q = sol

        # 2. Sinh quỹ đạo
        print("Đang tạo quỹ đạo mô phỏng Yaskawa...")
        full_q_path = []
        
        # Warm-up (Đi tới P0)
        for t in np.linspace(0, 1, 60):
            full_q_path.append(np.array(initial_q) + t * (np.array(q_wpts[0]) - np.array(initial_q)))

        # Quỹ đạo chính (Từ P0 -> P1 -> ... -> P0)
        main_path_xyz = self.generate_linear_fillet_path(waypoints, radius=0.03, speed=0.1)
        
        curr_q = q_wpts[0]
        for target_xyz in main_path_xyz:
            # Sửa lỗi kẹp khớp: Đảm bảo nghiệm IK gần với vị trí hiện tại nhất
            sol = self.arm_chain.inverse_kinematics(target_xyz, initial_position=curr_q)
            full_q_path.append(sol)
            curr_q = sol

        # 3. Thực thi
        print("Bắt đầu di chuyển!")
        idx, start_time = 0, self.robot.getTime()
        
        while self.robot.step(self.timestep) != -1:
            if idx < len(full_q_path):
                for i in range(6):
                    # Nới rộng biên an toàn một chút
                    val = np.clip(full_q_path[idx][i+1], -6.28, 6.28)
                    self.motors[i].setPosition(val)
                
                curr_t = self.robot.getTime() - start_time
                act_q = [0] + [s.getValue() for s in self.position_sensors]
                fk = self.arm_chain.forward_kinematics(act_q)
                ax, ay, az = fk[0, 3], fk[1, 3], fk[2, 3]

                # Log data
                if idx >= 60:
                    m_idx = idx - 60
                    self.log_time.append(curr_t)
                    if m_idx < len(main_path_xyz):
                        self.log_exp_x.append(main_path_xyz[m_idx][0])
                        self.log_exp_y.append(main_path_xyz[m_idx][1])
                        self.log_exp_z.append(main_path_xyz[m_idx][2])
                    else:
                        self.log_exp_x.append(waypoints[-1][0])
                        self.log_exp_y.append(waypoints[-1][1])
                        self.log_exp_z.append(waypoints[-1][2])

                    self.log_act_x.append(ax)
                    self.log_act_y.append(ay)
                    self.log_act_z.append(az)
                    
                idx += 1
            else:
                if not self.data_exported: 
                    self.export_data()
                    self.data_exported = True
                break

if __name__ == "__main__":
    controller = UR3eYaskawaController()
    controller.run()