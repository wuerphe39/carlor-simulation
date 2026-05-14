#!/usr/bin/env python
"""
CARLA 0.9.16 - 간단한 예제 스크립트
- 차량 스폰 + 오토파일럿
- 3인칭 카메라로 차량 추적 (pygame 창)
- 30초 주행 후 자동 종료
"""

import carla
import random
import time
import numpy as np

try:
    import pygame
except ImportError:
    raise RuntimeError('pygame 패키지가 필요합니다: pip install pygame')

WIDTH, HEIGHT = 1280, 720


def main():
    client   = None
    vehicle  = None
    camera   = None
    pygame.init()
    display  = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption('CARLA - 자율주행 예제')
    font     = pygame.font.SysFont('Arial', 20)
    clock    = pygame.time.Clock()

    try:
        # 1. 서버 접속
        print("[1] CARLA 서버 접속 중... (localhost:2000)")
        client = carla.Client('localhost', 2000)
        client.set_timeout(10.0)

        world = client.get_world()
        print(f"[2] 현재 맵: {world.get_map().name}")

        # 2. 날씨
        world.set_weather(carla.WeatherParameters.ClearNoon)
        print("[3] 날씨: ClearNoon")

        # 3. 차량 스폰
        bp_lib     = world.get_blueprint_library()
        vehicle_bp = bp_lib.find('vehicle.tesla.model3')
        spawn_point = random.choice(world.get_map().get_spawn_points())
        vehicle = world.spawn_actor(vehicle_bp, spawn_point)
        print(f"[4] 차량 스폰: {vehicle_bp.id}  ID={vehicle.id}")

        # 4. 3인칭 카메라 부착
        cam_bp = bp_lib.find('sensor.camera.rgb')
        cam_bp.set_attribute('image_size_x', str(WIDTH))
        cam_bp.set_attribute('image_size_y', str(HEIGHT))
        cam_bp.set_attribute('fov', '90')

        # 차량 뒤 위쪽에 카메라 배치
        cam_transform = carla.Transform(
            carla.Location(x=-6.0, z=2.8),
            carla.Rotation(pitch=-15)
        )
        camera = world.spawn_actor(cam_bp, cam_transform, attach_to=vehicle)
        print("[5] 카메라 부착 완료")

        # 공유 이미지 버퍼
        image_surface = [None]

        def on_image(img):
            array = np.frombuffer(img.raw_data, dtype=np.uint8)
            array = array.reshape((img.height, img.width, 4))
            array = array[:, :, :3][:, :, ::-1]   # BGRA → RGB
            image_surface[0] = pygame.surfarray.make_surface(array.swapaxes(0, 1))

        camera.listen(on_image)

        # 5. 오토파일럿
        vehicle.set_autopilot(True)
        print("[6] 오토파일럿 활성화 — 30초간 주행합니다\n")

        start = time.time()
        while time.time() - start < 30:
            # pygame 이벤트 처리
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return
                if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                    return

            # 화면 그리기
            if image_surface[0] is not None:
                display.blit(image_surface[0], (0, 0))

            # HUD 오버레이
            v    = vehicle.get_velocity()
            speed = (v.x**2 + v.y**2 + v.z**2) ** 0.5 * 3.6
            elapsed = time.time() - start
            remaining = max(0, 30 - elapsed)

            lines = [
                f"속도:  {speed:5.1f} km/h",
                f"경과:  {elapsed:4.1f}s  /  남은 시간: {remaining:.0f}s",
                f"맵:    {world.get_map().name}",
                "[ESC] 종료",
            ]
            for i, text in enumerate(lines):
                surf = font.render(text, True, (255, 255, 255))
                bg   = pygame.Surface((surf.get_width() + 10, surf.get_height() + 4), pygame.SRCALPHA)
                bg.fill((0, 0, 0, 160))
                display.blit(bg,   (10, 10 + i * 28))
                display.blit(surf, (15, 12 + i * 28))

            pygame.display.flip()
            clock.tick(30)

            # 콘솔 출력 (1초마다)
            if int(elapsed) != int(elapsed - 1/30):
                loc = vehicle.get_location()
                print(f"  t={elapsed:4.1f}s | {speed:5.1f} km/h | ({loc.x:.1f}, {loc.y:.1f})")

        print("\n[완료] 예제 실행 성공!")

    except Exception as e:
        print(f"[오류] {e}")
        import traceback; traceback.print_exc()
    finally:
        print("[정리] 액터 제거 중...")
        if camera  is not None: camera.stop();  camera.destroy()
        if vehicle is not None:
            vehicle.set_autopilot(False)
            vehicle.destroy()
        pygame.quit()
        print("[정리] 완료")


if __name__ == '__main__':
    main()
