# Location Manager PC Client

location_manager ROS2 패키지에 포함된 PC 클라이언트 프로그램입니다.

## 기능

- **실시간 위치 모니터링**: 로봇의 현재 위치를 실시간으로 표시
- **위치 관리**: 저장된 위치 목록 조회, 새 위치 저장, 위치 삭제
- **원격 제어**: PC에서 로봇을 특정 위치로 이동 명령
- **통신 로그**: ROS 통신 상태 및 메시지 로그 표시

## 설치 및 실행

### 1. 패키지 빌드

```bash
cd /path/to/your/ros2_ws
colcon build --packages-select location_manager
source install/setup.bash
```

### 2. 프로그램 실행

#### 방법 1: Launch 파일 사용
```bash
ros2 launch location_manager pc_client.launch.py
```

#### 방법 2: 직접 실행
```bash
ros2 run location_manager pc_client
```

#### 방법 3: Python 스크립트로 직접 실행
```bash
python3 src/location_manager/location_manager/pc_client.py
```

## 사용 방법

### 1. ROS 연결

1. 프로그램 실행 후 "ROS 연결" 버튼 클릭
2. 연결 상태가 "ROS 연결됨"으로 변경되면 성공

### 2. 현재 위치 확인

- "위치 새로고침" 버튼을 클릭하여 현재 로봇 위치 확인
- 실시간으로 위치 정보가 업데이트됩니다

### 3. 위치 관리

#### 저장된 위치 목록 보기
- "목록 새로고침" 버튼 클릭

#### 현재 위치 저장
1. "현재 위치 저장" 버튼 클릭
2. 저장할 위치 이름 입력

#### 수동 위치 저장
1. "수동 위치 저장" 버튼 클릭
2. 위치 이름, X, Y 좌표, Yaw 각도 입력

#### 위치로 이동
1. 저장된 위치 목록에서 이동할 위치 선택
2. "위치로 이동" 버튼 클릭

#### 위치 삭제
1. 저장된 위치 목록에서 삭제할 위치 선택
2. "위치 삭제" 버튼 클릭

## ROS 토픽

### 구독 토픽
- `/location_status`: 위치 관리자 상태 메시지
- `/integrated_status`: 통합 상태 메시지
- `/goal_location_name`: 목표 위치 이름
- `/goal_pose`: 현재 위치 정보

### 발행 토픽
- `/location_command`: 위치 관리자 명령

## 명령어

프로그램에서 사용 가능한 명령어들:

- `list`: 저장된 위치 목록 조회
- `save <name> <x> <y> [yaw]`: 새 위치 저장
- `save_here <name>`: 현재 위치 저장
- `go <name>`: 저장된 위치로 이동
- `delete <name>`: 위치 삭제
- `clear`: 모든 위치 삭제
- `status`: 상태 요청

## 문제 해결

### ROS 연결 실패
- ROS2가 실행 중인지 확인
- location_manager 패키지가 실행 중인지 확인
- ROS_MASTER_URI가 올바른지 확인

### 위치 정보가 표시되지 않음
- 로봇이 로컬라이제이션된 상태인지 확인
- TF 변환이 정상적으로 작동하는지 확인

## 파일 구조

```
location_manager/
├── location_manager/
│   ├── location_manager.py      # 기존 위치 관리자
│   ├── touch_ui.py             # 기존 터치 UI
│   └── pc_client.py            # PC 클라이언트 (새로 추가)
├── launch/
│   ├── location_manager_complete.launch.py
│   ├── location_navigation.launch.py
│   ├── touch_ui.launch.py
│   └── pc_client.launch.py     # PC 클라이언트 런치 파일 (새로 추가)
├── package.xml
├── setup.py
└── README_PC_CLIENT.md         # 이 파일
```

## 라이선스

Apache 2.0

