# CARLA 0.9.16 Windows 사용 가이드

## 시스템 요구사항

| 항목 | 최소 사양 | 테스트 환경 |
|------|-----------|-------------|
| GPU | DirectX 11 이상 | NVIDIA GeForce RTX 3070 (8GB) |
| NVIDIA 드라이버 | 최신 권장 | 595.71 |
| Python | 3.12 (필수) | 3.12.13 |
| OS | Windows 10/11 | Windows 11 Pro |

---

## 1. 사전 준비: DirectX End-User Runtime 설치

CARLA는 Unreal Engine 4 기반으로, Windows 11에 기본 포함되지 않은 레거시 DirectX 런타임 DLL이 필요합니다.

**필요한 DLL (누락 시 에러 발생):**
- `XAudio2_7.dll`
- `XAPOFX1_5.dll`
- `d3dx9_43.dll`
- `d3dcsx_43.dll`

**설치 방법:**

1. 아래 Microsoft 공식 페이지에서 `dxwebsetup.exe` 다운로드
   - 검색어: `DirectX End-User Runtime Web Installer`
   - URL: https://www.microsoft.com/en-us/download/details.aspx?id=35
2. `dxwebsetup.exe` 실행 후 설치 완료

> 이 단계를 건너뛰면 `CarlaUE4.exe` 실행 시 "DirectX runtime이 필요합니다" 에러가 발생합니다.

---

## 2. Python 가상환경 구성 (uv 사용)

CARLA 0.9.16은 **Python 3.12 전용** wheel을 제공합니다. 반드시 Python 3.12를 사용해야 합니다.

```
PythonAPI/carla/dist/carla-0.9.16-cp312-cp312-win_amd64.whl
```

### 가상환경 생성

```powershell
uv venv --python 3.12 E:\CARLA_Latest\.venv
```

### CARLA 패키지 설치

```powershell
uv pip install --python E:\CARLA_Latest\.venv\Scripts\python.exe `
  E:\CARLA_Latest\PythonAPI\carla\dist\carla-0.9.16-cp312-cp312-win_amd64.whl
```

### 기본 의존성 설치

```powershell
uv pip install --python E:\CARLA_Latest\.venv\Scripts\python.exe `
  -r E:\CARLA_Latest\PythonAPI\carla\requirements.txt
```

### 예제 스크립트용 추가 패키지 설치

```powershell
uv pip install --python E:\CARLA_Latest\.venv\Scripts\python.exe numpy pygame
```

---

## 3. 시뮬레이터 실행

### 서버 실행 (항상 먼저 실행)

```powershell
Start-Process "E:\CARLA_Latest\CarlaUE4.exe"
```

또는 `CarlaUE4.exe`를 더블클릭합니다.

- 첫 실행 시 셰이더 컴파일로 **2~5분** 소요될 수 있습니다.
- 도시 뷰 창이 열리면 서버 준비 완료입니다.
- 서버 창에서 **WASD + 마우스**로 카메라를 자유롭게 이동할 수 있습니다.

> Python 스크립트는 반드시 서버 실행 후에 실행해야 합니다.

---

## 4. 예제 스크립트 실행

### 차량 자동 생성 (generate_traffic.py)

도로에 자율주행 차량 N대를 생성합니다.

```powershell
Start-Process "E:\CARLA_Latest\.venv\Scripts\python.exe" `
  -ArgumentList "E:\CARLA_Latest\PythonAPI\examples\generate_traffic.py -n 80"
```

- `-n 80` : 생성할 차량 수 (기본값 30, 원하는 숫자로 변경 가능)
- 스크립트를 종료하면 차량이 모두 제거됩니다.

### 수동 운전 (manual_control.py)

3인칭 시점으로 차량을 직접 조종하는 창을 엽니다.

```powershell
Start-Process "E:\CARLA_Latest\.venv\Scripts\python.exe" `
  -ArgumentList "E:\CARLA_Latest\PythonAPI\examples\manual_control.py"
```

**조작키:**

| 키 | 동작 |
|----|------|
| `W` / `↑` | 가속 |
| `S` / `↓` | 브레이크 / 후진 |
| `A` / `←` | 좌회전 |
| `D` / `→` | 우회전 |
| `P` | 오토파일럿 토글 |
| `H` | 전체 조작키 목록 표시 |
| `ESC` | 종료 |

### 날씨 동적 변경 (dynamic_weather.py)

시간대와 날씨를 실시간으로 바꿔줍니다.

```powershell
Start-Process "E:\CARLA_Latest\.venv\Scripts\python.exe" `
  -ArgumentList "E:\CARLA_Latest\PythonAPI\examples\dynamic_weather.py"
```

### Open3D LiDAR 실시간 시각화 (open3d_lidar.py)

차량에 LiDAR 센서를 부착하고 수집된 포인트 클라우드를 **Open3D** 뷰어로 실시간 3D 시각화합니다.

**필요 패키지:**
```powershell
uv pip install --python E:\CARLA_Latest\.venv\Scripts\python.exe open3d
```

**일반 LiDAR 실행 (반사 강도 기반 색상 — Plasma 컬러맵):**
```powershell
Start-Process "E:\CARLA_Latest\.venv\Scripts\python.exe" `
  -ArgumentList "E:\CARLA_Latest\PythonAPI\examples\open3d_lidar.py"
```

**시맨틱 LiDAR 실행 (객체 종류별 색상 — CityScapes 팔레트):**
```powershell
Start-Process "E:\CARLA_Latest\.venv\Scripts\python.exe" `
  -ArgumentList "E:\CARLA_Latest\PythonAPI\examples\open3d_lidar.py --semantic"
```

**시맨틱 색상 의미:**

| 색상 | 객체 |
|------|------|
| 보라 (128,64,128) | 도로 |
| 짙은 회색 (70,70,70) | 건물 |
| 빨강 (220,20,60) | 보행자 |
| 짙은 파랑 (0,0,142) | 승용차 |
| 더 짙은 파랑 (0,0,70) | 트럭 |
| 초록 (107,142,35) | 식생 |

**Open3D 뷰어 조작:**

| 동작 | 방법 |
|------|------|
| 회전 | 마우스 왼쪽 드래그 |
| 줌 | 마우스 휠 |
| 이동 | 마우스 오른쪽 드래그 |
| 종료 | `Ctrl+C` (터미널) |

**주요 옵션:**

| 옵션 | 설명 | 기본값 |
|------|------|--------|
| `--semantic` | 시맨틱 LiDAR 사용 (객체 종류별 색상) | 비활성 |
| `--no-noise` | 노이즈/드롭오프 제거 (클린 포인트) | 비활성 |
| `--show-axis` | XYZ 좌표축 표시 | 비활성 |
| `--channels` | LiDAR 채널 수 | 64 |
| `--range` | 최대 감지 거리 (m) | 100 |
| `--points-per-second` | 초당 포인트 수 | 500,000 |

> **주의:** `open3d_lidar.py` 내 기본 타임아웃이 2초로 짧습니다. 서버 기동 직후 실행 시 연결 실패할 수 있으므로, 파일 내 `client.set_timeout(2.0)`을 `client.set_timeout(10.0)`으로 수정해 두었습니다.

---

### LiDAR → 카메라 투영 (lidar_to_camera.py)

LiDAR 포인트 클라우드를 카메라 이미지에 투영하여 PNG로 저장합니다.

```powershell
Start-Process "E:\CARLA_Latest\.venv\Scripts\python.exe" `
  -ArgumentList "E:\CARLA_Latest\PythonAPI\examples\lidar_to_camera.py"
```

- 500프레임을 처리 후 자동 종료됩니다.
- 결과 이미지: `E:\CARLA_Latest\_out\` 폴더에 PNG로 저장됩니다.
- 저장된 이미지를 영상으로 변환하려면:

```powershell
ffmpeg -framerate 20 -start_number <첫번째파일번호> `
  -i "E:/CARLA_Latest/_out/%08d.png" `
  -c:v libx264 -pix_fmt yuv420p "E:/CARLA_Latest/_out/lidar_to_camera.mp4" -y
```

---

### 멀티 센서 그리드 뷰 + YOLOv8 객체 검출 (visualize_multiple_sensors_yolo.py)

하나의 pygame 창을 **2×3 그리드**로 분할하여 전/좌/우 카메라에 YOLOv8 실시간 객체 검출을 적용하고, LiDAR 및 시맨틱 LiDAR와 함께 동시에 표시합니다.

```powershell
Start-Process "E:\CARLA_Latest\.venv\Scripts\python.exe" `
  -ArgumentList "E:\CARLA_Latest\PythonAPI\examples\visualize_multiple_sensors_yolo.py" `
  -WorkingDirectory "E:\CARLA_Latest\PythonAPI"
```

**화면 구성 (2×3 그리드, 1280×720):**
```
┌────────────┬────────────┬────────────┐
│  LEFT DET  │  FRONT DET │  RIGHT DET │  ← YOLOv8 검출 (초록 테두리)
│  N obj Xfps│  N obj Xfps│  N obj Xfps│
├────────────┼────────────┼────────────┤
│   LiDAR    │    REAR    │  Semantic  │
│  (2D 탑뷰) │   카메라    │   LiDAR   │
└────────────┴────────────┴────────────┘
```

**각 셀 표시 정보:**

| 셀 | 센서 | 내용 |
|----|------|------|
| [0,0] LEFT DET | RGB 카메라 (yaw -90°) | YOLOv8 바운딩 박스 + 클래스 + confidence |
| [0,1] FRONT DET | RGB 카메라 (yaw 0°) | YOLOv8 바운딩 박스 + 클래스 + confidence |
| [0,2] RIGHT DET | RGB 카메라 (yaw +90°) | YOLOv8 바운딩 박스 + 클래스 + confidence |
| [1,0] LiDAR | LiDAR 64ch | 2D 탑뷰 포인트 클라우드 (흰 점) |
| [1,1] REAR | RGB 카메라 (yaw 180°) | 후방 원본 영상 |
| [1,2] Semantic LiDAR | Semantic LiDAR 64ch | 2D 탑뷰 포인트 클라우드 (흰 점) |

**상태 표시:**

| 테두리 색 | 레이블 | 의미 |
|-----------|--------|------|
| 초록 | `LEFT DET` / `FRONT DET` / `RIGHT DET` | YOLO 검출 활성 |
| 회색 | `LEFT ...` / `FRONT ...` / `RIGHT ...` | 모델 로딩 중 |

**내부 구조 (코드 설계):**
```
DetectionSensorManager (SensorManager 상속)
├── RGBCamera 센서 (전/좌/우 각각 독립)
├── 백그라운드 검출 스레드 (각 카메라별 독립)
│   └── _yolo_lock (공유) → GPU 동시 접근 방지
└── _yolo_model (공유) → 모델 1개를 3개 카메라가 재사용

SensorManager (원본)
├── LiDAR
├── REAR RGB 카메라
└── Semantic LiDAR
```

**필요 패키지:**
```powershell
uv pip install --python E:\CARLA_Latest\.venv\Scripts\python.exe `
  numpy pygame ultralytics
```

**옵션:**

| 옵션 | 설명 |
|------|------|
| `--res 1920x1080` | 창 해상도 변경 (기본: 1280x720) |
| `--async` | 비동기 모드 실행 (기본: 동기 모드) |

---

## 5. 커스텀 스크립트 (직접 제작)

### 자율주행 + 좌우 카메라 PiP (automatic_control_side_cameras.py)

자율주행 차량의 좌측/우측 카메라 영상을 3인칭 뷰 위에 PiP로 표시합니다.

```powershell
Start-Process "E:\CARLA_Latest\.venv\Scripts\python.exe" `
  -ArgumentList "E:\CARLA_Latest\PythonAPI\examples\automatic_control_side_cameras.py -l" `
  -WorkingDirectory "E:\CARLA_Latest\PythonAPI"
```

**화면 구성:**
```
┌─────────────────────────────────────┐
│                                     │
│        메인 3인칭 뷰 (자율주행)       │
│                                     │
│  [LEFT 400x225]      [RIGHT 400x225]│
└─────────────────────────────────────┘
```

**옵션:**

| 옵션 | 설명 |
|------|------|
| `-l` | 목적지 도달 시 새 목적지 자동 설정 (무한 주행) |
| `-a Basic` | BasicAgent 사용 (기본: BehaviorAgent) |
| `-b aggressive` | 공격적 주행 스타일 (`cautious` / `normal` / `aggressive`) |
| `--sync` | 동기 모드 실행 |

**필요 패키지:**
```powershell
uv pip install --python E:\CARLA_Latest\.venv\Scripts\python.exe `
  numpy pygame shapely networkx
```

---

### 자율주행 + 전/좌/우 카메라 YOLOv8 객체 검출 (automatic_control_with_detection.py)

자율주행 차량의 전방/좌/우 카메라를 PiP로 표시하고, **세 카메라 모두에** YOLOv8 실시간 객체 검출을 적용합니다.

```powershell
Start-Process "E:\CARLA_Latest\.venv\Scripts\python.exe" `
  -ArgumentList "E:\CARLA_Latest\PythonAPI\examples\automatic_control_with_detection.py -l" `
  -WorkingDirectory "E:\CARLA_Latest\PythonAPI"
```

**화면 구성:**
```
┌──────────────────────────────────────────────┐
│                                              │
│           메인 3인칭 뷰 (자율주행)             │
│                                              │
│ [LEFT DET]   [FRONT DET]   [RIGHT DET]       │
│  초록테두리    초록테두리     초록테두리         │
│  N obj Xfps  N obj Xfps   N obj Xfps         │
└──────────────────────────────────────────────┘
```

**PiP 패널 정보:**

| 상태 | 테두리 색 | 레이블 |
|------|-----------|--------|
| 검출 활성 | 초록 | `LEFT DET` / `FRONT DET` / `RIGHT DET` |
| 모델 로딩 중 | 회색 | `LEFT ...` / `FRONT ...` / `RIGHT ...` |

- 바운딩 박스 + 클래스명(car, person, truck 등) + confidence 점수 표시
- 패널 하단: `N obj  XX.Xfps` (검출된 객체 수 및 검출 FPS)

**내부 구조 (코드 설계):**

```
DetectionCamera (전/좌/우 공용 클래스)
├── CARLA RGB 카메라 센서 (각 카메라별 독립)
├── 백그라운드 검출 스레드 (각 카메라별 독립)
│   └── _yolo_lock (공유) → GPU 동시 접근 방지
└── _yolo_model (공유) → 모델 1개를 3개 카메라가 재사용
```

- YOLOv8n 모델을 **최초 1회만 로드**하여 메모리 절약
- 3개의 검출 스레드가 **공유 락**을 통해 GPU 인퍼런스를 순차 실행
- 메인 스레드는 블로킹 없이 렌더링 유지 (프레임 드롭 없음)

**최초 실행 시 동작:**
1. YOLOv8n 모델 자동 다운로드 (~6MB, 최초 1회)
2. 모델 로드 완료 후 3개 카메라 모두 실시간 검출 시작

**필요 패키지:**
```powershell
uv pip install --python E:\CARLA_Latest\.venv\Scripts\python.exe `
  numpy pygame shapely networkx ultralytics
```

**옵션:**

| 옵션 | 설명 |
|------|------|
| `-l` | 목적지 도달 시 새 목적지 자동 설정 (무한 주행) |
| `-a Basic` | BasicAgent 사용 (기본: BehaviorAgent) |
| `-b aggressive` | 주행 스타일 (`cautious` / `normal` / `aggressive`) |
| `--sync` | 동기 모드 실행 |

---

## 6. 폴더 구조

```
E:\CARLA_Latest\
├── CarlaUE4.exe          # 시뮬레이터 서버 실행 파일
├── CarlaUE4\             # 시뮬레이터 리소스
├── Engine\               # Unreal Engine 바이너리
├── HDMaps\               # HD 맵 파일
├── Co-Simulation\        # 공동 시뮬레이션 관련
├── PythonAPI\
│   ├── carla\
│   │   ├── dist\
│   │   │   └── carla-0.9.16-cp312-cp312-win_amd64.whl  # Python 패키지
│   │   ├── agents\       # 자율주행 에이전트 모듈
│   │   └── requirements.txt
│   ├── examples\         # 예제 스크립트
│   │   ├── generate_traffic.py
│   │   ├── manual_control.py
│   │   ├── dynamic_weather.py
│   │   ├── lidar_to_camera.py
│   │   ├── automatic_control.py
│   │   ├── automatic_control_side_cameras.py   # 커스텀: 좌우 카메라 PiP
│   │   ├── automatic_control_with_detection.py # 커스텀: YOLOv8 전방 검출
│   │   └── ...
│   └── util\
├── .venv\                # Python 3.12 가상환경 (설치 후 생성)
└── HOW-TO-USE.md         # 이 문서
```

---

## 6. 자체 Python 스크립트 작성

가상환경의 Python을 사용하여 직접 스크립트를 작성할 수 있습니다.

```python
import carla

client = carla.Client('localhost', 2000)
client.set_timeout(10.0)

world = client.get_world()
print(world.get_map().name)
```

실행:

```powershell
E:\CARLA_Latest\.venv\Scripts\python.exe your_script.py
```

기본 포트는 **2000번**이며, 서버(`CarlaUE4.exe`)가 실행 중이어야 합니다.

---

## 트러블슈팅

| 증상 | 원인 | 해결 방법 |
|------|------|-----------|
| "DirectX runtime 필요" 에러 | 레거시 DX DLL 누락 | DirectX End-User Runtime 설치 |
| `pip install` 시 wheel 오류 | Python 버전 불일치 | Python 3.12 사용 확인 |
| Python 스크립트 연결 실패 | 서버 미실행 | `CarlaUE4.exe` 먼저 실행 |
| 첫 실행 시 검은 화면 | 셰이더 컴파일 중 | 2~5분 대기 |
| `automatic_control` 창이 바로 닫힘 | shapely / networkx 미설치 | `uv pip install shapely networkx` 실행 |
| FRONT DET 패널 회색 테두리 유지 | YOLOv8 모델 로딩 중 | 첫 실행 시 10~20초 대기 |
| YOLO 검출 속도 느림 | CPU 추론 중 | GPU(CUDA) 사용 시 자동 가속됨 (RTX 3070 지원) |
