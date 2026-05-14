# CARLA 0.9.16 설치 및 실행 자동화 스크립트
# 실행: powershell -ExecutionPolicy Bypass -File setup_and_run.ps1

$CARLA_DIR = "C:\CARLA_Latest"
$VENV_DIR  = "$CARLA_DIR\.venv"
$PYTHON    = "$VENV_DIR\Scripts\python.exe"
$WHEEL     = "$CARLA_DIR\PythonAPI\carla\dist\carla-0.9.16-cp312-cp312-win_amd64.whl"
$EXAMPLES  = "$CARLA_DIR\PythonAPI\examples"
$SCRIPTS_SRC = "C:\Users\user\Desktop\carlor simulator"

Write-Host "=== CARLA 0.9.16 설치 시작 ===" -ForegroundColor Cyan

# 1. 압축 해제 (아직 안 했을 경우)
if (-not (Test-Path "$CARLA_DIR\CarlaUE4.exe")) {
    Write-Host "[1] CARLA 압축 해제 중... (시간이 걸립니다)" -ForegroundColor Yellow
    Expand-Archive -Path "$CARLA_DIR\CARLA_0.9.16.zip" -DestinationPath $CARLA_DIR -Force
    Write-Host "[1] 압축 해제 완료" -ForegroundColor Green
} else {
    Write-Host "[1] CARLA 이미 설치됨. 건너뜀." -ForegroundColor Green
}

# 2. Python 3.12 가상환경 생성
if (-not (Test-Path $PYTHON)) {
    Write-Host "[2] 가상환경 생성 중 (Python 3.12)..." -ForegroundColor Yellow
    uv venv --python 3.12 $VENV_DIR
    Write-Host "[2] 가상환경 생성 완료" -ForegroundColor Green
} else {
    Write-Host "[2] 가상환경 이미 존재함." -ForegroundColor Green
}

# 3. CARLA 패키지 설치
Write-Host "[3] CARLA Python 패키지 설치 중..." -ForegroundColor Yellow
uv pip install --python $PYTHON $WHEEL
uv pip install --python $PYTHON -r "$CARLA_DIR\PythonAPI\carla\requirements.txt"
uv pip install --python $PYTHON numpy pygame shapely networkx ultralytics
Write-Host "[3] 패키지 설치 완료" -ForegroundColor Green

# 4. 커스텀 스크립트 복사
Write-Host "[4] 커스텀 스크립트 복사 중..." -ForegroundColor Yellow
Copy-Item "$SCRIPTS_SRC\automatic_control_side_cameras.py"   $EXAMPLES -Force
Copy-Item "$SCRIPTS_SRC\automatic_control_with_detection.py" $EXAMPLES -Force
Copy-Item "$SCRIPTS_SRC\visualize_multiple_sensors.py"        $EXAMPLES -Force
Copy-Item "$SCRIPTS_SRC\visualize_multiple_sensors_yolo.py"   $EXAMPLES -Force
Copy-Item "$SCRIPTS_SRC\simple_example.py"                    $EXAMPLES -Force
Write-Host "[4] 복사 완료" -ForegroundColor Green

Write-Host ""
Write-Host "=== 설치 완료! ===" -ForegroundColor Cyan
Write-Host ""
Write-Host "다음 순서로 실행하세요:" -ForegroundColor White
Write-Host "  1. CarlaUE4.exe 실행 (도시 뷰가 열릴 때까지 대기)" -ForegroundColor White
Write-Host "  2. 아래 명령어로 예제 실행:" -ForegroundColor White
Write-Host ""
Write-Host "  $PYTHON $EXAMPLES\simple_example.py" -ForegroundColor Yellow
Write-Host ""
