import json
import math
import random
import struct
import sys
from pathlib import Path

import pygame

# NAIJA DRIFT - lightweight, offline Nigerian arcade racer
WIDTH, HEIGHT = 1100, 720
FPS = 60
ROAD_TOP = 175
ROAD_BOTTOM = HEIGHT + 35
APP_DIR = Path(sys.executable).resolve().parent if getattr(sys, "frozen", False) else Path(__file__).resolve().parent
SAVE_DIR = APP_DIR / "data"
SAVE_FILE = SAVE_DIR / "highscore.json"

pygame.init()
try:
    pygame.mixer.init(frequency=22050, size=-16, channels=1, buffer=512)
    AUDIO_OK = True
except pygame.error:
    AUDIO_OK = False

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("NAIJA DRIFT | Nigerian Street Racing")
clock = pygame.time.Clock()

FONT = pygame.font.SysFont("consolas", 20, bold=True)
SMALL = pygame.font.SysFont("consolas", 15, bold=True)
MED = pygame.font.SysFont("consolas", 30, bold=True)
BIG = pygame.font.SysFont("consolas", 64, bold=True)
WHITE = (245, 247, 250)
MUTED = (165, 179, 191)
GOLD = (255, 194, 55)
GREEN = (52, 220, 125)
RED = (244, 77, 77)
CYAN = (63, 218, 235)
DARK = (8, 15, 24)

def load_highscore():
    try:
        return int(json.loads(SAVE_FILE.read_text(encoding="utf-8")).get("high_score", 0))
    except (OSError, ValueError, TypeError, json.JSONDecodeError):
        return 0

def save_highscore(value):
    try:
        SAVE_DIR.mkdir(parents=True, exist_ok=True)
        SAVE_FILE.write_text(json.dumps({"high_score": int(value)}, indent=2), encoding="utf-8")
    except OSError:
        pass

def tone(frequency=440, duration=0.12, volume=0.18, slide=0):
    if not AUDIO_OK:
        return
    rate = 22050
    count = max(1, int(rate * duration))
    samples = bytearray()
    for i in range(count):
        t = i / rate
        freq = max(40, frequency + slide * t)
        envelope = min(1.0, i / 180) * min(1.0, (count - i) / 500)
        sample = int(32767 * volume * envelope * math.sin(2 * math.pi * freq * t))
        samples.extend(struct.pack("<h", sample))
    try:
        pygame.mixer.Sound(buffer=bytes(samples)).play()
    except pygame.error:
        pass

def text(surface, value, font, color, pos, center=False):
    image = font.render(str(value), True, color)
    rect = image.get_rect()
    if center:
        rect.center = pos
    else:
        rect.topleft = pos
    surface.blit(image, rect)
    return rect

def lerp(a, b, t):
    return a + (b - a) * t

def road_edges(y):
    t = max(0.0, min(1.0, (y - ROAD_TOP) / (ROAD_BOTTOM - ROAD_TOP)))
    half = lerp(95, 475, t)
    return WIDTH / 2 - half, WIDTH / 2 + half

def road_x(lane, y):
    left, right = road_edges(y)
    return left + (lane + 0.5) * (right - left) / 4

def draw_gradient(surface, top, bottom):
    for y in range(HEIGHT):
        t = y / HEIGHT
        c = tuple(int(lerp(top[i], bottom[i], t)) for i in range(3))
        pygame.draw.line(surface, c, (0, y), (WIDTH, y))

BACKGROUND_CACHE = {}

def draw_background(surface, night, distance, weather=False):
    # The skyline and sky are static, so render them once for smooth play on
    # modest laptops instead of redrawing hundreds of gradient lines each frame.
    key = bool(night)
    cached = BACKGROUND_CACHE.get(key)
    if cached is not None:
        surface.blit(cached, (0, 0))
        return
    layer = pygame.Surface((WIDTH, HEIGHT))
    if night:
        draw_gradient(layer, (8, 15, 38), (35, 47, 59))
        sun_color = (222, 230, 255)
    else:
        draw_gradient(layer, (63, 163, 220), (220, 183, 115))
        sun_color = (255, 224, 147)
    pygame.draw.circle(layer, sun_color, (870, 105), 34 if not night else 22)
    skyline_rng = random.Random(19)
    for i in range(24):
        x = i * 49 - 12
        h = skyline_rng.randint(38, 105)
        col = (25, 48, 65) if night else (104, 119, 119)
        pygame.draw.rect(layer, col, (x, ROAD_TOP - h, skyline_rng.randint(28, 43), h))
        if night:
            for wy in range(ROAD_TOP - h + 8, ROAD_TOP - 7, 17):
                pygame.draw.rect(layer, (255, 205, 91), (x + 8, wy, 3, 5))
    pygame.draw.rect(layer, (30, 83, 56) if not night else (15, 45, 43),
                     (0, ROAD_TOP, WIDTH, HEIGHT - ROAD_TOP))
    for x in (48, 1015):
        base_y = ROAD_TOP + 50
        pygame.draw.line(layer, (20, 58, 43), (x, base_y), (x + 4, base_y - 85), 7)
        for angle in (-150, -115, -80, -45, -10):
            end_x = x + 4 + math.cos(math.radians(angle)) * 43
            end_y = base_y - 85 + math.sin(math.radians(angle)) * 24
            pygame.draw.line(layer, (24, 73, 48), (x + 4, base_y - 85), (end_x, end_y), 5)
    BACKGROUND_CACHE[key] = layer
    surface.blit(layer, (0, 0))
def draw_road(surface, distance, night):
    left_top, right_top = road_edges(ROAD_TOP)
    left_bottom, right_bottom = road_edges(HEIGHT)
    pygame.draw.polygon(surface, (48, 52, 57), [(left_top, ROAD_TOP), (right_top, ROAD_TOP),
                                                (right_bottom, HEIGHT), (left_bottom, HEIGHT)])
    # shoulders and alternating curb blocks
    pygame.draw.polygon(surface, (225, 225, 212), [(left_top-7, ROAD_TOP), (left_top, ROAD_TOP),
                                                    (left_bottom, HEIGHT), (left_bottom-15, HEIGHT)])
    pygame.draw.polygon(surface, (225, 225, 212), [(right_top, ROAD_TOP), (right_top+7, ROAD_TOP),
                                                    (right_bottom+15, HEIGHT), (right_bottom, HEIGHT)])
    for y in range(ROAD_TOP, HEIGHT, 22):
        t = (y - ROAD_TOP) / (HEIGHT - ROAD_TOP)
        l, r = road_edges(y)
        width = int(2 + 8 * t)
        col = (248, 198, 65) if int((y + distance * 0.8) / 32) % 2 == 0 else (230, 236, 225)
        pygame.draw.line(surface, col, (int(l-5), y), (int(l-5), y+17), width)
        pygame.draw.line(surface, col, (int(r+5), y), (int(r+5), y+17), width)
    # lane markings, animated toward player
    for lane in range(1, 4):
        for n in range(13):
            y = ROAD_TOP + ((n * 62 + distance * 0.9) % (HEIGHT - ROAD_TOP))
            t = (y - ROAD_TOP) / (HEIGHT - ROAD_TOP)
            x = road_edges(y)[0] + lane * (road_edges(y)[1] - road_edges(y)[0]) / 4
            dash_h = int(7 + t * 25)
            dash_w = max(2, int(2 + t * 4))
            pygame.draw.rect(surface, (206, 210, 204), (int(x-dash_w/2), int(y), dash_w, dash_h))
    # subtle road sheen
    if night:
        pygame.draw.line(surface, (70, 82, 93), (WIDTH//2, ROAD_TOP), (WIDTH//2, HEIGHT), 2)

def draw_vehicle(surface, x, y, kind, scale=1.0, color=None, headlights=False):
    sizes = {
        "car": (42, 72), "danfo": (48, 86), "keke": (39, 65),
        "okada": (27, 65), "trailer": (58, 112)
    }
    w, h = sizes.get(kind, sizes["car"])
    w, h = int(w * scale), int(h * scale)
    if color is None:
        color = {"car": (200, 55, 48), "danfo": (244, 190, 35),
                 "keke": (28, 160, 104), "okada": (45, 55, 65),
                 "trailer": (80, 105, 145)}.get(kind, RED)
    x, y = int(x), int(y)
    if kind == "okada":
        pygame.draw.circle(surface, (18, 20, 24), (x, y+h//3), max(5, w//5))
        pygame.draw.circle(surface, (18, 20, 24), (x, y+h//2), max(5, w//5))
        pygame.draw.line(surface, color, (x, y+h//3), (x, y+h//2), max(3, w//5))
        pygame.draw.circle(surface, (255, 210, 150), (x, y+h//5), max(4, w//7))
        pygame.draw.line(surface, (28, 30, 34), (x, y+h//5), (x, y+h//3), 4)
        return
    body = pygame.Rect(x-w//2, y-h//2, w, h)
    pygame.draw.rect(surface, (10, 13, 17), body.inflate(5, 5), border_radius=max(4, int(9*scale)))
    pygame.draw.rect(surface, color, body, border_radius=max(4, int(8*scale)))
    # windshield and rear window
    glass = (34, 57, 70)
    pygame.draw.rect(surface, glass, (body.left+int(w*.16), body.top+int(h*.16),
                                      int(w*.68), int(h*.22)), border_radius=4)
    pygame.draw.rect(surface, glass, (body.left+int(w*.16), body.top+int(h*.62),
                                      int(w*.68), int(h*.16)), border_radius=4)
    # roof stripe for danfo
    if kind == "danfo":
        pygame.draw.line(surface, (255, 237, 165), (body.left+4, body.centery),
                         (body.right-4, body.centery), max(2, int(4*scale)))
        text(surface, "LAGOS", SMALL, (45, 39, 24), (body.centerx, body.centery), center=True)
    if kind == "keke":
        pygame.draw.line(surface, (235, 242, 231), (body.left+4, body.top+5),
                         (body.right-4, body.top+5), 2)
    # tail lamps / headlights
    lamp = (255, 225, 130) if headlights else (255, 70, 50)
    pygame.draw.rect(surface, lamp, (body.left+3, body.bottom-7, max(4,w//5), 4))
    pygame.draw.rect(surface, lamp, (body.right-max(4,w//5)-3, body.bottom-7, max(4,w//5), 4))
    pygame.draw.rect(surface, (255, 247, 190), (body.left+4, body.top+2, max(4,w//5), 4))
    pygame.draw.rect(surface, (255, 247, 190), (body.right-max(4,w//5)-3, body.top+2, max(4,w//5), 4))

class Traffic:
    def __init__(self, lane, kind, speed):
        self.lane = lane
        self.kind = kind
        self.y = ROAD_TOP - random.randint(30, 180)
        self.speed = speed
        self.color = random.choice([(205, 57, 53), (50, 117, 190), (224, 179, 38),
                                    (225, 225, 216), (65, 160, 105), (110, 92, 155)])
        self.passed = False

    def update(self, dt, speed):
        self.y += (self.speed + speed * 0.42) * dt

    def draw(self, surface, night):
        t = max(.18, min(1.0, (self.y - ROAD_TOP) / (HEIGHT - ROAD_TOP)))
        x = road_x(self.lane, self.y)
        draw_vehicle(surface, x, self.y, self.kind, .38 + .72*t, self.color, night)

class Coin:
    def __init__(self, lane):
        self.lane = lane
        self.y = ROAD_TOP - random.randint(60, 250)
        self.spin = random.random() * 6

    def update(self, dt, speed):
        self.y += speed * .85 * dt
        self.spin += dt * 8

    def draw(self, surface):
        x = int(road_x(self.lane, self.y))
        r = max(4, int(11 * max(.35, (self.y-ROAD_TOP)/(HEIGHT-ROAD_TOP))))
        pygame.draw.circle(surface, (255, 185, 35), (x, int(self.y)), r)
        pygame.draw.circle(surface, (255, 231, 123), (x, int(self.y)), max(2, r-4), 2)
        text(surface, "N", SMALL, (111, 67, 8), (x, int(self.y)), center=True)

class Game:
    def __init__(self):
        self.highscore = load_highscore()
        self.state = "menu"
        self.sound = True
        self.reset()

    def reset(self):
        self.player_lane = 1.5
        self.player_x = WIDTH / 2
        self.player_y = HEIGHT - 125
        self.speed = 0
        self.max_speed = 255
        self.distance = 0
        self.score = 0
        self.coins = 0
        self.lives = 3
        self.level = 1
        self.traffic = []
        self.pickups = []
        self.spawn_timer = .7
        self.coin_timer = 2.0
        self.invincible = 0
        self.crash_flash = 0
        self.nitro = 100
        self.nitro_active = False
        self.elapsed = 0
        self.shake = 0
        self.particles = []
        self.last_score_saved = False
        self.camera_mode = 0  # 0 = normal car, 1 = big car, 2 = first-person (car hidden)

    def play_tone(self, freq, dur=.1, vol=.16, slide=0):
        if self.sound:
            tone(freq, dur, vol, slide)

    def spawn_traffic(self):
        lanes = list(range(4))
        lane = random.choice(lanes)
        kind = random.choices(["car", "danfo", "keke", "okada", "trailer"],
                              weights=[35, 28, 15, 15, 7])[0]
        self.traffic.append(Traffic(lane, kind, random.uniform(70, 125)))

    def crash(self):
        if self.invincible > 0:
            return
        self.lives -= 1
        self.invincible = 1.65
        self.crash_flash = .5
        self.shake = .35
        self.speed *= .48
        self.play_tone(120, .35, .28, -180)
        for _ in range(22):
            self.particles.append([self.player_x, self.player_y, random.uniform(-150,150),
                                   random.uniform(-180,100), random.uniform(.25,.7)])
        if self.lives <= 0:
            self.state = "gameover"
            self.save_result()

    def save_result(self):
        if not self.last_score_saved:
            if self.score > self.highscore:
                self.highscore = self.score
                save_highscore(self.highscore)
            self.last_score_saved = True

    def update(self, dt, keys):
        if self.state != "playing":
            return
        self.elapsed += dt
        self.level = 1 + int(self.distance // 850)
        night = self.level >= 4
        # Arrow-key driving: UP accelerates, DOWN reverses.
        if keys[pygame.K_UP]:
            if self.speed < 0:
                self.speed = min(0, self.speed + 240*dt)
            else:
                self.speed = min(self.max_speed, self.speed + 145*dt)
        elif keys[pygame.K_DOWN]:
            if self.speed > 0:
                self.speed = max(0, self.speed - 260*dt)
            else:
                self.speed = max(-90, self.speed - 120*dt)
        elif self.speed > 0:
            self.speed = max(0, self.speed - 12*dt)
        elif self.speed < 0:
            self.speed = min(0, self.speed + 12*dt)
        self.nitro_active = (keys[pygame.K_SPACE] and self.nitro > 0 and self.speed > 80)
        if self.nitro_active:
            self.speed = min(340, self.speed + 210*dt)
            self.nitro = max(0, self.nitro - 34*dt)
        else:
            self.nitro = min(100, self.nitro + 8*dt)
        steer = 0
        if keys[pygame.K_a] or keys[pygame.K_LEFT]:
            steer -= 1
        if keys[pygame.K_d] or keys[pygame.K_RIGHT]:
            steer += 1
        self.player_x += steer * (330 + self.speed*.38) * dt
        left, right = road_edges(self.player_y)
        if self.player_x < left+30 or self.player_x > right-30:
            self.speed = max(60, self.speed-95*dt)
            self.score = max(0, self.score-1)
        self.player_x = max(55, min(WIDTH-55, self.player_x))
        self.distance = max(0, self.distance + self.speed * dt * .085)
        self.score += int(max(0, self.speed) * dt * .12)
        self.spawn_timer -= dt
        if self.spawn_timer <= 0:
            self.spawn_traffic()
            self.spawn_timer = max(.42, 1.15 - self.level*.055) * random.uniform(.72, 1.2)
        self.coin_timer -= dt
        if self.coin_timer <= 0:
            self.pickups.append(Coin(random.randrange(4)))
            self.coin_timer = random.uniform(1.7, 3.0)
        for vehicle in self.traffic[:]:
            vehicle.update(dt, self.speed)
            if vehicle.y > HEIGHT+100:
                self.traffic.remove(vehicle)
                if not vehicle.passed:
                    self.score += 15
                    vehicle.passed = True
            else:
                scale = .38 + .72*max(.18, min(1, (vehicle.y-ROAD_TOP)/(HEIGHT-ROAD_TOP)))
                vw = {"car":42,"danfo":48,"keke":39,"okada":27,"trailer":58}.get(vehicle.kind,42)*scale
                vh = {"car":72,"danfo":86,"keke":65,"okada":65,"trailer":112}.get(vehicle.kind,72)*scale
                if self.invincible <= 0 and abs(vehicle.y-self.player_y) < (vh+72)/2 and abs(road_x(vehicle.lane, vehicle.y)-self.player_x) < (vw+43)/2:
                    self.crash()
                    if self.state != "playing":
                        break
        for coin in self.pickups[:]:
            coin.update(dt, self.speed)
            if abs(coin.y-self.player_y) < 34 and abs(road_x(coin.lane, coin.y)-self.player_x) < 34:
                self.pickups.remove(coin)
                self.coins += 1
                self.score += 100
                self.play_tone(880, .1, .16, 250)
            elif coin.y > HEIGHT+30:
                self.pickups.remove(coin)
        self.invincible = max(0, self.invincible-dt)
        self.crash_flash = max(0, self.crash_flash-dt)
        self.shake = max(0, self.shake-dt)
        for p in self.particles[:]:
            p[0] += p[2]*dt
            p[1] += p[3]*dt
            p[4] -= dt
            if p[4] <= 0:
                self.particles.remove(p)

    def draw_hud(self, surface):
        pygame.draw.rect(surface, (8, 15, 24), (0, 0, WIDTH, 78))
        pygame.draw.line(surface, (54, 75, 89), (0, 77), (WIDTH, 77), 2)
        text(surface, "NAIJA", MED, GOLD, (22, 13))
        text(surface, "DRIFT", MED, WHITE, (126, 13))
        text(surface, f"SCORE  {self.score:07d}", FONT, WHITE, (330, 25))
        text(surface, f"BEST  {self.highscore:07d}", SMALL, MUTED, (332, 52))
        text(surface, f"LEVEL {self.level}", FONT, CYAN, (555, 25))
        text(surface, f"COINS {self.coins}", FONT, GOLD, (700, 25))
        text(surface, f"LIVES {'♥ ' * self.lives}", FONT, RED, (855, 25))
        # speedometer
        pygame.draw.circle(surface, (27, 39, 49), (1030, 38), 29)
        pygame.draw.circle(surface, CYAN, (1030, 38), 29, 2)
        text(surface, str(int(self.speed)), SMALL, WHITE, (1030, 33), center=True)
        text(surface, "KM/H", SMALL, MUTED, (1030, 54), center=True)
        # nitro bar
        pygame.draw.rect(surface, (40, 53, 65), (22, 91, 132, 9), border_radius=4)
        pygame.draw.rect(surface, CYAN, (22, 91, int(132*self.nitro/100), 9), border_radius=4)
        text(surface, "NITRO", SMALL, CYAN, (22, 104))
        if self.nitro_active:
            text(surface, "BOOST!", FONT, GOLD, (WIDTH//2, 100), center=True)

    def draw(self):
        night = self.level >= 4
        draw_background(screen, night, self.distance)
        draw_road(screen, self.distance, night)
        # roadside signs
        for side_x in (38, WIDTH-38):
            pygame.draw.line(screen, (42, 47, 45), (side_x, ROAD_TOP+20), (side_x, ROAD_TOP+85), 4)
            pygame.draw.rect(screen, (245, 202, 65), (side_x-24, ROAD_TOP+17, 48, 26), border_radius=3)
            text(screen, "LAGOS", SMALL, (37, 40, 37), (side_x, ROAD_TOP+22), center=True)
        # far traffic first, then closer traffic
        for vehicle in sorted(self.traffic, key=lambda item: item.y):
            vehicle.draw(screen, night)
        for coin in self.pickups:
            coin.draw(screen)
        # player car with crash shield
        if self.invincible <= 0 or int(self.elapsed*12) % 2 == 0:
            if self.invincible > 0:
                pygame.draw.circle(screen, GREEN, (int(self.player_x), self.player_y), 54, 3)
            if night:
                pygame.draw.polygon(screen, (75, 85, 108), [(self.player_x-25, self.player_y-70),
                    (self.player_x+25, self.player_y-70), (self.player_x+95, ROAD_TOP),
                    (self.player_x-95, ROAD_TOP)])
            if self.camera_mode != 2:
                car_scale = 1.12 if self.camera_mode == 0 else 1.65
                draw_vehicle(screen, self.player_x, self.player_y, "car", car_scale, (28, 147, 205), night)
        for p in self.particles:
            pygame.draw.circle(screen, GOLD, (int(p[0]), int(p[1])), max(1, int(p[4]*7)))
        self.draw_hud(screen)
        text(screen, "←/→ STEER   ↑ ACCELERATE   ↓ REVERSE   C CAMERA   SPACE NITRO   H HORN   P PAUSE",
             SMALL, (219, 225, 228), (WIDTH//2, HEIGHT-22), center=True)
        if self.crash_flash > 0:
            overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            overlay.fill((255, 40, 25, int(65*self.crash_flash/.5)))
            screen.blit(overlay, (0, 0))
        if self.state == "paused":
            self.overlay("PAUSED", "Press P or ESC to continue")
        if self.shake > 0:
            # screen shake is intentionally subtle
            pass

    def overlay(self, heading, subtitle):
        veil = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        veil.fill((3, 8, 15, 190))
        screen.blit(veil, (0, 0))
        text(screen, heading, BIG, GOLD, (WIDTH//2, HEIGHT//2-45), center=True)
        text(screen, subtitle, FONT, WHITE, (WIDTH//2, HEIGHT//2+25), center=True)

    def draw_menu(self):
        draw_background(screen, False, 0)
        draw_road(screen, 0, False)
        draw_vehicle(screen, WIDTH//2-115, HEIGHT-175, "danfo", 1.45)
        draw_vehicle(screen, WIDTH//2+5, HEIGHT-150, "car", 1.5, (30, 145, 207))
        draw_vehicle(screen, WIDTH//2+125, HEIGHT-175, "keke", 1.45)
        veil = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        veil.fill((4, 10, 19, 165))
        screen.blit(veil, (0, 0))
        text(screen, "NAIJA", BIG, GOLD, (WIDTH//2, 145), center=True)
        text(screen, "DRIFT", BIG, WHITE, (WIDTH//2, 215), center=True)
        text(screen, "NIGERIAN STREET RACING", FONT, CYAN, (WIDTH//2, 270), center=True)
        text(screen, "Dodge the traffic. Collect the Naira. Own the road.", FONT, WHITE,
             (WIDTH//2, 325), center=True)
        pygame.draw.rect(screen, (21, 122, 88), (WIDTH//2-125, 390, 250, 58), border_radius=10)
        text(screen, "PRESS ENTER TO DRIVE", FONT, WHITE, (WIDTH//2, 419), center=True)
        text(screen, f"PERSONAL BEST  {self.highscore:07d}", SMALL, GOLD,
             (WIDTH//2, 480), center=True)
        text(screen, "←/→ STEER  •  ↑ ACCELERATE  •  ↓ REVERSE  •  C CAMERA  •  SPACE NITRO",
             SMALL, MUTED, (WIDTH//2, 535), center=True)
        text(screen, "A GREAT MEDIA ENTERPRISE GAME", SMALL, (175, 190, 198),
             (WIDTH//2, 665), center=True)

    def draw_gameover(self):
        self.draw()
        self.overlay("GAME OVER", f"Score: {self.score}   Coins: {self.coins}   Best: {self.highscore}")
        text(screen, "Press ENTER to race again  |  ESC to quit", FONT, WHITE,
             (WIDTH//2, HEIGHT//2+75), center=True)

game = Game()
running = True
while running:
    dt = min(clock.tick(FPS) / 1000.0, 0.04)
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                if game.state == "playing":
                    game.state = "paused"
                elif game.state == "paused":
                    game.state = "playing"
                else:
                    running = False
            elif event.key == pygame.K_RETURN:
                if game.state in ("menu", "gameover"):
                    game.reset()
                    game.state = "playing"
                    game.play_tone(520, .12, .15, 180)
            elif event.key in (pygame.K_p,):
                if game.state == "playing":
                    game.state = "paused"
                elif game.state == "paused":
                    game.state = "playing"
            elif event.key == pygame.K_c and game.state == "playing":
                game.camera_mode = (game.camera_mode + 1) % 3
            elif event.key == pygame.K_h and game.state == "playing":
                game.play_tone(420, .24, .22, -35)
            elif event.key == pygame.K_m:
                game.sound = not game.sound
                if game.sound:
                    game.play_tone(650, .1)
    keys = pygame.key.get_pressed()
    if game.state == "playing":
        game.update(dt, keys)
        game.draw()
    elif game.state == "menu":
        game.draw_menu()
    elif game.state == "paused":
        game.draw()
    elif game.state == "gameover":
        game.draw_gameover()
    pygame.display.flip()

pygame.quit()
sys.exit()
