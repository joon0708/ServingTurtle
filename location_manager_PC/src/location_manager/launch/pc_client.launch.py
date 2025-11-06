#!/usr/bin/env python3

import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node

def generate_launch_description():
    # Launch 파라미터
    use_sim_time = LaunchConfiguration('use_sim_time', default='false')
    
    return LaunchDescription([
        # Launch 파라미터 선언
        DeclareLaunchArgument(
            'use_sim_time',
            default_value='false',
            description='Use simulation (Gazebo) clock if true'),
        
        # PC 클라이언트 노드 실행
        Node(
            package='location_manager',
            executable='pc_client',
            name='location_manager_pc_client',
            output='screen',
            parameters=[{'use_sim_time': use_sim_time}],
            remappings=[
                # 필요시 토픽 리매핑
            ]
        ),
    ])
