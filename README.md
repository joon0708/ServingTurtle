# ServingTurtle - 서빙로봇 제어 시스템

## 🎯 프로젝트 소개

이 프로젝트는 **서빙로봇을 위한 통합 제어 시스템**입니다. TurtleBot3를 기반으로 하여, 서빙 작업에 필요한 정확한 위치 제어와 안정적인 주행을 위한 시스템을 개발했습니다.

### 핵심 기능

- 🍽️ **서빙을 위한 좌표 저장 및 명령 시스템**: PC 클라이언트를 통해 테이블 위치 등 서빙 지점을 저장하고 원격으로 이동 명령 가능
- 🚗 **4륜 구동 시스템**: 표준 2륜 대비 향상된 안정성과 부드러운 주행으로 서빙 중 물건 흔들림 최소화
- 🔊 **초음파 센서 통합**: 장애물 감지 및 충돌 방지로 안전한 서빙 환경 구축

하나의 통합 시스템을 개발 편의와 모듈화를 위해 세 개의 컴포넌트로 구성했습니다:

1. **TurtleBot3 4-Wheel (ROS2 소프트웨어)** - 4륜 구동을 지원하는 ROS2 소프트웨어 스택 및 자율 주행 시스템
2. **TurtleBot3 Sonic ROS (펌웨어)** - 4륜 모터 제어 및 초음파 센서를 추가한 OpenCR 펌웨어
3. **Location Manager PC (제어 인터페이스)** - 서빙 지점 좌표 저장 및 명령이 가능한 PC 클라이언트

### 🔗 시스템 통합 구조

이 세 컴포넌트는 **ROS2 메시지 통신**을 통해 실시간으로 연동되어 동작합니다:

```
┌─────────────────────────────────────┐
│   Location Manager PC (제어 인터페이스) │
│   - 서빙 지점 좌표 저장                │
│   - 원격 이동 명령                     │
│   - 실시간 위치 모니터링               │
└──────────────┬──────────────────────┘
               │ ROS2 Topics
               │ /location_command
               │ /location_status
               ▼
┌─────────────────────────────────────┐
│   TurtleBot3 4-Wheel (라즈베리파이)    │
│   - ROS2 소프트웨어 스택              │
│   - Navigation2 (자율 주행)          │
│   - SLAM (매핑)                      │
│   - 서빙 위치 관리 시스템              │
└──────────────┬──────────────────────┘
               │ DYNAMIXEL Protocol
               │ USB Serial
               ▼
┌─────────────────────────────────────┐
│   TurtleBot3 Sonic ROS (OpenCR)      │
│   - 4륜 모터 제어                     │
│   - 초음파 센서 (좌/전/우)            │
│   - 장애물 감지 및 안전 제어          │
└─────────────────────────────────────┘
```

### ⚙️ 서빙 시스템 동작 방식

1. **초기화**: OpenCR 펌웨어가 4륜 모터와 초음파 센서를 초기화하고 센서 데이터를 ROS2로 전송
2. **환경 매핑**: ROS2 노드가 SLAM을 통해 레스토랑/카페 등 서빙 환경의 맵 생성
3. **서빙 지점 저장**: PC 클라이언트를 통해 테이블 위치 등 서빙 지점 좌표 저장
4. **서빙 명령 실행**: PC에서 저장된 위치로 이동 명령 시 Navigation2가 자동 경로 계획 및 이동
5. **안전 주행**: 초음파 센서를 통한 실시간 장애물 감지 및 충돌 방지
6. **모니터링**: PC 클라이언트에서 로봇의 현재 위치 및 상태 실시간 모니터링

---

## 📦 시스템 컴포넌트 상세

각 컴포넌트의 상세한 기능과 기술 스택입니다:

### 🤖 컴포넌트 1: TurtleBot3 4-Wheel Extended Version (ROS2 소프트웨어)

### 개요
표준 TurtleBot3의 2바퀴 차동 구동을 **4바퀴 구동 시스템으로 확장**한 버전입니다. 서빙로봇이 요구하는 안정적인 주행과 부드러운 이동을 위해 4개의 DYNAMIXEL 모터를 사용하여 향상된 안정성과 기동성을 제공합니다.

### 주요 기능
- ✅ **4바퀴 구동 시스템**: Front Left, Front Right, Rear Left, Rear Right 모터
- ✅ **ROS2 지원**: Humble, Jazzy, Rolling 브랜치 지원
- ✅ **자동 매핑 및 네비게이션**: SLAM 기반 자동 매핑 및 경로 계획
- ✅ **위치 관리 시스템**: 저장된 위치로 자동 이동
- ✅ **RFID 태그 통합**: RFID 태그를 통한 위치 매핑
- ✅ **LCD 디스플레이**: 실시간 상태 정보 표시
- ✅ **Docker 지원**: Docker 및 Docker Compose 제공

### 모터 구성
- **Front Left Motor**: ID 1
- **Front Right Motor**: ID 2
- **Rear Left Motor**: ID 3
- **Rear Right Motor**: ID 4

### 주요 패키지
- `auto_mapping_navigation`: 자동 매핑 및 네비게이션
- `location_manager`: 위치 저장 및 관리
- `rfid_location_mapper`: RFID 태그 기반 위치 매핑
- `rfid_return_navigation`: RFID 태그 복귀 네비게이션
- `rfid_tag_publisher`: RFID 태그 발행
- `lcd_controller`: LCD 디스플레이 제어
- `ultrasonic_sensor_bridge`: 초음파 센서 브릿지
- `turtlebot3_navigation2`: Navigation2 통합
- `turtlebot3_cartographer`: SLAM 매핑

### 사용 기술
- ROS2 (Humble/Jazzy/Rolling)
- Python 3
- Navigation2
- Cartographer SLAM
- DYNAMIXEL SDK
- Docker

---

### 🔊 컴포넌트 2: TurtleBot3 Sonic ROS (펌웨어)

### 개요
TurtleBot3에 **초음파 센서를 추가**하고, **4개 모터로 동작하도록 수정**한 ROS2 펌웨어입니다. 서빙 환경에서 장애물(의자, 사람 등)을 감지하고 충돌을 방지하기 위해 좌측, 전방, 우측에 초음파 센서를 설치했습니다. OpenCR 보드에서 실행되며 실시간 거리 감지와 안전 제어를 제공합니다.

### 주요 기능
- ✅ **4개 모터 지원**: Front Left, Front Right, Rear Left, Rear Right
- ✅ **초음파 센서 3개**: 좌측, 전방, 우측 거리 측정
- ✅ **RGB LED 피드백**: 초음파 센서 값에 따른 시각적 피드백
- ✅ **DYNAMIXEL Slave Protocol**: 라즈베리파이와의 통신
- ✅ **OpenManipulator 지원**: 로봇 팔 제어 및 모니터링
- ✅ **배터리 모니터링**: 전압 상태 확인 및 경고 알람

### 센서 연결
#### 초음파 센서
- **좌측 센서**: Trig: D5, Echo: D2
- **전방 센서**: Trig: D6, Echo: D3
- **우측 센서**: Trig: D7, Echo: D4

#### RGB LED
- **Red**: D9
- **Green**: D10
- **Blue**: D11

### Control Table 주소
- **모터 위치 주소**: 136, 140, 141, 142 (FL, FR, RL, RR)
- **모터 속도 주소**: 128, 132, 133, 134
- **모터 전류 주소**: 120, 124, 125, 126
- **초음파 센서 주소**: 190 (좌측), 194 (전방), 198 (우측)

### 사용 기술
- Arduino/OpenCR
- DYNAMIXEL Protocol
- C++
- HC-SR04 Ultrasonic Sensor

---

### 📍 컴포넌트 3: Location Manager PC Client (제어 인터페이스)

### 개요
**서빙을 위한 좌표 저장 및 명령이 가능한 PC 클라이언트** 프로그램입니다. 테이블 위치 등 서빙 지점의 좌표를 저장하고, 원격으로 로봇에게 이동 명령을 내릴 수 있습니다. GUI를 통해 로봇의 위치를 실시간으로 모니터링하고 관리할 수 있어 서빙 작업을 효율적으로 제어할 수 있습니다.

### 주요 기능
- ✅ **서빙 지점 좌표 저장**: 테이블 위치 등 서빙 지점의 좌표를 저장하고 관리
- ✅ **원격 이동 명령**: PC에서 저장된 서빙 지점으로 로봇 이동 명령
- ✅ **실시간 위치 모니터링**: 로봇의 현재 위치를 실시간으로 표시
- ✅ **위치 목록 관리**: 저장된 서빙 지점 목록 조회, 수정, 삭제
- ✅ **통신 로그**: ROS 통신 상태 및 메시지 로그 표시

### 사용 방법
1. ROS2 환경 설정
2. `pip install -r requirements.txt`로 의존성 설치
3. `python3 src/main.py`로 프로그램 실행

### 지원 명령어
- `list`: 저장된 위치 목록 조회
- `save <name> <x> <y> [yaw]`: 새 위치 저장
- `save_here <name>`: 현재 위치 저장
- `go <name>`: 저장된 위치로 이동
- `delete <name>`: 위치 삭제
- `clear`: 모든 위치 삭제
- `status`: 상태 요청

### ROS 토픽
#### 구독 토픽
- `/location_status`: 위치 관리자 상태 메시지
- `/integrated_status`: 통합 상태 메시지
- `/goal_location_name`: 목표 위치 이름
- `/goal_pose`: 현재 위치 정보

#### 발행 토픽
- `/location_command`: 위치 관리자 명령

### 사용 기술
- Python 3
- ROS2 (rclpy)
- GUI (tkinter 또는 PyQt)
- YAML

---

## 🛠️ 기술 스택

### 로봇 운영 체제
- **ROS2**: Humble, Jazzy, Rolling
- **Navigation2**: 자율 주행 네비게이션
- **Cartographer**: SLAM 매핑

### 프로그래밍 언어
- **Python 3**: ROS2 노드 개발, PC 클라이언트
- **C++**: 펌웨어 및 저수준 제어
- **Arduino**: OpenCR 펌웨어

### 하드웨어
- **TurtleBot3**: 로봇 플랫폼
- **DYNAMIXEL**: 모터 제어
- **OpenCR**: 마이크로컨트롤러
- **초음파 센서**: HC-SR04
- **LIDAR**: 거리 측정 센서
- **RFID 리더**: 위치 태깅

### 도구
- **Docker**: 컨테이너화
- **Git**: 버전 관리
- **YAML**: 설정 파일

---

## 🚀 통합 시스템 실행 가이드

세 컴포넌트를 통합하여 실행하는 순서입니다:

### 1단계: 펌웨어 업로드 (OpenCR)
```bash
cd turtlebot3_sonic_Ros

# Arduino IDE에서 열기
# OpenCR 보드 선택 후 업로드
# 이 단계는 한 번만 수행하면 됩니다
```

### 2단계: ROS2 소프트웨어 실행 (라즈베리파이 또는 PC)
```bash
cd turtlebot3

# Docker 사용 (권장)
docker-compose up

# 또는 수동 빌드
colcon build
source install/setup.bash

# 위치 관리 시스템 실행
ros2 launch location_manager location_manager_complete.launch.py
```

### 3단계: PC 클라이언트 실행 (별도 PC)
```bash
cd location_manager_PC

# 의존성 설치 (최초 1회)
pip install -r requirements.txt

# ROS2 환경 설정
source /opt/ros/humble/setup.bash

# PC 클라이언트 실행
python3 src/location_manager/pc_client.py
```

### 실행 순서 요약
1. ✅ OpenCR 펌웨어 업로드 (하드웨어 준비)
2. ✅ ROS2 노드 실행 (로봇 제어 시스템 시작)
3. ✅ PC 클라이언트 실행 (사용자 인터페이스)

---

## 🎯 주요 성과

1. **서빙로봇 제어 시스템 구축**: 서빙 작업에 최적화된 통합 제어 시스템 개발
2. **4바퀴 시스템 구축**: 표준 2바퀴 시스템을 4바퀴로 확장하여 서빙 시 안정성 향상 및 물건 흔들림 최소화
3. **초음파 센서 통합**: 좌/전/우 3방향 초음파 센서를 통한 장애물 감지 및 충돌 방지
4. **서빙 지점 관리 시스템**: PC 클라이언트를 통한 테이블 위치 등 서빙 지점 좌표 저장 및 원격 명령
5. **자동 네비게이션**: 저장된 서빙 지점으로 자동 경로 계획 및 이동

---

## 📚 참고 자료

### 공식 문서
- [ROBOTIS TurtleBot3 e-Manual](http://turtlebot3.robotis.com/)
- [ROS2 Documentation](https://docs.ros.org/)
- [Navigation2 Documentation](https://navigation.ros.org/)

### 관련 저장소
- [ROBOTIS-GIT/turtlebot3](https://github.com/ROBOTIS-GIT/turtlebot3)
- [ROBOTIS-GIT/DynamixelSDK](https://github.com/ROBOTIS-GIT/DynamixelSDK)

---

## 📄 라이선스

각 프로젝트는 Apache License 2.0 하에 배포됩니다.

---

## 👤 작성자

ServingTurtle

