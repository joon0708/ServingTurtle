#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Location Manager PC Client
location_manager ROS2 패키지와 통신하는 PC 클라이언트 프로그램
"""

import rclpy
from rclpy.node import Node
from geometry_msgs.msg import PoseStamped
from std_msgs.msg import String
import yaml
import os
import json
from datetime import datetime
import tf2_ros
import tf2_geometry_msgs
import numpy as np
import threading
import time
import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext, simpledialog

class LocationManagerPCClient(Node):
    def __init__(self, callback=None):
        super().__init__('location_manager_pc_client')
        
        self.callback = callback
        
        # Publishers - location_manager에 명령 전송
        self.location_cmd_pub = self.create_publisher(String, '/location_command', 10)
        self.rfid_cmd_pub = self.create_publisher(String, '/rfid_command', 10)
        
        # Subscribers - location_manager로부터 상태 수신
        self.status_sub = self.create_subscription(String, '/location_status', self.status_callback, 10)
        self.integrated_status_sub = self.create_subscription(String, '/integrated_status', self.integrated_status_callback, 10)
        self.goal_name_sub = self.create_subscription(String, '/goal_location_name', self.goal_name_callback, 10)
        self.rfid_status_sub = self.create_subscription(String, '/rfid_status', self.rfid_status_callback, 10)
        
        # TF2 설정 (현재 위치 가져오기용)
        self.tf_buffer = tf2_ros.Buffer()
        self.tf_listener = tf2_ros.TransformListener(self.tf_buffer, self)
        
        # 로봇의 현재 위치 구독
        self.current_pose_sub = self.create_subscription(PoseStamped, '/goal_pose', self.current_pose_callback, 10)
        
        self.get_logger().info('Location Manager PC Client initialized')
        
    def status_callback(self, msg):
        """상태 메시지 수신"""
        if self.callback:
            self.callback('status', msg.data)
        self.get_logger().info(f'Status: {msg.data}')
        
    def integrated_status_callback(self, msg):
        """통합 상태 메시지 수신"""
        print("=== INTEGRATED STATUS CALLBACK CALLED ===")
        print(f"Integrated Status received: {msg.data}")
        self.get_logger().info(f'=== INTEGRATED STATUS CALLBACK CALLED ===')
        self.get_logger().info(f'Integrated Status received: {msg.data}')
        self.get_logger().info(f'Callback function exists: {self.callback is not None}')
        if self.callback:
            self.get_logger().info(f'Calling GUI callback...')
            self.callback('integrated_status', msg.data)
            self.get_logger().info(f'GUI callback completed')
        self.get_logger().info(f'Integrated Status: {msg.data}')
        
    def goal_name_callback(self, msg):
        """목표 위치 이름 수신"""
        if self.callback:
            self.callback('goal_name', msg.data)
        self.get_logger().info(f'Goal Name: {msg.data}')
        
    def rfid_status_callback(self, msg):
        """RFID 상태 수신"""
        if self.callback:
            self.callback('rfid_status', msg.data)
        self.get_logger().info(f'RFID Status: {msg.data}')
        
    def current_pose_callback(self, msg):
        """현재 위치 수신"""
        if self.callback:
            pose_data = {
                'x': msg.pose.position.x,
                'y': msg.pose.position.y,
                'z': msg.pose.position.z,
                'orientation_x': msg.pose.orientation.x,
                'orientation_y': msg.pose.orientation.y,
                'orientation_z': msg.pose.orientation.z,
                'orientation_w': msg.pose.orientation.w,
                'frame_id': msg.header.frame_id,
                'timestamp': msg.header.stamp.sec + msg.header.stamp.nanosec * 1e-9
            }
            self.callback('current_pose', pose_data)
            
    def send_command(self, command):
        """location_manager에 명령 전송"""
        try:
            msg = String()
            msg.data = command
            self.location_cmd_pub.publish(msg)
            self.get_logger().info(f'Sent command: {command}')
            return True
        except Exception as e:
            self.get_logger().error(f'Failed to send command: {e}')
            return False
            
    def list_locations(self):
        """저장된 위치 목록 요청"""
        return self.send_command('list')
        
    def save_location(self, name, x, y, yaw=0.0):
        """새로운 위치 저장"""
        command = f'save {name} {x} {y} {yaw}'
        return self.send_command(command)
        
    def save_current_location(self, name):
        """현재 로봇 위치 저장"""
        command = f'save_here {name}'
        return self.send_command(command)
        
    def go_to_location(self, name):
        """저장된 위치로 이동"""
        command = f'go {name}'
        return self.send_command(command)
        
    def delete_location(self, name):
        """위치 삭제"""
        command = f'delete {name}'
        return self.send_command(command)
        
    def clear_locations(self):
        """모든 위치 삭제"""
        return self.send_command('clear')
        
    def get_status(self):
        """상태 요청"""
        return self.send_command('status')
        
    def send_rfid_command(self, command):
        """RFID 명령 전송"""
        try:
            msg = String()
            msg.data = command
            self.rfid_cmd_pub.publish(msg)
            self.get_logger().info(f'Sent RFID command: {command}')
            return True
        except Exception as e:
            self.get_logger().error(f'Failed to send RFID command: {e}')
            return False
            
    def map_rfid_to_location(self, rfid_id, location_name):
        """RFID를 위치에 매핑"""
        command = f'map {rfid_id} {location_name}'
        return self.send_rfid_command(command)
        
    def unmap_rfid(self, rfid_id):
        """RFID 매핑 제거"""
        command = f'unmap {rfid_id}'
        return self.send_rfid_command(command)
        
    def list_rfid_mappings(self):
        """RFID 매핑 목록 조회"""
        return self.send_rfid_command('list')
        
    def get_current_position(self):
        """현재 로봇 위치 가져오기"""
        try:
            # base_footprint에서 map으로의 변환 가져오기
            transform = self.tf_buffer.lookup_transform('map', 'base_footprint', rclpy.time.Time())
            
            # 현재 위치 추출
            x = transform.transform.translation.x
            y = transform.transform.translation.y
            z = transform.transform.translation.z
            
            # 현재 방향 (quaternion을 yaw로 변환)
            orientation = transform.transform.rotation
            yaw = self.quaternion_to_yaw(orientation)
            
            return {
                'x': x,
                'y': y,
                'z': z,
                'yaw': yaw,
                'timestamp': time.time()
            }
            
        except Exception as e:
            self.get_logger().error(f'Failed to get current position: {e}')
            # base_link도 시도해보기
            try:
                transform = self.tf_buffer.lookup_transform('map', 'base_link', rclpy.time.Time())
                x = transform.transform.translation.x
                y = transform.transform.translation.y
                z = transform.transform.translation.z
                orientation = transform.transform.rotation
                yaw = self.quaternion_to_yaw(orientation)
                
                return {
                    'x': x,
                    'y': y,
                    'z': z,
                    'yaw': yaw,
                    'timestamp': time.time()
                }
            except Exception as e2:
                self.get_logger().error(f'Failed to get current position with base_link: {e2}')
                return None
            
    def quaternion_to_yaw(self, orientation):
        """quaternion을 yaw 각도로 변환"""
        siny_cosp = 2 * (orientation.w * orientation.z + orientation.x * orientation.y)
        cosy_cosp = 1 - 2 * (orientation.y * orientation.y + orientation.z * orientation.z)
        yaw = np.arctan2(siny_cosp, cosy_cosp)
        return float(yaw)

class LocationManagerGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Location Manager PC Client")
        self.root.geometry("1000x700")
        
        # ROS2 초기화
        self.ros_initialized = False
        self.init_ros()
        
        # GUI 구성 요소 초기화
        self.setup_gui()
        
        # 연결 상태
        self.is_connected = False
        
    def init_ros(self):
        """ROS2 초기화"""
        try:
            if not rclpy.ok():
                rclpy.init()
            self.ros_initialized = True
            print("ROS2가 초기화되었습니다.")
        except Exception as e:
            print(f"ROS2 초기화 오류: {e}")
            self.ros_initialized = False
            
    def setup_gui(self):
        """GUI 구성 요소 설정"""
        # 메인 프레임
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # ROS 연결 상태 프레임
        connection_frame = ttk.LabelFrame(main_frame, text="ROS 연결 상태", padding="5")
        connection_frame.grid(row=0, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10))
        
        # ROS 연결 상태 표시
        self.status_label = ttk.Label(connection_frame, text="ROS 연결 안됨", foreground="red")
        self.status_label.grid(row=0, column=0, padx=(0, 20))
        
        # ROS 연결 버튼
        self.connect_button = ttk.Button(connection_frame, text="ROS 연결", command=self.toggle_connection)
        self.connect_button.grid(row=0, column=1, padx=(0, 10))
        
        # 현재 위치 프레임
        location_frame = ttk.LabelFrame(main_frame, text="현재 위치", padding="5")
        location_frame.grid(row=1, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10))
        
        # 위치 정보 표시
        self.location_text = tk.Text(location_frame, height=4, width=80)
        self.location_text.grid(row=0, column=0, sticky=(tk.W, tk.E))
        
        # 위치 새로고침 버튼
        ttk.Button(location_frame, text="위치 새로고침", command=self.refresh_position).grid(row=1, column=0, pady=(5, 0))
        
        # 위치 관리 프레임
        management_frame = ttk.LabelFrame(main_frame, text="위치 관리", padding="5")
        management_frame.grid(row=2, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10))
        
        # RFID 매핑 프레임
        rfid_frame = ttk.LabelFrame(main_frame, text="RFID 매핑", padding="5")
        rfid_frame.grid(row=3, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10))
        
        # 위치 목록
        ttk.Label(management_frame, text="저장된 위치:").grid(row=0, column=0, sticky=tk.W, pady=(0, 5))
        
        # 위치 목록 트리뷰
        self.location_tree = ttk.Treeview(management_frame, columns=('name', 'x', 'y', 'yaw'), show='headings', height=8)
        self.location_tree.heading('name', text='이름')
        self.location_tree.heading('x', text='X')
        self.location_tree.heading('y', text='Y')
        self.location_tree.heading('yaw', text='Yaw')
        self.location_tree.column('name', width=150)
        self.location_tree.column('x', width=100)
        self.location_tree.column('y', width=100)
        self.location_tree.column('yaw', width=100)
        self.location_tree.grid(row=1, column=0, columnspan=4, sticky=(tk.W, tk.E), pady=(0, 10))
        
        # 위치 관리 버튼들
        button_frame = ttk.Frame(management_frame)
        button_frame.grid(row=2, column=0, columnspan=4, sticky=(tk.W, tk.E))
        
        ttk.Button(button_frame, text="목록 새로고침", command=self.refresh_locations).grid(row=0, column=0, padx=(0, 5))
        ttk.Button(button_frame, text="현재 위치 저장", command=self.save_current_location).grid(row=0, column=1, padx=(0, 5))
        ttk.Button(button_frame, text="수동 위치 저장", command=self.save_manual_location).grid(row=0, column=2, padx=(0, 5))
        ttk.Button(button_frame, text="위치로 이동", command=self.go_to_selected_location).grid(row=0, column=3, padx=(0, 5))
        ttk.Button(button_frame, text="위치 삭제", command=self.delete_selected_location).grid(row=0, column=4, padx=(0, 5))
        ttk.Button(button_frame, text="모든 위치 삭제", command=self.clear_all_locations).grid(row=0, column=5, padx=(0, 5))
        
        # RFID 매핑 UI
        ttk.Label(rfid_frame, text="RFID ID:").grid(row=0, column=0, sticky=tk.W, padx=(0, 5))
        self.rfid_id_entry = ttk.Entry(rfid_frame, width=15)
        self.rfid_id_entry.grid(row=0, column=1, padx=(0, 10))
        
        ttk.Label(rfid_frame, text="위치 이름:").grid(row=0, column=2, sticky=tk.W, padx=(0, 5))
        self.rfid_location_var = tk.StringVar()
        self.rfid_location_combo = ttk.Combobox(rfid_frame, textvariable=self.rfid_location_var, width=15, state="readonly")
        self.rfid_location_combo.grid(row=0, column=3, padx=(0, 10))
        
        # RFID 버튼들
        rfid_button_frame = ttk.Frame(rfid_frame)
        rfid_button_frame.grid(row=1, column=0, columnspan=4, pady=(10, 0))
        
        ttk.Button(rfid_button_frame, text="RFID 매핑", command=self.map_rfid).grid(row=0, column=0, padx=(0, 5))
        ttk.Button(rfid_button_frame, text="RFID 매핑 제거", command=self.unmap_rfid).grid(row=0, column=1, padx=(0, 5))
        ttk.Button(rfid_button_frame, text="RFID 목록 조회", command=self.list_rfid_mappings).grid(row=0, column=2, padx=(0, 5))
        
        # RFID 매핑 목록
        ttk.Label(rfid_frame, text="RFID 매핑 목록:").grid(row=2, column=0, columnspan=4, sticky=tk.W, pady=(15, 5))
        
        # RFID 매핑 목록 트리뷰
        self.rfid_tree = ttk.Treeview(rfid_frame, columns=('rfid_id', 'location_name'), show='headings', height=6)
        self.rfid_tree.heading('rfid_id', text='RFID ID')
        self.rfid_tree.heading('location_name', text='위치 이름')
        self.rfid_tree.column('rfid_id', width=150)
        self.rfid_tree.column('location_name', width=150)
        self.rfid_tree.grid(row=3, column=0, columnspan=4, sticky=(tk.W, tk.E), pady=(0, 10))
        
        # 로그 프레임
        log_frame = ttk.LabelFrame(main_frame, text="통신 로그", padding="5")
        log_frame.grid(row=4, column=0, columnspan=2, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 10))
        
        # 로그 텍스트
        self.log_text = scrolledtext.ScrolledText(log_frame, height=12, width=80)
        self.log_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # 로그 버튼
        ttk.Button(log_frame, text="로그 지우기", command=self.clear_log).grid(row=1, column=0, pady=(5, 0))
        
        # 그리드 가중치 설정
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        main_frame.rowconfigure(4, weight=1)
        location_frame.columnconfigure(0, weight=1)
        management_frame.columnconfigure(0, weight=1)
        rfid_frame.columnconfigure(0, weight=1)
        log_frame.columnconfigure(0, weight=1)
        log_frame.rowconfigure(0, weight=1)
        
    def toggle_connection(self):
        """ROS 연결/해제 토글"""
        if not self.is_connected:
            self.connect()
        else:
            self.disconnect()
            
    def connect(self):
        """ROS에 연결"""
        try:
            if not self.ros_initialized:
                self.init_ros()
                
            if self.ros_initialized:
                # ROS 클라이언트 초기화
                self.ros_client = LocationManagerPCClient(self.on_ros_message)
                
                # ROS 스핀 스레드 시작
                self.ros_thread = threading.Thread(target=self.ros_spin_loop, daemon=True)
                self.ros_thread.start()
                
                # 간단한 스핀 테스트
                self.root.after(100, self.periodic_spin)
                
                # 현재 위치 자동 업데이트
                self.root.after(1000, self.auto_update_position)
                
                self.is_connected = True
                self.connect_button.config(text="ROS 해제")
                self.status_label.config(text="ROS 연결됨", foreground="green")
                self.log_message("ROS에 연결되었습니다.")
                
                # 초기 데이터 로드
                self.refresh_locations()
                self.refresh_position()
                self.update_rfid_location_list()
            else:
                messagebox.showerror("연결 오류", "ROS2를 초기화할 수 없습니다.")
                
        except Exception as e:
            messagebox.showerror("연결 오류", f"ROS 연결 중 오류가 발생했습니다: {str(e)}")
            
    def disconnect(self):
        """ROS 연결 해제"""
        self.is_connected = False
        self.connect_button.config(text="ROS 연결")
        self.status_label.config(text="ROS 연결 안됨", foreground="red")
        self.log_message("ROS 연결이 해제되었습니다.")
        
    def ros_spin_loop(self):
        """ROS 스핀 루프"""
        try:
            print("ROS 스핀 루프 시작")
            self.log_message("ROS 스핀 루프 시작")
            while self.is_connected and rclpy.ok():
                rclpy.spin_once(self.ros_client, timeout_sec=0.1)
            print("ROS 스핀 루프 종료")
            self.log_message("ROS 스핀 루프 종료")
        except Exception as e:
            print(f"ROS 스핀 오류: {str(e)}")
            self.log_message(f"ROS 스핀 오류: {str(e)}")
            
    def periodic_spin(self):
        """주기적 ROS 스핀"""
        if self.is_connected and hasattr(self, 'ros_client'):
            try:
                rclpy.spin_once(self.ros_client, timeout_sec=0.01)
            except Exception as e:
                print(f"주기적 스핀 오류: {str(e)}")
            # 100ms마다 반복
            self.root.after(100, self.periodic_spin)
            
    def auto_update_position(self):
        """현재 위치 자동 업데이트"""
        if self.is_connected and hasattr(self, 'ros_client'):
            try:
                position = self.ros_client.get_current_position()
                if position:
                    self.update_current_position_display(position)
            except Exception as e:
                pass  # 조용히 실패
            # 2초마다 반복
            self.root.after(2000, self.auto_update_position)
            
    def on_ros_message(self, message_type, data):
        """ROS 메시지 수신 콜백"""
        try:
            self.log_message(f"메시지 수신: {message_type} - {data}")
            if message_type == 'status':
                self.log_message(f"상태: {data}")
                self.parse_location_list(data)
            elif message_type == 'integrated_status':
                self.log_message(f"통합 상태: {data}")
                self.parse_location_list(data)
            elif message_type == 'goal_name':
                self.log_message(f"목표 위치: {data}")
            elif message_type == 'current_pose':
                self.update_current_position_display(data)
            elif message_type == 'rfid_status':
                self.log_message(f"RFID 상태: {data}")
                self.parse_rfid_list(data)
                
        except Exception as e:
            self.log_message(f"메시지 처리 오류: {str(e)}")
            
    def update_current_position_display(self, pose_data):
        """현재 위치 표시 업데이트"""
        try:
            location_str = f"X: {pose_data.get('x', 'N/A'):.3f}\n"
            location_str += f"Y: {pose_data.get('y', 'N/A'):.3f}\n"
            location_str += f"Z: {pose_data.get('z', 'N/A'):.3f}\n"
            location_str += f"Yaw: {pose_data.get('yaw', 'N/A'):.3f}\n"
            location_str += f"Frame: {pose_data.get('frame_id', 'N/A')}\n"
            location_str += f"시간: {datetime.fromtimestamp(pose_data.get('timestamp', 0)).strftime('%Y-%m-%d %H:%M:%S')}"
            
            self.location_text.delete(1.0, tk.END)
            self.location_text.insert(1.0, location_str)
            
        except Exception as e:
            self.log_message(f"위치 표시 업데이트 오류: {str(e)}")
            
    def parse_location_list(self, message):
        """위치 목록 메시지 파싱하여 트리뷰에 표시"""
        try:
            self.log_message(f"파싱할 메시지: {message}")
            # "Saved Locations (3): home(0.0,0.0), point_a(1.0,0.0), point_b(0.0,1.0)" 형태 파싱
            if "Saved Locations" in message and ":" in message:
                self.log_message("위치 목록 메시지 감지됨")
                # 기존 트리뷰 내용 지우기
                for item in self.location_tree.get_children():
                    self.location_tree.delete(item)
                
                # 메시지에서 위치 정보 추출
                parts = message.split(": ", 1)
                if len(parts) > 1:
                    location_data = parts[1]
                    self.log_message(f"위치 데이터: {location_data}")
                    locations = location_data.split(", ")
                    self.log_message(f"위치 개수: {len(locations)}")
                    
                    for location in locations:
                        if "(" in location and ")" in location:
                            # "home(0.0,0.0)" 형태 파싱
                            name_part = location.split("(")[0]
                            coords_part = location.split("(")[1].split(")")[0]
                            coords = coords_part.split(",")
                            
                            if len(coords) >= 2:
                                name = name_part.strip()
                                x = float(coords[0])
                                y = float(coords[1])
                                yaw = 0.0  # 기본값
                                
                                self.log_message(f"위치 추가: {name} ({x}, {y})")
                                # 트리뷰에 추가
                                self.location_tree.insert('', 'end', values=(name, f"{x:.2f}", f"{y:.2f}", f"{yaw:.2f}"))
                                
                                # RFID 콤보박스에 위치 이름 추가
                                current_values = list(self.rfid_location_combo['values'])
                                if name not in current_values:
                                    current_values.append(name)
                                    self.rfid_location_combo['values'] = current_values
            else:
                self.log_message("위치 목록 메시지가 아님")
                                
        except Exception as e:
            self.log_message(f"위치 목록 파싱 오류: {str(e)}")
            
    def parse_rfid_list(self, message):
        """RFID 매핑 목록 메시지 파싱하여 트리뷰에 표시"""
        try:
            self.log_message(f"RFID 파싱할 메시지: {message}")
            
            # 기존 RFID 트리뷰 내용 지우기
            for item in self.rfid_tree.get_children():
                self.rfid_tree.delete(item)
            
            # RFID 매핑 목록이 있는지 확인
            if "RFID Mappings" in message or "RFID mappings" in message or "mappings" in message:
                self.log_message("RFID 매핑 목록 메시지 감지됨")
                
                # 메시지에서 RFID 매핑 정보 추출
                # 예: "RFID Mappings: D3:64:15:0E->home, D3:64:15:0F->table1"
                if ":" in message:
                    parts = message.split(":", 1)
                    if len(parts) > 1:
                        mapping_data = parts[1].strip()
                        self.log_message(f"RFID 매핑 데이터: {mapping_data}")
                        
                        # 쉼표로 구분된 매핑들 파싱
                        mappings = mapping_data.split(",")
                        self.log_message(f"RFID 매핑 개수: {len(mappings)}")
                        
                        for mapping in mappings:
                            mapping = mapping.strip()
                            if "->" in mapping:
                                # "D3:64:15:0E->home" 형태 파싱
                                rfid_id, location_name = mapping.split("->", 1)
                                rfid_id = rfid_id.strip()
                                location_name = location_name.strip()
                                
                                self.log_message(f"RFID 매핑 추가: {rfid_id} -> {location_name}")
                                # 트리뷰에 추가
                                self.rfid_tree.insert('', 'end', values=(rfid_id, location_name))
                            elif ":" in mapping and len(mapping.split()) >= 2:
                                # "D3:64:15:0E home" 형태 파싱
                                parts = mapping.split()
                                if len(parts) >= 2:
                                    rfid_id = parts[0].strip()
                                    location_name = parts[1].strip()
                                    
                                    self.log_message(f"RFID 매핑 추가: {rfid_id} -> {location_name}")
                                    # 트리뷰에 추가
                                    self.rfid_tree.insert('', 'end', values=(rfid_id, location_name))
            else:
                self.log_message("RFID 매핑 목록 메시지가 아님")
                                
        except Exception as e:
            self.log_message(f"RFID 목록 파싱 오류: {str(e)}")
            
    def refresh_position(self):
        """현재 위치 새로고침"""
        if self.is_connected and hasattr(self, 'ros_client'):
            try:
                position = self.ros_client.get_current_position()
                if position:
                    self.update_current_position_display(position)
                    self.log_message("현재 위치를 새로고침했습니다.")
                else:
                    self.log_message("현재 위치를 가져올 수 없습니다.")
            except Exception as e:
                self.log_message(f"위치 새로고침 오류: {str(e)}")
        else:
            self.log_message("ROS에 연결되지 않았습니다.")
            
    def refresh_locations(self):
        """저장된 위치 목록 새로고침"""
        if self.is_connected and hasattr(self, 'ros_client'):
            try:
                self.ros_client.list_locations()
                self.log_message("위치 목록을 요청했습니다.")
            except Exception as e:
                self.log_message(f"위치 목록 새로고침 오류: {str(e)}")
        else:
            self.log_message("ROS에 연결되지 않았습니다.")
            
    def save_current_location(self):
        """현재 위치 저장"""
        if self.is_connected and hasattr(self, 'ros_client'):
            name = simpledialog.askstring("위치 저장", "저장할 위치 이름을 입력하세요:")
            if name:
                try:
                    self.ros_client.save_current_location(name)
                    self.log_message(f"현재 위치를 '{name}'으로 저장했습니다.")
                except Exception as e:
                    self.log_message(f"위치 저장 오류: {str(e)}")
        else:
            self.log_message("ROS에 연결되지 않았습니다.")
            
    def save_manual_location(self):
        """수동으로 위치 저장"""
        if self.is_connected and hasattr(self, 'ros_client'):
            # 위치 입력 다이얼로그
            dialog = LocationInputDialog(self.root)
            if dialog.result:
                name, x, y, yaw = dialog.result
                try:
                    self.ros_client.save_location(name, x, y, yaw)
                    self.log_message(f"위치 '{name}' ({x}, {y}, {yaw})를 저장했습니다.")
                except Exception as e:
                    self.log_message(f"위치 저장 오류: {str(e)}")
        else:
            self.log_message("ROS에 연결되지 않았습니다.")
            
    def go_to_selected_location(self):
        """선택된 위치로 이동"""
        if self.is_connected and hasattr(self, 'ros_client'):
            selection = self.location_tree.selection()
            if selection:
                item = self.location_tree.item(selection[0])
                name = item['values'][0]
                try:
                    self.ros_client.go_to_location(name)
                    self.log_message(f"'{name}' 위치로 이동을 시작했습니다.")
                except Exception as e:
                    self.log_message(f"이동 오류: {str(e)}")
            else:
                self.log_message("이동할 위치를 선택하세요.")
        else:
            self.log_message("ROS에 연결되지 않았습니다.")
            
    def delete_selected_location(self):
        """선택된 위치 삭제"""
        if self.is_connected and hasattr(self, 'ros_client'):
            selection = self.location_tree.selection()
            if selection:
                item = self.location_tree.item(selection[0])
                name = item['values'][0]
                if messagebox.askyesno("위치 삭제", f"'{name}' 위치를 삭제하시겠습니까?"):
                    try:
                        self.ros_client.delete_location(name)
                        self.log_message(f"'{name}' 위치를 삭제했습니다.")
                    except Exception as e:
                        self.log_message(f"위치 삭제 오류: {str(e)}")
            else:
                self.log_message("삭제할 위치를 선택하세요.")
        else:
            self.log_message("ROS에 연결되지 않았습니다.")
            
    def clear_all_locations(self):
        """모든 위치 삭제"""
        if self.is_connected and hasattr(self, 'ros_client'):
            if messagebox.askyesno("모든 위치 삭제", "모든 저장된 위치를 삭제하시겠습니까?"):
                try:
                    self.ros_client.clear_locations()
                    self.log_message("모든 위치를 삭제했습니다.")
                except Exception as e:
                    self.log_message(f"위치 삭제 오류: {str(e)}")
        else:
            self.log_message("ROS에 연결되지 않았습니다.")
            
    def update_rfid_location_list(self):
        """RFID 콤보박스의 위치 목록 업데이트"""
        try:
            # 트리뷰에서 위치 이름들을 가져와서 콤보박스에 설정
            location_names = []
            for item in self.location_tree.get_children():
                values = self.location_tree.item(item)['values']
                if values and len(values) > 0:
                    location_names.append(values[0])
            
            self.rfid_location_combo['values'] = location_names
            if location_names:
                self.rfid_location_combo.current(0)  # 첫 번째 항목 선택
                
        except Exception as e:
            self.log_message(f"RFID 위치 목록 업데이트 오류: {str(e)}")
            
    def map_rfid(self):
        """RFID를 위치에 매핑"""
        if self.is_connected and hasattr(self, 'ros_client'):
            rfid_id = self.rfid_id_entry.get().strip()
            location_name = self.rfid_location_var.get().strip()
            
            if rfid_id and location_name:
                try:
                    self.ros_client.map_rfid_to_location(rfid_id, location_name)
                    self.log_message(f"RFID '{rfid_id}'을 '{location_name}'에 매핑했습니다.")
                    # 매핑 후 목록 새로고침
                    self.root.after(1000, self.list_rfid_mappings)
                except Exception as e:
                    self.log_message(f"RFID 매핑 오류: {str(e)}")
            else:
                self.log_message("RFID ID와 위치 이름을 모두 선택하세요.")
        else:
            self.log_message("ROS에 연결되지 않았습니다.")
            
    def unmap_rfid(self):
        """RFID 매핑 제거"""
        if self.is_connected and hasattr(self, 'ros_client'):
            rfid_id = self.rfid_id_entry.get().strip()
            
            if rfid_id:
                try:
                    self.ros_client.unmap_rfid(rfid_id)
                    self.log_message(f"RFID '{rfid_id}' 매핑을 제거했습니다.")
                    # 매핑 제거 후 목록 새로고침
                    self.root.after(1000, self.list_rfid_mappings)
                except Exception as e:
                    self.log_message(f"RFID 매핑 제거 오류: {str(e)}")
            else:
                self.log_message("RFID ID를 입력하세요.")
        else:
            self.log_message("ROS에 연결되지 않았습니다.")
            
    def list_rfid_mappings(self):
        """RFID 매핑 목록 조회"""
        if self.is_connected and hasattr(self, 'ros_client'):
            try:
                self.ros_client.list_rfid_mappings()
                self.log_message("RFID 매핑 목록을 요청했습니다.")
            except Exception as e:
                self.log_message(f"RFID 목록 조회 오류: {str(e)}")
        else:
            self.log_message("ROS에 연결되지 않았습니다.")
            
    def log_message(self, message):
        """로그 메시지 추가"""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        log_entry = f"[{timestamp}] {message}\n"
        
        self.log_text.insert(tk.END, log_entry)
        self.log_text.see(tk.END)
        
    def clear_log(self):
        """로그 지우기"""
        self.log_text.delete(1.0, tk.END)
        
    def on_closing(self):
        """프로그램 종료 시 호출"""
        if self.is_connected:
            self.disconnect()
        if rclpy.ok():
            rclpy.shutdown()
        self.root.destroy()

class LocationInputDialog:
    def __init__(self, parent):
        self.result = None
        
        # 다이얼로그 창 생성
        self.dialog = tk.Toplevel(parent)
        self.dialog.title("위치 저장")
        self.dialog.geometry("300x200")
        self.dialog.transient(parent)
        self.dialog.grab_set()
        
        # 중앙에 배치
        self.dialog.geometry("+%d+%d" % (parent.winfo_rootx() + 50, parent.winfo_rooty() + 50))
        
        # 입력 필드들
        ttk.Label(self.dialog, text="위치 이름:").grid(row=0, column=0, sticky=tk.W, padx=10, pady=5)
        self.name_entry = ttk.Entry(self.dialog, width=20)
        self.name_entry.grid(row=0, column=1, padx=10, pady=5)
        
        ttk.Label(self.dialog, text="X 좌표:").grid(row=1, column=0, sticky=tk.W, padx=10, pady=5)
        self.x_entry = ttk.Entry(self.dialog, width=20)
        self.x_entry.grid(row=1, column=1, padx=10, pady=5)
        
        ttk.Label(self.dialog, text="Y 좌표:").grid(row=2, column=0, sticky=tk.W, padx=10, pady=5)
        self.y_entry = ttk.Entry(self.dialog, width=20)
        self.y_entry.grid(row=2, column=1, padx=10, pady=5)
        
        ttk.Label(self.dialog, text="Yaw 각도:").grid(row=3, column=0, sticky=tk.W, padx=10, pady=5)
        self.yaw_entry = ttk.Entry(self.dialog, width=20)
        self.yaw_entry.insert(0, "0.0")
        self.yaw_entry.grid(row=3, column=1, padx=10, pady=5)
        
        # 버튼들
        button_frame = ttk.Frame(self.dialog)
        button_frame.grid(row=4, column=0, columnspan=2, pady=20)
        
        ttk.Button(button_frame, text="저장", command=self.save).grid(row=0, column=0, padx=5)
        ttk.Button(button_frame, text="취소", command=self.cancel).grid(row=0, column=1, padx=5)
        
        # 포커스 설정
        self.name_entry.focus()
        
        # 엔터 키 바인딩
        self.dialog.bind('<Return>', lambda e: self.save())
        
    def save(self):
        """저장 버튼 클릭"""
        try:
            name = self.name_entry.get().strip()
            x = float(self.x_entry.get())
            y = float(self.y_entry.get())
            yaw = float(self.yaw_entry.get())
            
            if name:
                self.result = (name, x, y, yaw)
                self.dialog.destroy()
            else:
                messagebox.showerror("오류", "위치 이름을 입력하세요.")
        except ValueError:
            messagebox.showerror("오류", "올바른 숫자를 입력하세요.")
            
    def cancel(self):
        """취소 버튼 클릭"""
        self.dialog.destroy()

def main(args=None):
    """메인 함수"""
    rclpy.init(args=args)
    
    root = tk.Tk()
    app = LocationManagerGUI(root)
    
    # 종료 이벤트 처리
    root.protocol("WM_DELETE_WINDOW", app.on_closing)
    
    # GUI 실행
    root.mainloop()

if __name__ == "__main__":
    main()
