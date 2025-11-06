#!/bin/bash

# Location Manager PC Client 실행 스크립트

echo "Location Manager PC Client를 시작합니다..."

# ROS2 환경 설정
if [ -f "/opt/ros/humble/setup.bash" ]; then
    source /opt/ros/humble/setup.bash
    echo "ROS2 Humble 환경이 설정되었습니다."
elif [ -f "/opt/ros/galactic/setup.bash" ]; then
    source /opt/ros/galactic/setup.bash
    echo "ROS2 Galactic 환경이 설정되었습니다."
elif [ -f "/opt/ros/foxy/setup.bash" ]; then
    source /opt/ros/foxy/setup.bash
    echo "ROS2 Foxy 환경이 설정되었습니다."
else
    echo "ROS2 환경을 찾을 수 없습니다. 수동으로 설정해주세요."
fi

# 현재 디렉토리로 이동
cd "$(dirname "$0")"

# Python 의존성 확인
echo "Python 의존성을 확인합니다..."
python3 -c "import rclpy, tkinter" 2>/dev/null
if [ $? -ne 0 ]; then
    echo "필요한 Python 패키지가 설치되지 않았습니다."
    echo "다음 명령어로 설치해주세요:"
    echo "pip install -r requirements.txt"
    exit 1
fi

# 프로그램 실행
echo "Location Manager PC Client를 실행합니다..."
python3 src/main.py

