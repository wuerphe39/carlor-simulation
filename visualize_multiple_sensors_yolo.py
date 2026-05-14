#!/usr/bin/env python

"""
Multiple sensors visualization with YOLOv8 object detection on front/left/right cameras.

Grid layout (2x3):
  [0,0] LEFT  camera + YOLO  |  [0,1] FRONT camera + YOLO  |  [0,2] RIGHT camera + YOLO
  [1,0] LiDAR (2D top-view)  |  [1,1] REAR  camera          |  [1,2] Semantic LiDAR
"""

import carla
import argparse
import random
import time
import threading
import collections
import numpy as np

try:
    import pygame
    from pygame.locals import K_ESCAPE
    from pygame.locals import K_q
except ImportError:
    raise RuntimeError('cannot import pygame, make sure pygame package is installed')

# ==============================================================================
# -- 공유 YOLO 모델 (한 번만 로드, 3개 카메라 스레드가 공유) --------------------
# ==============================================================================

_yolo_model = None
_yolo_lock = threading.Lock()

def _get_yolo():
    global _yolo_model
    if _yolo_model is None:
        from ultralytics import YOLO
        print("[YOLO] Loading YOLOv8n model...")
        _yolo_model = YOLO('yolov8n.pt')
        print("[YOLO] Model ready.")
    return _yolo_model


# ==============================================================================
# -- CustomTimer ---------------------------------------------------------------
# ==============================================================================

class CustomTimer:
    def __init__(self):
        try:
            self.timer = time.perf_counter
        except AttributeError:
            self.timer = time.time

    def time(self):
        return self.timer()


# ==============================================================================
# -- DisplayManager ------------------------------------------------------------
# ==============================================================================

class DisplayManager:
    def __init__(self, grid_size, window_size):
        pygame.init()
        pygame.font.init()
        self.display = pygame.display.set_mode(window_size, pygame.HWSURFACE | pygame.DOUBLEBUF)
        pygame.display.set_caption('CARLA Multi-Sensor + YOLOv8 Detection')
        self.grid_size = grid_size
        self.window_size = window_size
        self.sensor_list = []

    def get_window_size(self):
        return [int(self.window_size[0]), int(self.window_size[1])]

    def get_display_size(self):
        return [int(self.window_size[0] / self.grid_size[1]),
                int(self.window_size[1] / self.grid_size[0])]

    def get_display_offset(self, grid_pos):
        ds = self.get_display_size()
        return [int(grid_pos[1] * ds[0]), int(grid_pos[0] * ds[1])]

    def add_sensor(self, sensor):
        self.sensor_list.append(sensor)

    def render(self):
        if self.display is None:
            return
        for s in self.sensor_list:
            s.render()
        pygame.display.flip()

    def destroy(self):
        for s in self.sensor_list:
            s.destroy()

    def render_enabled(self):
        return self.display is not None


# ==============================================================================
# -- SensorManager (LiDAR / Semantic LiDAR / 일반 카메라) ---------------------
# ==============================================================================

class SensorManager:
    def __init__(self, world, display_man, sensor_type, transform, attached,
                 sensor_options, display_pos, label=''):
        self.surface = None
        self.world = world
        self.display_man = display_man
        self.display_pos = display_pos
        self.sensor_options = sensor_options
        self.label = label
        self.timer = CustomTimer()
        self.time_processing = 0.0
        self.tics_processing = 0
        self._font = pygame.font.SysFont('courier', 13, bold=True)

        self.sensor = self._init_sensor(sensor_type, transform, attached, sensor_options)
        self.display_man.add_sensor(self)

    def _init_sensor(self, sensor_type, transform, attached, sensor_options):
        ds = self.display_man.get_display_size()

        if sensor_type == 'RGBCamera':
            bp = self.world.get_blueprint_library().find('sensor.camera.rgb')
            bp.set_attribute('image_size_x', str(ds[0]))
            bp.set_attribute('image_size_y', str(ds[1]))
            for k, v in sensor_options.items():
                bp.set_attribute(k, v)
            cam = self.world.spawn_actor(bp, transform, attach_to=attached)
            cam.listen(self.save_rgb_image)
            return cam

        elif sensor_type == 'LiDAR':
            bp = self.world.get_blueprint_library().find('sensor.lidar.ray_cast')
            bp.set_attribute('range', '100')
            bp.set_attribute('dropoff_general_rate',
                             bp.get_attribute('dropoff_general_rate').recommended_values[0])
            bp.set_attribute('dropoff_intensity_limit',
                             bp.get_attribute('dropoff_intensity_limit').recommended_values[0])
            bp.set_attribute('dropoff_zero_intensity',
                             bp.get_attribute('dropoff_zero_intensity').recommended_values[0])
            for k, v in sensor_options.items():
                bp.set_attribute(k, v)
            lidar = self.world.spawn_actor(bp, transform, attach_to=attached)
            lidar.listen(self.save_lidar_image)
            return lidar

        elif sensor_type == 'SemanticLiDAR':
            bp = self.world.get_blueprint_library().find('sensor.lidar.ray_cast_semantic')
            bp.set_attribute('range', '100')
            for k, v in sensor_options.items():
                bp.set_attribute(k, v)
            lidar = self.world.spawn_actor(bp, transform, attach_to=attached)
            lidar.listen(self.save_semanticlidar_image)
            return lidar

        return None

    def save_rgb_image(self, image):
        t0 = self.timer.time()
        image.convert(carla.ColorConverter.Raw)
        array = np.frombuffer(image.raw_data, dtype=np.uint8)
        array = np.reshape(array, (image.height, image.width, 4))
        array = array[:, :, :3][:, :, ::-1]
        if self.display_man.render_enabled():
            self.surface = pygame.surfarray.make_surface(array.swapaxes(0, 1))
        self.time_processing += self.timer.time() - t0
        self.tics_processing += 1

    def save_lidar_image(self, image):
        t0 = self.timer.time()
        ds = self.display_man.get_display_size()
        lidar_range = 2.0 * float(self.sensor_options['range'])
        points = np.frombuffer(image.raw_data, dtype=np.dtype('f4'))
        points = np.reshape(points, (int(points.shape[0] / 4), 4))
        lidar_data = np.array(points[:, :2])
        lidar_data *= min(ds) / lidar_range
        lidar_data += (0.5 * ds[0], 0.5 * ds[1])
        lidar_data = np.fabs(lidar_data).astype(np.int32)
        lidar_data = np.reshape(lidar_data, (-1, 2))
        lidar_img = np.zeros((ds[0], ds[1], 3), dtype=np.uint8)
        lidar_img[tuple(lidar_data.T)] = (255, 255, 255)
        if self.display_man.render_enabled():
            self.surface = pygame.surfarray.make_surface(lidar_img)
        self.time_processing += self.timer.time() - t0
        self.tics_processing += 1

    def save_semanticlidar_image(self, image):
        t0 = self.timer.time()
        ds = self.display_man.get_display_size()
        lidar_range = 2.0 * float(self.sensor_options['range'])
        points = np.frombuffer(image.raw_data, dtype=np.dtype('f4'))
        points = np.reshape(points, (int(points.shape[0] / 6), 6))
        lidar_data = np.array(points[:, :2])
        lidar_data *= min(ds) / lidar_range
        lidar_data += (0.5 * ds[0], 0.5 * ds[1])
        lidar_data = np.fabs(lidar_data).astype(np.int32)
        lidar_data = np.reshape(lidar_data, (-1, 2))
        lidar_img = np.zeros((ds[0], ds[1], 3), dtype=np.uint8)
        lidar_img[tuple(lidar_data.T)] = (255, 255, 255)
        if self.display_man.render_enabled():
            self.surface = pygame.surfarray.make_surface(lidar_img)
        self.time_processing += self.timer.time() - t0
        self.tics_processing += 1

    def render(self):
        if self.surface is not None:
            offset = self.display_man.get_display_offset(self.display_pos)
            self.display_man.display.blit(self.surface, offset)
            if self.label:
                lbl = self._font.render(self.label, True, (200, 200, 200))
                self.display_man.display.blit(lbl, (offset[0] + 6, offset[1] + 4))

    def destroy(self):
        if self.sensor:
            self.sensor.destroy()


# ==============================================================================
# -- DetectionSensorManager (YOLOv8 적용 카메라) -------------------------------
# ==============================================================================

class DetectionSensorManager(SensorManager):
    """RGB 카메라 + YOLOv8 백그라운드 검출. SensorManager를 상속."""

    def __init__(self, world, display_man, transform, attached, display_pos, label):
        self._raw_frame = None
        self._det_surface = None
        self._frame_lock = threading.Lock()
        self._det_lock = threading.Lock()
        self._running = True
        self._det_times = collections.deque(maxlen=20)
        self._det_count = 0
        self._det_fps = 0.0

        # 부모 init (RGBCamera 스폰 + display_man 등록)
        super().__init__(world, display_man, 'RGBCamera', transform, attached,
                         {}, display_pos, label=label)

        # YOLO 모델 로드 (최초 1회)
        _get_yolo()

        # 검출 백그라운드 스레드 시작
        self._thread = threading.Thread(target=self._detect_loop, daemon=True)
        self._thread.start()

    # 부모의 save_rgb_image 오버라이드
    def save_rgb_image(self, image):
        image.convert(carla.ColorConverter.Raw)
        array = np.frombuffer(image.raw_data, dtype=np.uint8)
        array = np.reshape(array, (image.height, image.width, 4))
        rgb = array[:, :, :3][:, :, ::-1].copy()
        with self._frame_lock:
            self._raw_frame = rgb
        # 원본도 surface에 저장 (검출 결과 나오기 전 fallback)
        if self.display_man.render_enabled():
            self.surface = pygame.surfarray.make_surface(rgb.swapaxes(0, 1))

    def _detect_loop(self):
        model = _get_yolo()
        while self._running:
            with self._frame_lock:
                frame = self._raw_frame
            if frame is None:
                time.sleep(0.03)
                continue

            t0 = time.time()
            with _yolo_lock:
                results = model(frame, verbose=False)[0]
            elapsed = time.time() - t0

            det_rgb = results.plot()[:, :, ::-1]  # BGR → RGB
            self._det_times.append(elapsed)
            self._det_fps = 1.0 / (sum(self._det_times) / len(self._det_times))
            self._det_count = len(results.boxes)

            det_surf = pygame.surfarray.make_surface(det_rgb.swapaxes(0, 1))
            with self._det_lock:
                self._det_surface = det_surf

            time.sleep(0.01)

    def render(self):
        with self._det_lock:
            det_surf = self._det_surface

        surf = det_surf if det_surf is not None else self.surface
        if surf is None:
            return

        offset = self.display_man.get_display_offset(self.display_pos)
        self.display_man.display.blit(surf, offset)

        # 테두리: 검출 활성=초록, 로딩중=회색
        ds = self.display_man.get_display_size()
        active = det_surf is not None
        color = (0, 220, 80) if active else (140, 140, 140)
        pygame.draw.rect(self.display_man.display, color,
                         (offset[0], offset[1], ds[0], ds[1]), 2)

        # 레이블
        status = 'DET' if active else '...'
        lbl = self._font.render(f'{self.label}  {status}', True, color)
        self.display_man.display.blit(lbl, (offset[0] + 6, offset[1] + 4))

        # 검출 정보 (객체 수, FPS)
        if active:
            info = self._font.render(
                f'{self._det_count} obj  {self._det_fps:.1f}fps',
                True, (0, 220, 80))
            self.display_man.display.blit(info, (offset[0] + 6, offset[1] + ds[1] - 20))

    def destroy(self):
        self._running = False
        super().destroy()


# ==============================================================================
# -- run_simulation ------------------------------------------------------------
# ==============================================================================

def run_simulation(args, client):
    display_manager = None
    vehicle_list = []
    timer = CustomTimer()

    try:
        world = client.get_world()
        original_settings = world.get_settings()

        if args.sync:
            tm = client.get_trafficmanager(8000)
            settings = world.get_settings()
            tm.set_synchronous_mode(True)
            settings.synchronous_mode = True
            settings.fixed_delta_seconds = 0.05
            world.apply_settings(settings)

        # 차량 스폰
        bp = world.get_blueprint_library().filter('charger_2020')[0]
        vehicle = world.spawn_actor(bp, random.choice(world.get_map().get_spawn_points()))
        vehicle_list.append(vehicle)
        vehicle.set_autopilot(True)

        # 2×3 그리드, 1280×720 창
        display_manager = DisplayManager(grid_size=[2, 3], window_size=[args.width, args.height])

        # ── 상단 행: 전/좌/우 카메라 + YOLO ─────────────────────────────────
        DetectionSensorManager(
            world, display_manager,
            carla.Transform(carla.Location(x=0, z=2.4), carla.Rotation(yaw=-90)),
            vehicle, display_pos=[0, 0], label='LEFT')

        DetectionSensorManager(
            world, display_manager,
            carla.Transform(carla.Location(x=0, z=2.4), carla.Rotation(yaw=0)),
            vehicle, display_pos=[0, 1], label='FRONT')

        DetectionSensorManager(
            world, display_manager,
            carla.Transform(carla.Location(x=0, z=2.4), carla.Rotation(yaw=+90)),
            vehicle, display_pos=[0, 2], label='RIGHT')

        # ── 하단 행: LiDAR / 후방 카메라 / Semantic LiDAR ───────────────────
        SensorManager(
            world, display_manager, 'LiDAR',
            carla.Transform(carla.Location(x=0, z=2.4)),
            vehicle,
            {'channels': '64', 'range': '100',
             'points_per_second': '250000', 'rotation_frequency': '20'},
            display_pos=[1, 0], label='LiDAR')

        SensorManager(
            world, display_manager, 'RGBCamera',
            carla.Transform(carla.Location(x=0, z=2.4), carla.Rotation(yaw=180)),
            vehicle, {}, display_pos=[1, 1], label='REAR')

        SensorManager(
            world, display_manager, 'SemanticLiDAR',
            carla.Transform(carla.Location(x=0, z=2.4)),
            vehicle,
            {'channels': '64', 'range': '100',
             'points_per_second': '100000', 'rotation_frequency': '20'},
            display_pos=[1, 2], label='Semantic LiDAR')

        # ── 메인 루프 ─────────────────────────────────────────────────────────
        call_exit = False
        while True:
            if args.sync:
                world.tick()
            else:
                world.wait_for_tick()

            display_manager.render()

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    call_exit = True
                elif event.type == pygame.KEYDOWN:
                    if event.key == K_ESCAPE or event.key == K_q:
                        call_exit = True
            if call_exit:
                break

    finally:
        if display_manager:
            display_manager.destroy()
        client.apply_batch([carla.command.DestroyActor(x) for x in vehicle_list])
        world.apply_settings(original_settings)


# ==============================================================================
# -- main() --------------------------------------------------------------------
# ==============================================================================

def main():
    argparser = argparse.ArgumentParser(
        description='CARLA Multi-Sensor Viewer with YOLOv8 Detection')
    argparser.add_argument('--host', metavar='H', default='127.0.0.1')
    argparser.add_argument('-p', '--port', metavar='P', default=2000, type=int)
    argparser.add_argument('--sync', action='store_true', default=True)
    argparser.add_argument('--async', dest='sync', action='store_false')
    argparser.add_argument('--res', metavar='WIDTHxHEIGHT', default='1280x720')

    args = argparser.parse_args()
    args.width, args.height = [int(x) for x in args.res.split('x')]

    try:
        client = carla.Client(args.host, args.port)
        client.set_timeout(10.0)
        run_simulation(args, client)
    except KeyboardInterrupt:
        print('\nCancelled by user. Bye!')


if __name__ == '__main__':
    main()
