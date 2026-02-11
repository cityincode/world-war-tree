import pygame
import math
import random

# ── MOISTURE SENSOR ──────────────────────────────────────────
from moisture_reader import MoistureReader
sensor = MoistureReader()
sensor.start()
# ─────────────────────────────────────────────────────────────

pygame.init()
pygame.joystick.init()

screen = pygame.display.set_mode((640, 480), pygame.FULLSCREEN)
pygame.display.set_caption("World War Tree")
clock = pygame.time.Clock()

joystick = None
if pygame.joystick.get_count() > 0:
    joystick = pygame.joystick.Joystick(0)
    joystick.init()

GREEN = (135, 200, 100)
DARK_GREEN = (50, 150, 50)
ARMOR_GREEN = (34, 120, 50)
SKIN = (255, 220, 180)
RED_HAIR = (200, 50, 30)
BLACK = (0, 0, 0)
BROWN = (101, 67, 33)
LEAF_GREEN = (34, 139, 34)
TREE_BROWN = (139, 69, 19)
ORANGE = (255, 140, 0)
GRAY = (100, 100, 100)
WHITE = (255, 255, 255)
RED = (255, 0, 0)
YELLOW = (255, 255, 0)
PINK = (255, 150, 200)
PURPLE = (200, 100, 255)
BLUE = (100, 150, 255)
LIGHT_BLUE = (150, 200, 255)
LIGHT_GREEN = (180, 230, 150)
FAIRY_GLOW = (255, 255, 200)
GOLD = (255, 215, 0)
CYAN = (0, 255, 255)
MAGENTA = (255, 0, 255)

RAINBOW = [(255,0,0), (255,127,0), (255,255,0), (0,255,0), (0,0,255), (75,0,130), (148,0,211)]

# ── MOISTURE: sword glow animation counter ───────────────────
sword_glow_frame = 0
sword_drips = []  # water drip particles from powered sword
water_splashes = []  # water burst on powered sword hit
# ─────────────────────────────────────────────────────────────

def reset_game():
    global plant_boi_x, plant_boi_y, plant_boi_health, swinging, facing, hurt_timer
    global trees, bugs, rabbits, foxes, lumberjacks, spawn_timer, lumberjacks_defeated
    global explosions, score, game_state, shielding, shield_energy, boss, boss_spawned
    global death_timer, death_flower_size, fart_clouds, fairies, fairy_spawn_timer, fairy_trails
    global sword_drips
    global water_splashes

    plant_boi_x = 320
    plant_boi_y = 240
    plant_boi_health = 5
    swinging = 0
    facing = 1
    hurt_timer = 0
    shielding = False
    shield_energy = 100
    death_timer = 0
    death_flower_size = 0
    fart_clouds = []
    sword_drips = []
    water_splashes = []

    trees = []
    for i in range(8):
        trees.append({'x': random.randint(50, 590), 'y': random.randint(80, 180), 'health': 3})

    bugs = []
    for i in range(5):
        bugs.append({'x': random.randint(50, 590), 'y': random.randint(200, 450), 'dir': random.choice([-1, 1])})

    rabbits = []
    for i in range(3):
        rabbits.append({'x': random.randint(50, 590), 'y': random.randint(200, 450), 'dir': random.choice([-1, 1])})

    foxes = []
    for i in range(2):
        foxes.append({'x': random.randint(50, 590), 'y': random.randint(200, 450), 'dir': random.choice([-1, 1])})

    fairies = []
    fairy_trails = []
    fairy_spawn_timer = 150

    lumberjacks = []
    spawn_timer = 60
    lumberjacks_defeated = 0
    explosions = []
    score = 0
    boss = None
    boss_spawned = False
    game_state = "playing"

plant_boi_x = 320
plant_boi_y = 240
plant_boi_health = 5
swinging = 0
facing = 1
hurt_timer = 0
shielding = False
shield_energy = 100
shield_angle = 0
trees = []
bugs = []
rabbits = []
foxes = []
fairies = []
fairy_trails = []
fairy_spawn_timer = 150
lumberjacks = []
spawn_timer = 60
lumberjacks_defeated = 0
explosions = []
score = 0
game_state = "title"
title_blink = 0
title_delay = 30
boss = None
boss_spawned = False
rainbow_offset = 0
death_timer = 0
death_flower_size = 0
fart_clouds = []
fairy_sparkles = []

def spawn_lumberjack():
    side = random.choice(['left', 'right'])
    x = -30 if side == 'left' else 670
    y = random.randint(100, 400)
    lumberjacks.append({'x': x, 'y': y, 'health': 3, 'hit_timer': 0, 'target': None, 'chop_timer': 0})

def spawn_boss():
    return {'x': 670, 'y': 240, 'health': 10, 'max_health': 10, 'hit_timer': 0, 'facing': -1, 'wheel_angle': 0, 'destroy_timer': 0}

def spawn_fairy():
    x = random.randint(100, 540)
    y = random.randint(100, 400)
    return {'x': x, 'y': y, 'angle': random.uniform(0, 360), 'glow': 0, 'wing_frame': 0, 'color_phase': random.uniform(0, 360)}

def create_fart_clouds(x, y):
    clouds = []
    for i in range(8):
        angle = random.uniform(0, 360)
        speed = random.uniform(1, 3)
        clouds.append({
            'x': x, 'y': y,
            'vx': math.cos(math.radians(angle)) * speed,
            'vy': math.sin(math.radians(angle)) * speed - 1,
            'size': random.randint(10, 20),
            'alpha': 255
        })
    return clouds

def create_sparkles(x, y):
    sparkles = []
    for i in range(15):
        angle = random.uniform(0, 360)
        speed = random.uniform(2, 6)
        sparkles.append({
            'x': x, 'y': y,
            'vx': math.cos(math.radians(angle)) * speed,
            'vy': math.sin(math.radians(angle)) * speed,
            'size': random.randint(3, 8),
            'life': 40,
            'color': random.choice([GOLD, CYAN, MAGENTA, WHITE, PINK, YELLOW])
        })
    return sparkles

def draw_tree(tree):
    x, y, h = tree['x'], tree['y'], tree['health']
    if h <= 0:
        return
    size = 0.5 + (h / 6)
    pygame.draw.rect(screen, TREE_BROWN, (x - int(10*size), y, int(20*size), int(60*size)))
    pygame.draw.circle(screen, DARK_GREEN, (x, y - int(20*size)), int(40*size))
    pygame.draw.circle(screen, LEAF_GREEN, (x - int(15*size), y), int(25*size))
    pygame.draw.circle(screen, LEAF_GREEN, (x + int(15*size), y), int(25*size))
    if h < 3:
        pygame.draw.line(screen, BROWN, (x - 5, y + 10), (x + 5, y + 30), 3)
    if h < 2:
        pygame.draw.line(screen, BROWN, (x + 3, y + 5), (x - 3, y + 25), 3)

def draw_bug(x, y):
    pygame.draw.ellipse(screen, BLACK, (x - 5, y - 3, 10, 6))
    pygame.draw.line(screen, BLACK, (x - 3, y - 3), (x - 5, y - 6), 1)
    pygame.draw.line(screen, BLACK, (x + 3, y - 3), (x + 5, y - 6), 1)

def draw_rabbit(x, y, direction):
    pygame.draw.ellipse(screen, WHITE, (x - 10, y - 8, 20, 16))
    pygame.draw.circle(screen, WHITE, (x + 5 * direction, y - 12), 8)
    pygame.draw.ellipse(screen, WHITE, (x + 3 * direction, y - 28, 5, 12))
    pygame.draw.ellipse(screen, WHITE, (x + 8 * direction, y - 26, 5, 12))
    pygame.draw.circle(screen, BLACK, (x + 7 * direction, y - 14), 2)
    pygame.draw.circle(screen, PINK, (x + 10 * direction, y - 10), 3)

def draw_fox(x, y, direction):
    pygame.draw.ellipse(screen, ORANGE, (x - 15, y - 8, 30, 16))
    pygame.draw.circle(screen, ORANGE, (x + 12 * direction, y - 10), 10)
    pygame.draw.polygon(screen, ORANGE, [(x + 18 * direction, y - 12), (x + 25 * direction, y - 20), (x + 22 * direction, y - 8)])
    pygame.draw.polygon(screen, ORANGE, [(x + 14 * direction, y - 18), (x + 18 * direction, y - 28), (x + 22 * direction, y - 18)])
    pygame.draw.circle(screen, BLACK, (x + 15 * direction, y - 12), 2)
    pygame.draw.ellipse(screen, WHITE, (x - 20 * direction, y - 5, 15, 8))

def draw_fairy(fairy):
    x, y = int(fairy['x']), int(fairy['y'])
    glow = fairy['glow']
    wing = fairy['wing_frame']
    phase = fairy['color_phase']

    r = int(127 + 127 * math.sin(phase / 30))
    g = int(127 + 127 * math.sin(phase / 30 + 2))
    b = int(127 + 127 * math.sin(phase / 30 + 4))
    fairy_color = (r, g, b)

    glow_size = 35 + int(math.sin(glow / 5) * 8)
    s = pygame.Surface((glow_size * 2, glow_size * 2), pygame.SRCALPHA)
    pygame.draw.circle(s, (r, g, b, 50), (glow_size, glow_size), glow_size)
    pygame.draw.circle(s, (r, g, b, 80), (glow_size, glow_size), int(glow_size * 0.7))
    pygame.draw.circle(s, (255, 255, 255, 100), (glow_size, glow_size), int(glow_size * 0.4))
    screen.blit(s, (x - glow_size, y - glow_size))

    for i in range(6):
        spark_angle = glow * 3 + i * 60
        spark_dist = 20 + math.sin(glow / 3 + i) * 5
        sx = x + int(math.cos(math.radians(spark_angle)) * spark_dist)
        sy = y + int(math.sin(math.radians(spark_angle)) * spark_dist)
        spark_color = RAINBOW[i % len(RAINBOW)]
        pygame.draw.circle(screen, spark_color, (sx, sy), 3)

    wing_offset = int(math.sin(wing / 2) * 8)
    wing_color = (min(255, r + 50), min(255, g + 50), min(255, b + 50))
    pygame.draw.ellipse(screen, wing_color, (x - 15, y - 10 + wing_offset, 12, 18))
    pygame.draw.ellipse(screen, WHITE, (x - 13, y - 8 + wing_offset, 8, 14))
    pygame.draw.ellipse(screen, wing_color, (x + 3, y - 10 - wing_offset, 12, 18))
    pygame.draw.ellipse(screen, WHITE, (x + 5, y - 8 - wing_offset, 8, 14))

    pygame.draw.ellipse(screen, fairy_color, (x - 4, y - 6, 8, 14))
    pygame.draw.ellipse(screen, WHITE, (x - 2, y - 4, 4, 10))

    pygame.draw.circle(screen, fairy_color, (x, y - 12), 6)
    pygame.draw.circle(screen, WHITE, (x - 1, y - 13), 3)

    halo_y = y - 20 + int(math.sin(glow / 4) * 2)
    pygame.draw.circle(screen, GOLD, (x, halo_y), 4)
    pygame.draw.circle(screen, WHITE, (x, halo_y), 2)

    for _ in range(3):
        if random.random() < 0.5:
            sx = x + random.randint(-25, 25)
            sy = y + random.randint(-25, 25)
            spark_color = random.choice([WHITE, GOLD, CYAN, MAGENTA, fairy_color])
            pygame.draw.circle(screen, spark_color, (sx, sy), random.randint(1, 3))

def draw_fairy_trail(trails):
    for trail in trails:
        if trail['life'] > 0:
            alpha = int(255 * trail['life'] / trail['max_life'])
            s = pygame.Surface((trail['size'] * 2, trail['size'] * 2), pygame.SRCALPHA)
            color = (*trail['color'][:3], alpha)
            pygame.draw.circle(s, color, (trail['size'], trail['size']), trail['size'])
            screen.blit(s, (int(trail['x'] - trail['size']), int(trail['y'] - trail['size'])))

def draw_sparkles(sparkles):
    for s in sparkles:
        if s['life'] > 0:
            alpha = int(255 * s['life'] / 40)
            surf = pygame.Surface((s['size'] * 2, s['size'] * 2), pygame.SRCALPHA)
            color = (*s['color'][:3], alpha)
            pygame.draw.circle(surf, color, (s['size'], s['size']), s['size'])
            screen.blit(surf, (int(s['x'] - s['size']), int(s['y'] - s['size'])))
            pygame.draw.line(screen, s['color'], (int(s['x']) - s['size'], int(s['y'])), (int(s['x']) + s['size'], int(s['y'])), 1)
            pygame.draw.line(screen, s['color'], (int(s['x']), int(s['y']) - s['size']), (int(s['x']), int(s['y']) + s['size']), 1)

def draw_lumberjack(x, y, hit, chopping):
    color = RED if hit > 0 else SKIN
    pygame.draw.rect(screen, RED, (x - 12, y + 10, 8, 20))
    pygame.draw.rect(screen, RED, (x + 4, y + 10, 8, 20))
    pygame.draw.rect(screen, RED, (x - 15, y - 15, 30, 30))
    pygame.draw.circle(screen, color, (x, y - 25), 15)
    pygame.draw.rect(screen, BLACK, (x - 12, y - 40, 24, 10))
    if chopping > 0:
        angle = -60 + (chopping % 20) * 6
        ax_x = x + 20 + int(math.cos(math.radians(angle)) * 30)
        ax_y = y - 10 + int(math.sin(math.radians(angle)) * 30)
        pygame.draw.line(screen, BROWN, (x + 20, y - 10), (ax_x, ax_y), 4)
        pygame.draw.rect(screen, GRAY, (ax_x - 5, ax_y - 8, 15, 12))
    else:
        pygame.draw.rect(screen, BROWN, (x + 20, y - 20, 8, 40))
        pygame.draw.rect(screen, GRAY, (x + 15, y - 30, 18, 15))
    pygame.draw.circle(screen, BLACK, (x - 5, y - 27), 3)
    pygame.draw.circle(screen, BLACK, (x + 5, y - 27), 3)
    pygame.draw.line(screen, BLACK, (x - 5, y - 18), (x + 5, y - 18), 2)

def draw_boss(b):
    x, y = int(b['x']), int(b['y'])
    hit = b['hit_timer']
    color = RED if hit > 0 else SKIN
    direction = b['facing']
    wheel = b['wheel_angle']

    tractor_color = (200, 0, 0)
    pygame.draw.rect(screen, tractor_color, (x - 40, y - 10, 80, 40))
    pygame.draw.rect(screen, tractor_color, (x + 30 * direction, y - 5, 30, 30))
    pygame.draw.rect(screen, BLACK, (x + 50 * direction, y - 25, 6, 25))
    if random.random() < 0.5:
        pygame.draw.circle(screen, GRAY, (x + 52 * direction, y - 30 - random.randint(0, 10)), random.randint(4, 8))

    pygame.draw.circle(screen, BLACK, (x - 25 * direction, y + 35), 25)
    pygame.draw.circle(screen, GRAY, (x - 25 * direction, y + 35), 18)
    for i in range(6):
        spoke_angle = wheel + i * 60
        sx = x - 25 * direction + int(math.cos(math.radians(spoke_angle)) * 15)
        sy = y + 35 + int(math.sin(math.radians(spoke_angle)) * 15)
        pygame.draw.line(screen, BLACK, (x - 25 * direction, y + 35), (sx, sy), 3)

    pygame.draw.circle(screen, BLACK, (x + 35 * direction, y + 35), 15)
    pygame.draw.circle(screen, GRAY, (x + 35 * direction, y + 35), 10)
    pygame.draw.rect(screen, BLACK, (x - 10, y - 25, 20, 15))

    pygame.draw.rect(screen, RED, (x - 15, y - 10, 12, 20))
    pygame.draw.rect(screen, RED, (x + 3, y - 10, 12, 20))
    pygame.draw.rect(screen, RED, (x - 18, y - 45, 36, 35))
    pygame.draw.circle(screen, (200, 0, 0), (x - 22, y - 35), 10)
    pygame.draw.circle(screen, (200, 0, 0), (x + 22, y - 35), 10)
    pygame.draw.circle(screen, color, (x, y - 60), 18)
    pygame.draw.rect(screen, YELLOW, (x - 15, y - 82, 30, 12))
    pygame.draw.rect(screen, YELLOW, (x - 18, y - 72, 36, 6))
    pygame.draw.circle(screen, BLACK, (x - 6, y - 62), 3)
    pygame.draw.circle(screen, BLACK, (x + 6, y - 62), 3)
    pygame.draw.line(screen, BLACK, (x - 10, y - 67), (x - 3, y - 65), 2)
    pygame.draw.line(screen, BLACK, (x + 10, y - 67), (x + 3, y - 65), 2)
    pygame.draw.line(screen, BLACK, (x - 6, y - 52), (x + 6, y - 52), 3)
    pygame.draw.circle(screen, BLACK, (x + 10 * direction, y - 30), 8, 2)
    pygame.draw.line(screen, BLACK, (x + 10 * direction, y - 30), (x + 10 * direction, y - 15), 3)

    bar_width = 80
    bar_x = x - 40
    bar_y = y - 100
    pygame.draw.rect(screen, GRAY, (bar_x, bar_y, bar_width, 10))
    health_width = int(bar_width * b['health'] / b['max_health'])
    pygame.draw.rect(screen, RED, (bar_x, bar_y, health_width, 10))
    pygame.draw.rect(screen, BLACK, (bar_x, bar_y, bar_width, 10), 2)
    font = pygame.font.Font(None, 24)
    boss_text = font.render("BOSS", True, RED)
    screen.blit(boss_text, (x - 20, y - 115))

def draw_explosion(exp):
    colors = [PINK, PURPLE, YELLOW, WHITE, RED]
    for i, flower in enumerate(exp['flowers']):
        color = colors[i % len(colors)]
        pygame.draw.circle(screen, color, (int(flower['x']), int(flower['y'])), int(flower['size']))
        pygame.draw.circle(screen, YELLOW, (int(flower['x']), int(flower['y'])), int(flower['size'] / 2))

def draw_water_shield(x, y, angle):
    for i in range(8):
        drop_angle = angle + i * 45
        dx = x + math.cos(math.radians(drop_angle)) * 45
        dy = y - 10 + math.sin(math.radians(drop_angle)) * 45
        pygame.draw.circle(screen, BLUE, (int(dx), int(dy)), 8)
        pygame.draw.circle(screen, LIGHT_BLUE, (int(dx) - 2, int(dy) - 2), 4)
    pygame.draw.circle(screen, LIGHT_BLUE, (x, y - 10), 35, 3)

# ── MOISTURE: sword with optional blue glow ──────────────────
def draw_tree_sword(x, y, angle, direction, powered=False):
    handle_x = x + (20 * direction)
    handle_y = y
    actual_angle = angle if direction == 1 else 180 - angle
    end_x = handle_x + math.cos(math.radians(actual_angle)) * 50
    end_y = handle_y + math.sin(math.radians(actual_angle)) * 50

    if powered:
        # Blue glow aura around the whole sword
        glow_pulse = 18 + int(math.sin(sword_glow_frame / 4) * 6)
        glow_surf = pygame.Surface((glow_pulse * 2, glow_pulse * 2), pygame.SRCALPHA)
        pygame.draw.circle(glow_surf, (50, 150, 255, 60), (glow_pulse, glow_pulse), glow_pulse)
        pygame.draw.circle(glow_surf, (100, 200, 255, 90), (glow_pulse, glow_pulse), int(glow_pulse * 0.6))
        screen.blit(glow_surf, (int(end_x) - glow_pulse, int(end_y) - glow_pulse))

        # Glowing blue blade
        pygame.draw.line(screen, (50, 150, 255), (handle_x, handle_y), (int(end_x), int(end_y)), 10)
        pygame.draw.line(screen, (150, 220, 255), (handle_x, handle_y), (int(end_x), int(end_y)), 6)
        pygame.draw.line(screen, WHITE, (handle_x, handle_y), (int(end_x), int(end_y)), 2)

        # Cyan water leaves instead of green
        pygame.draw.circle(screen, CYAN, (int(end_x), int(end_y)), 12)
        pygame.draw.circle(screen, (0, 200, 255), (int(end_x) - 8, int(end_y) + 5), 8)
        pygame.draw.circle(screen, (0, 200, 255), (int(end_x) + 8, int(end_y) + 5), 8)
        pygame.draw.circle(screen, WHITE, (int(end_x), int(end_y) - 5), 6)

        # Orbiting water sparkles
        for i in range(4):
            spark_angle = sword_glow_frame * 5 + i * 90
            dist = 18 + math.sin(sword_glow_frame / 3 + i) * 4
            sx = int(end_x) + int(math.cos(math.radians(spark_angle)) * dist)
            sy = int(end_y) + int(math.sin(math.radians(spark_angle)) * dist)
            pygame.draw.circle(screen, WHITE, (sx, sy), 3)
            pygame.draw.circle(screen, LIGHT_BLUE, (sx, sy), 2)

        # Spawn water drip particles
        if random.random() < 0.4:
            sword_drips.append({
                'x': end_x + random.randint(-8, 8),
                'y': end_y + random.randint(-8, 8),
                'vy': random.uniform(0.5, 2),
                'size': random.randint(2, 4),
                'life': 15
            })
    else:
        # Normal sword (original look)
        pygame.draw.line(screen, BROWN, (handle_x, handle_y), (int(end_x), int(end_y)), 8)
        pygame.draw.circle(screen, LEAF_GREEN, (int(end_x), int(end_y)), 12)
        pygame.draw.circle(screen, LEAF_GREEN, (int(end_x) - 8, int(end_y) + 5), 8)
        pygame.draw.circle(screen, LEAF_GREEN, (int(end_x) + 8, int(end_y) + 5), 8)
        pygame.draw.circle(screen, DARK_GREEN, (int(end_x), int(end_y) - 5), 6)

    return end_x, end_y

def draw_sword_drips():
    for drip in sword_drips:
        if drip['life'] > 0:
            alpha = int(200 * drip['life'] / 15)
            s = pygame.Surface((drip['size'] * 2, drip['size'] * 2), pygame.SRCALPHA)
            pygame.draw.circle(s, (100, 180, 255, alpha), (drip['size'], drip['size']), drip['size'])
            screen.blit(s, (int(drip['x'] - drip['size']), int(drip['y'] - drip['size'])))

def create_water_splash(x, y):
    """Big water burst when powered sword hits an enemy"""
    splash = []
    # Main water droplets - burst outward
    for i in range(20):
        angle = random.uniform(0, 360)
        speed = random.uniform(3, 10)
        splash.append({
            'x': x, 'y': y,
            'vx': math.cos(math.radians(angle)) * speed,
            'vy': math.sin(math.radians(angle)) * speed - 2,
            'size': random.randint(4, 10),
            'life': 25,
            'max_life': 25,
            'color': random.choice([(50, 150, 255), (100, 200, 255), (150, 220, 255), (0, 255, 255), (200, 240, 255)])
        })
    # Inner white flash
    for i in range(8):
        angle = random.uniform(0, 360)
        speed = random.uniform(1, 4)
        splash.append({
            'x': x, 'y': y,
            'vx': math.cos(math.radians(angle)) * speed,
            'vy': math.sin(math.radians(angle)) * speed,
            'size': random.randint(3, 7),
            'life': 15,
            'max_life': 15,
            'color': (255, 255, 255)
        })
    # Falling water drops (gravity affected)
    for i in range(10):
        angle = random.uniform(0, 360)
        speed = random.uniform(2, 6)
        splash.append({
            'x': x, 'y': y,
            'vx': math.cos(math.radians(angle)) * speed,
            'vy': -random.uniform(3, 8),
            'size': random.randint(2, 5),
            'life': 35,
            'max_life': 35,
            'color': random.choice([(50, 150, 255), (0, 200, 255)])
        })
    return splash

def draw_water_splashes():
    for splash in water_splashes:
        if splash['life'] > 0:
            alpha = int(220 * splash['life'] / splash['max_life'])
            s = pygame.Surface((splash['size'] * 2, splash['size'] * 2), pygame.SRCALPHA)
            color = (*splash['color'][:3], alpha)
            pygame.draw.circle(s, color, (splash['size'], splash['size']), splash['size'])
            screen.blit(s, (int(splash['x'] - splash['size']), int(splash['y'] - splash['size'])))
            # Tiny highlight on each droplet
            if splash['size'] > 3:
                pygame.draw.circle(screen, (255, 255, 255), (int(splash['x']) - 1, int(splash['y']) - 1), max(1, splash['size'] // 3))
# ─────────────────────────────────────────────────────────────

def draw_plant_boi(x, y, swing, direction, hurt, shield_on, s_angle):
    powered = sensor.sword_powered()
    angle = -90 + (10 - swing) * 13.5 if swing > 0 else -90
    sword_tip = draw_tree_sword(x, y, angle, direction, powered)
    armor = RED if hurt > 0 else ARMOR_GREEN
    pygame.draw.rect(screen, armor, (x - 12, y + 10, 8, 20))
    pygame.draw.rect(screen, armor, (x + 4, y + 10, 8, 20))
    pygame.draw.rect(screen, armor, (x - 15, y - 15, 30, 30))
    pygame.draw.line(screen, DARK_GREEN, (x - 15, y + 10), (x - 20, y - 5), 3)
    pygame.draw.circle(screen, DARK_GREEN, (x - 22, y - 8), 5)
    pygame.draw.line(screen, DARK_GREEN, (x + 15, y), (x + 22, y - 10), 3)
    pygame.draw.circle(screen, DARK_GREEN, (x + 24, y - 12), 4)
    pygame.draw.rect(screen, armor, (x - 25, y - 10, 10, 20))
    pygame.draw.rect(screen, armor, (x + 15, y - 10, 10, 20))
    pygame.draw.circle(screen, SKIN, (x, y - 25), 15)
    pygame.draw.polygon(screen, RED_HAIR, [(x - 12, y - 30), (x - 8, y - 50), (x - 4, y - 32)])
    pygame.draw.polygon(screen, RED_HAIR, [(x - 4, y - 32), (x, y - 55), (x + 4, y - 32)])
    pygame.draw.polygon(screen, RED_HAIR, [(x + 4, y - 32), (x + 8, y - 48), (x + 12, y - 30)])
    pygame.draw.circle(screen, BLACK, (x - 5, y - 27), 3)
    pygame.draw.circle(screen, BLACK, (x + 5, y - 27), 3)
    pygame.draw.line(screen, BLACK, (x - 4, y - 18), (x + 4, y - 18), 2)
    if shield_on:
        draw_water_shield(x, y, s_angle)
    return sword_tip

def draw_dead_plant_boi(x, y, fall_progress, direction):
    fall_offset = int(fall_progress * 30)
    if fall_progress < 1:
        cx = x
        cy = y + fall_offset
        armor = ARMOR_GREEN
        pygame.draw.rect(screen, armor, (cx - 12, cy + 10 - int(fall_progress * 20), 8, 20))
        pygame.draw.rect(screen, armor, (cx + 4, cy + 10 - int(fall_progress * 20), 8, 20))
        pygame.draw.rect(screen, armor, (cx - 15, cy - 15 + int(fall_progress * 10), 30, 30))
        pygame.draw.circle(screen, SKIN, (cx + int(fall_progress * 20 * direction), cy - 25 + int(fall_progress * 35)), 15)
        pygame.draw.line(screen, BLACK, (cx + int(fall_progress * 20 * direction) - 7, cy - 30 + int(fall_progress * 35)), (cx + int(fall_progress * 20 * direction) - 3, cy - 24 + int(fall_progress * 35)), 2)
        pygame.draw.line(screen, BLACK, (cx + int(fall_progress * 20 * direction) - 7, cy - 24 + int(fall_progress * 35)), (cx + int(fall_progress * 20 * direction) - 3, cy - 30 + int(fall_progress * 35)), 2)
        pygame.draw.line(screen, BLACK, (cx + int(fall_progress * 20 * direction) + 3, cy - 30 + int(fall_progress * 35)), (cx + int(fall_progress * 20 * direction) + 7, cy - 24 + int(fall_progress * 35)), 2)
        pygame.draw.line(screen, BLACK, (cx + int(fall_progress * 20 * direction) + 3, cy - 24 + int(fall_progress * 35)), (cx + int(fall_progress * 20 * direction) + 7, cy - 30 + int(fall_progress * 35)), 2)
        hx = cx + int(fall_progress * 20 * direction)
        hy = cy - 25 + int(fall_progress * 35)
        pygame.draw.polygon(screen, RED_HAIR, [(hx - 12, hy - 5), (hx - 8, hy - 25), (hx - 4, hy - 7)])
        pygame.draw.polygon(screen, RED_HAIR, [(hx - 4, hy - 7), (hx, hy - 30), (hx + 4, hy - 7)])
        pygame.draw.polygon(screen, RED_HAIR, [(hx + 4, hy - 7), (hx + 8, hy - 23), (hx + 12, hy - 5)])
    else:
        ground_y = y + 30
        pygame.draw.ellipse(screen, ARMOR_GREEN, (x - 25, ground_y - 5, 50, 15))
        pygame.draw.circle(screen, SKIN, (x + 30 * direction, ground_y - 5), 15)
        hx = x + 30 * direction
        hy = ground_y - 5
        pygame.draw.line(screen, BLACK, (hx - 5, hy - 5), (hx - 1, hy + 1), 2)
        pygame.draw.line(screen, BLACK, (hx - 5, hy + 1), (hx - 1, hy - 5), 2)
        pygame.draw.line(screen, BLACK, (hx + 1, hy - 5), (hx + 5, hy + 1), 2)
        pygame.draw.line(screen, BLACK, (hx + 1, hy + 1), (hx + 5, hy - 5), 2)
        pygame.draw.polygon(screen, RED_HAIR, [(hx + 10 * direction, hy - 10), (hx + 20 * direction, hy - 15), (hx + 15 * direction, hy - 5)])
        pygame.draw.polygon(screen, RED_HAIR, [(hx + 12 * direction, hy - 5), (hx + 25 * direction, hy - 8), (hx + 18 * direction, hy)])
        pygame.draw.rect(screen, ARMOR_GREEN, (x - 20, ground_y - 15, 8, 12))
        pygame.draw.rect(screen, ARMOR_GREEN, (x - 5, ground_y - 12, 8, 10))

def draw_fart_clouds(clouds):
    for cloud in clouds:
        if cloud['alpha'] > 0:
            s = pygame.Surface((cloud['size'] * 2, cloud['size'] * 2), pygame.SRCALPHA)
            alpha = max(0, min(255, int(cloud['alpha'])))
            color = (144, 238, 144, alpha)
            pygame.draw.circle(s, color, (cloud['size'], cloud['size']), cloud['size'])
            screen.blit(s, (int(cloud['x'] - cloud['size']), int(cloud['y'] - cloud['size'])))

def draw_memorial_flower(x, y, size):
    if size > 0:
        stem_height = min(size * 2, 40)
        pygame.draw.line(screen, DARK_GREEN, (x, y + 30), (x, y + 30 - stem_height), 3)
        if size > 5:
            pygame.draw.ellipse(screen, LEAF_GREEN, (x - 10, y + 20, 12, 6))
            pygame.draw.ellipse(screen, LEAF_GREEN, (x - 2, y + 10, 12, 6))
        if size > 10:
            petal_size = min(size - 5, 15)
            flower_y = y + 30 - stem_height
            pygame.draw.circle(screen, PINK, (x - petal_size, flower_y), petal_size)
            pygame.draw.circle(screen, PINK, (x + petal_size, flower_y), petal_size)
            pygame.draw.circle(screen, PINK, (x, flower_y - petal_size), petal_size)
            pygame.draw.circle(screen, PINK, (x, flower_y + petal_size), petal_size)
            pygame.draw.circle(screen, YELLOW, (x, flower_y), petal_size - 2)

def draw_health_bar():
    for i in range(5):
        color = RED if i < plant_boi_health else GRAY
        pygame.draw.rect(screen, color, (550 + i * 18, 10, 15, 20))
        pygame.draw.rect(screen, BLACK, (550 + i * 18, 10, 15, 20), 2)

def draw_shield_bar():
    pygame.draw.rect(screen, GRAY, (550, 35, 90, 15))
    bar_width = int(90 * shield_energy / 100)
    pygame.draw.rect(screen, BLUE, (550, 35, bar_width, 15))
    pygame.draw.rect(screen, BLACK, (550, 35, 90, 15), 2)

# ── MOISTURE: draw moisture info on screen ───────────────────
def draw_moisture_hud():
    font_small = pygame.font.Font(None, 22)
    font_power = pygame.font.Font(None, 26)
    status = sensor.status_text()
    bar_color = sensor.bar_color()
    powered = sensor.sword_powered()

    # Moisture bar
    bar_x = 10
    bar_y = 460
    bar_w = 130
    bar_h = 12
    pygame.draw.rect(screen, GRAY, (bar_x, bar_y, bar_w, bar_h))
    fill_w = int(bar_w * sensor.moisture / 100)
    pygame.draw.rect(screen, bar_color, (bar_x, bar_y, fill_w, bar_h))
    pygame.draw.rect(screen, BLACK, (bar_x, bar_y, bar_w, bar_h), 1)

    # Connection dot
    dot_color = LEAF_GREEN if sensor.connected else RED
    pygame.draw.circle(screen, dot_color, (bar_x + bar_w + 10, bar_y + 6), 5)

    # Status label
    label = font_small.render(status, True, WHITE)
    shadow = font_small.render(status, True, BLACK)
    screen.blit(shadow, (bar_x + 1, bar_y - 16))
    screen.blit(label, (bar_x, bar_y - 17))

    # Damage multiplier display
    dmg = sensor.damage_multiplier()
    dmg_text = f"DMG x{dmg:.1f}"
    dmg_color = CYAN if powered else (YELLOW if dmg >= 1.5 else WHITE)
    dmg_label = font_power.render(dmg_text, True, dmg_color)
    dmg_shadow = font_power.render(dmg_text, True, BLACK)
    screen.blit(dmg_shadow, (bar_x + bar_w + 22, bar_y - 4))
    screen.blit(dmg_label, (bar_x + bar_w + 21, bar_y - 5))
# ─────────────────────────────────────────────────────────────

def create_explosion(x, y, big):
    num_flowers = 12 if big else 6
    size = 20 if big else 10
    flowers = []
    for i in range(num_flowers):
        angle = random.uniform(0, 360)
        speed = random.uniform(3, 8) if big else random.uniform(2, 5)
        flowers.append({'x': x, 'y': y, 'vx': math.cos(math.radians(angle)) * speed, 'vy': math.sin(math.radians(angle)) * speed, 'size': random.uniform(size/2, size)})
    return {'flowers': flowers, 'timer': 30}

def create_big_explosion(x, y):
    flowers = []
    for i in range(25):
        angle = random.uniform(0, 360)
        speed = random.uniform(4, 12)
        flowers.append({'x': x, 'y': y, 'vx': math.cos(math.radians(angle)) * speed, 'vy': math.sin(math.radians(angle)) * speed, 'size': random.uniform(15, 30)})
    return {'flowers': flowers, 'timer': 60}

def draw_flower(x, y, size, color):
    pygame.draw.circle(screen, color, (x, y), size)
    pygame.draw.circle(screen, color, (x - size, y), size - 2)
    pygame.draw.circle(screen, color, (x + size, y), size - 2)
    pygame.draw.circle(screen, color, (x, y - size), size - 2)
    pygame.draw.circle(screen, color, (x, y + size), size - 2)
    pygame.draw.circle(screen, YELLOW, (x, y), size // 2)

def draw_rainbow(offset):
    for i, color in enumerate(RAINBOW):
        y = 50 + i * 15 + int(math.sin(offset / 10) * 5)
        pygame.draw.arc(screen, color, (60, y, 520, 300), 0, math.pi, 8)

def draw_title_screen():
    screen.fill(DARK_GREEN)
    for i in range(5):
        tx = 80 + i * 120
        pygame.draw.rect(screen, TREE_BROWN, (tx - 15, 300, 30, 80))
        pygame.draw.circle(screen, LEAF_GREEN, (tx, 260), 50)
    title_font = pygame.font.Font(None, 80)
    title_text = title_font.render("WORLD WAR TREE", True, WHITE)
    title_rect = title_text.get_rect(center=(320, 150))
    shadow_text = title_font.render("WORLD WAR TREE", True, BLACK)
    screen.blit(shadow_text, (title_rect.x + 4, title_rect.y + 4))
    screen.blit(title_text, title_rect)
    sub_font = pygame.font.Font(None, 36)
    sub_text = sub_font.render("Defend the Forest!", True, YELLOW)
    sub_rect = sub_text.get_rect(center=(320, 210))
    screen.blit(sub_text, sub_rect)
    by_font = pygame.font.Font(None, 32)
    by_text = by_font.render("by Luc", True, WHITE)
    by_rect = by_text.get_rect(center=(320, 245))
    screen.blit(by_text, by_rect)
    draw_plant_boi(320, 350, 0, 1, 0, False, 0)
    draw_moisture_hud()
    if title_blink < 30 and title_delay <= 0:
        start_font = pygame.font.Font(None, 40)
        start_text = start_font.render("Press A to Start", True, WHITE)
        start_rect = start_text.get_rect(center=(320, 440))
        screen.blit(start_text, start_rect)

def draw_grow_over_screen():
    screen.fill(DARK_GREEN)
    flower_colors = [PINK, PURPLE, YELLOW, WHITE, RED, ORANGE]
    for i in range(30):
        fx = 40 + (i * 67) % 560
        fy = 50 + (i * 43) % 380
        fc = flower_colors[i % len(flower_colors)]
        draw_flower(fx, fy, 10 + (i % 5), fc)
    for i in range(10):
        vx = 30 + i * 60
        pygame.draw.line(screen, LEAF_GREEN, (vx, 0), (vx + 30, 100), 3)
        pygame.draw.circle(screen, DARK_GREEN, (vx + 30, 100), 8)
    title_font = pygame.font.Font(None, 90)
    shadow = title_font.render("GROW OVER", True, BLACK)
    text = title_font.render("GROW OVER", True, WHITE)
    rect = text.get_rect(center=(320, 150))
    screen.blit(shadow, (rect.x + 4, rect.y + 4))
    screen.blit(text, rect)
    msg_font = pygame.font.Font(None, 40)
    if plant_boi_health <= 0:
        msg = "Plant Boi returned to the earth..."
    else:
        msg = "The forest was lost..."
    msg_text = msg_font.render(msg, True, WHITE)
    msg_rect = msg_text.get_rect(center=(320, 220))
    screen.blit(msg_text, msg_rect)
    score_text = msg_font.render(f"Final Score: {score}", True, YELLOW)
    score_rect = score_text.get_rect(center=(320, 280))
    screen.blit(score_text, score_rect)
    defeated_text = msg_font.render(f"Lumberjacks Defeated: {lumberjacks_defeated}", True, YELLOW)
    defeated_rect = defeated_text.get_rect(center=(320, 320))
    screen.blit(defeated_text, defeated_rect)
    if title_blink < 30 and title_delay <= 0:
        restart_font = pygame.font.Font(None, 40)
        restart_text = restart_font.render("Press A to Restart", True, WHITE)
        restart_rect = restart_text.get_rect(center=(320, 420))
        draw_flower(restart_rect.x - 30, 420, 8, PINK)
        draw_flower(restart_rect.right + 30, 420, 8, PINK)
        screen.blit(restart_text, restart_rect)

def draw_win_screen(offset):
    draw_rainbow(offset)
    overlay = pygame.Surface((640, 480))
    overlay.fill(BLACK)
    overlay.set_alpha(80)
    screen.blit(overlay, (0, 0))
    title_font = pygame.font.Font(None, 60)
    text_str = "YOU SAVED THE FOREST!"
    win_text = title_font.render(text_str, True, YELLOW)
    win_rect = win_text.get_rect(center=(320, 180))
    shadow = title_font.render(text_str, True, BLACK)
    screen.blit(shadow, (win_rect.x + 3, win_rect.y + 3))
    screen.blit(win_text, win_rect)
    msg_font = pygame.font.Font(None, 40)
    score_text = msg_font.render(f"Final Score: {score}", True, WHITE)
    score_rect = score_text.get_rect(center=(320, 260))
    screen.blit(score_text, score_rect)
    if title_blink < 30 and title_delay <= 0:
        restart_font = pygame.font.Font(None, 40)
        restart_text = restart_font.render("Press A to Play Again", True, WHITE)
        restart_rect = restart_text.get_rect(center=(320, 420))
        screen.blit(restart_text, restart_rect)

def draw_game_world(show_plant_boi=True):
    screen.fill(GREEN)
    for tree in trees:
        draw_tree(tree)
    for bug in bugs:
        draw_bug(bug['x'], bug['y'])
    for rabbit in rabbits:
        draw_rabbit(rabbit['x'], rabbit['y'], rabbit['dir'])
    for fox in foxes:
        draw_fox(fox['x'], fox['y'], fox['dir'])
    draw_fairy_trail(fairy_trails)
    for fairy in fairies:
        draw_fairy(fairy)
    for lj in lumberjacks:
        if lj['health'] > 0:
            draw_lumberjack(int(lj['x']), int(lj['y']), lj['hit_timer'], lj['chop_timer'])
    if boss and boss['health'] > 0:
        draw_boss(boss)
    sword_tip = (0, 0)
    if show_plant_boi:
        sword_tip = draw_plant_boi(plant_boi_x, plant_boi_y, swinging, facing, hurt_timer, shielding, shield_angle)
    # ── MOISTURE: draw water drip particles ──────────────────
    draw_sword_drips()
    draw_water_splashes()
    # ─────────────────────────────────────────────────────────
    for exp in explosions:
        draw_explosion(exp)
    draw_sparkles(fairy_sparkles)
    return sword_tip

def update_animals():
    for bug in bugs:
        bug['x'] += bug['dir'] * 1
        if bug['x'] < 20 or bug['x'] > 620:
            bug['dir'] *= -1
    for rabbit in rabbits:
        rabbit['x'] += rabbit['dir'] * 2
        if rabbit['x'] < 30 or rabbit['x'] > 610:
            rabbit['dir'] *= -1
    for fox in foxes:
        fox['x'] += fox['dir'] * 2
        if fox['x'] < 30 or fox['x'] > 610:
            fox['dir'] *= -1

running = True
while running:
    a_pressed = False
    b_held = False

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.JOYBUTTONDOWN:
            if event.button == 0:
                a_pressed = True
                if game_state == "playing":
                    swinging = 10
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE:
                a_pressed = True
                if game_state == "playing":
                    swinging = 10
            if event.key == pygame.K_ESCAPE:
                running = False

    keys = pygame.key.get_pressed()
    if keys[pygame.K_x]:
        b_held = True
    if joystick:
        if joystick.get_button(1):
            b_held = True

    title_blink = (title_blink + 1) % 60
    rainbow_offset += 1
    # ── MOISTURE: advance sword glow animation ───────────────
    sword_glow_frame += 1
    # ─────────────────────────────────────────────────────────

    if title_delay > 0:
        title_delay -= 1

    if game_state == "title":
        draw_title_screen()
        if a_pressed and title_delay <= 0:
            reset_game()

    elif game_state == "playing":
        # ── MOISTURE: faster shield recharge when watered ────
        if b_held and shield_energy > 0:
            shielding = True
            shield_energy -= 1
            shield_angle += 10
        else:
            shielding = False
            if shield_energy < 100:
                shield_energy += 0.5 * sensor.shield_recharge_multiplier()
        # ─────────────────────────────────────────────────────

        if joystick:
            if joystick.get_numhats() > 0:
                hat = joystick.get_hat(0)
                if hat[0] != 0:
                    facing = hat[0]
                plant_boi_x += hat[0] * 5
                plant_boi_y -= hat[1] * 5
            if joystick.get_numaxes() >= 2:
                if joystick.get_axis(0) < -0.5:
                    plant_boi_x -= 5
                    facing = -1
                if joystick.get_axis(0) > 0.5:
                    plant_boi_x += 5
                    facing = 1
                if joystick.get_axis(1) < -0.5:
                    plant_boi_y -= 5
                if joystick.get_axis(1) > 0.5:
                    plant_boi_y += 5

        if keys[pygame.K_LEFT]:
            plant_boi_x -= 5
            facing = -1
        if keys[pygame.K_RIGHT]:
            plant_boi_x += 5
            facing = 1
        if keys[pygame.K_UP]:
            plant_boi_y -= 5
        if keys[pygame.K_DOWN]:
            plant_boi_y += 5

        plant_boi_x = max(30, min(610, plant_boi_x))
        plant_boi_y = max(60, min(450, plant_boi_y))

        if swinging > 0:
            swinging -= 1
        if hurt_timer > 0:
            hurt_timer -= 1

        fairy_spawn_timer -= 1
        if fairy_spawn_timer <= 0 and len(fairies) < 1:
            fairies.append(spawn_fairy())
            fairy_spawn_timer = 200 + random.randint(0, 150)

        for fairy in fairies:
            fairy['glow'] += 1
            fairy['wing_frame'] += 1
            fairy['color_phase'] += 2
            if random.random() < 0.3:
                r = int(127 + 127 * math.sin(fairy['color_phase'] / 30))
                g = int(127 + 127 * math.sin(fairy['color_phase'] / 30 + 2))
                b = int(127 + 127 * math.sin(fairy['color_phase'] / 30 + 4))
                fairy_trails.append({
                    'x': fairy['x'] + random.randint(-5, 5),
                    'y': fairy['y'] + random.randint(-5, 5),
                    'size': random.randint(3, 6),
                    'life': 20,
                    'max_life': 20,
                    'color': (r, g, b)
                })
            fairy['x'] += math.cos(fairy['angle']) * 2
            fairy['y'] += math.sin(fairy['angle']) * 2
            fairy['angle'] += random.uniform(-0.15, 0.15)
            if fairy['x'] < 50 or fairy['x'] > 590:
                fairy['angle'] = math.pi - fairy['angle']
            if fairy['y'] < 50 or fairy['y'] > 430:
                fairy['angle'] = -fairy['angle']

        for trail in fairy_trails:
            trail['life'] -= 1
        fairy_trails[:] = [t for t in fairy_trails if t['life'] > 0]

        for fairy in fairies[:]:
            dist = math.sqrt((fairy['x'] - plant_boi_x)**2 + (fairy['y'] - plant_boi_y)**2)
            if dist < 35:
                if plant_boi_health < 5:
                    plant_boi_health += 1
                    fairy_sparkles.extend(create_sparkles(int(fairy['x']), int(fairy['y'])))
                fairies.remove(fairy)
                score += 25

        for s in fairy_sparkles:
            s['x'] += s['vx']
            s['y'] += s['vy']
            s['life'] -= 1
        fairy_sparkles[:] = [s for s in fairy_sparkles if s['life'] > 0]

        # ── MOISTURE: update water drip particles ────────────
        for drip in sword_drips:
            drip['y'] += drip['vy']
            drip['life'] -= 1
        sword_drips[:] = [d for d in sword_drips if d['life'] > 0]
        for splash in water_splashes:
            splash['x'] += splash['vx']
            splash['y'] += splash['vy']
            splash['vy'] += 0.3  # gravity
            splash['vx'] *= 0.97  # slow down
            splash['life'] -= 1
        water_splashes[:] = [s for s in water_splashes if s['life'] > 0]
        # ─────────────────────────────────────────────────────

        if not boss_spawned:
            spawn_timer -= 1
            alive_lumberjacks = sum(1 for lj in lumberjacks if lj['health'] > 0)
            if spawn_timer <= 0 and alive_lumberjacks < 5 and lumberjacks_defeated < 10:
                spawn_lumberjack()
                spawn_timer = 120
            if lumberjacks_defeated >= 10 and alive_lumberjacks == 0:
                boss = spawn_boss()
                boss_spawned = True

        update_animals()

        for lj in lumberjacks:
            if lj['health'] > 0:
                if lj['hit_timer'] > 0:
                    lj['hit_timer'] -= 1
                nearest_tree = None
                min_dist = 999
                for tree in trees:
                    if tree['health'] > 0:
                        d = abs(lj['x'] - tree['x']) + abs(lj['y'] - tree['y'])
                        if d < min_dist:
                            min_dist = d
                            nearest_tree = tree
                if nearest_tree and min_dist < 200:
                    target_x = nearest_tree['x']
                    target_y = nearest_tree['y'] + 40
                    lj['target'] = nearest_tree
                else:
                    target_x = plant_boi_x
                    target_y = plant_boi_y
                    lj['target'] = None
                if lj['x'] < target_x:
                    lj['x'] += 1.5
                elif lj['x'] > target_x:
                    lj['x'] -= 1.5
                if lj['y'] < target_y:
                    lj['y'] += 1.5
                elif lj['y'] > target_y:
                    lj['y'] -= 1.5
                if lj['target'] and min_dist < 50:
                    lj['chop_timer'] += 1
                    if lj['chop_timer'] >= 30:
                        lj['target']['health'] -= 1
                        lj['chop_timer'] = 0
                else:
                    lj['chop_timer'] = 0
                dist_to_player = math.sqrt((lj['x'] - plant_boi_x)**2 + (lj['y'] - plant_boi_y)**2)
                if dist_to_player < 40 and hurt_timer == 0 and not shielding:
                    plant_boi_health -= 1
                    hurt_timer = 60
                    if plant_boi_health <= 0:
                        game_state = "dying"
                        death_timer = 0
                        fart_clouds = create_fart_clouds(plant_boi_x, plant_boi_y + 20)

        if boss and boss['health'] > 0:
            if boss['hit_timer'] > 0:
                boss['hit_timer'] -= 1
            boss['wheel_angle'] += 5

            boss['destroy_timer'] += 1
            for tree in trees:
                if tree['health'] > 0:
                    dist_to_tree = math.sqrt((boss['x'] - tree['x'])**2 + (boss['y'] - tree['y'] - 40)**2)
                    if dist_to_tree < 80:
                        if boss['destroy_timer'] >= 15:
                            tree['health'] -= 1
                            boss['destroy_timer'] = 0
                            explosions.append(create_explosion(tree['x'], tree['y'], False))

            if boss['x'] < plant_boi_x:
                boss['x'] += 2.5
                boss['facing'] = 1
            elif boss['x'] > plant_boi_x:
                boss['x'] -= 2.5
                boss['facing'] = -1
            if boss['y'] < plant_boi_y:
                boss['y'] += 2.5
            elif boss['y'] > plant_boi_y:
                boss['y'] -= 2.5
            dist_to_player = math.sqrt((boss['x'] - plant_boi_x)**2 + (boss['y'] - plant_boi_y)**2)
            if dist_to_player < 70 and hurt_timer == 0 and not shielding:
                plant_boi_health -= 2
                hurt_timer = 60
                if plant_boi_health <= 0:
                    game_state = "dying"
                    death_timer = 0
                    fart_clouds = create_fart_clouds(plant_boi_x, plant_boi_y + 20)

        for exp in explosions:
            exp['timer'] -= 1
            for flower in exp['flowers']:
                flower['x'] += flower['vx']
                flower['y'] += flower['vy']
                flower['size'] *= 0.95
        explosions = [e for e in explosions if e['timer'] > 0]

        sword_tip = draw_game_world()

        # ── MOISTURE: damage scaled by moisture ──────────────
        if swinging == 8:
            hit_damage = int(1 * sensor.damage_multiplier())
            powered_hit = sensor.sword_powered()
            for lj in lumberjacks:
                if lj['health'] > 0:
                    dist = math.sqrt((sword_tip[0] - lj['x'])**2 + (sword_tip[1] - lj['y'])**2)
                    if dist < 50:
                        lj['health'] -= hit_damage
                        lj['hit_timer'] = 10
                        score += 10
                        if powered_hit:
                            water_splashes.extend(create_water_splash(int(lj['x']), int(lj['y'])))
                        if lj['health'] <= 0:
                            explosions.append(create_explosion(int(lj['x']), int(lj['y']), True))
                            score += 50
                            lumberjacks_defeated += 1
                        else:
                            explosions.append(create_explosion(int(lj['x']), int(lj['y']), False))
            if boss and boss['health'] > 0:
                dist = math.sqrt((sword_tip[0] - boss['x'])**2 + (sword_tip[1] - boss['y'])**2)
                if dist < 80:
                    boss['health'] -= hit_damage
                    boss['hit_timer'] = 10
                    score += 20
                    if powered_hit:
                        water_splashes.extend(create_water_splash(int(boss['x']), int(boss['y'])))
                    if boss['health'] <= 0:
                        explosions.append(create_big_explosion(int(boss['x']), int(boss['y'])))
                        score += 200
                        game_state = "win"
                        title_delay = 60
                    else:
                        explosions.append(create_explosion(int(boss['x']), int(boss['y']), False))
        # ─────────────────────────────────────────────────────

        font = pygame.font.Font(None, 36)
        screen.blit(font.render(f"Score: {score}", True, BLACK), (10, 10))
        if not boss_spawned:
            screen.blit(font.render(f"Defeated: {lumberjacks_defeated}/10", True, BLACK), (10, 45))
        else:
            screen.blit(font.render("DEFEAT THE BOSS!", True, RED), (10, 45))
        draw_health_bar()
        draw_shield_bar()
        draw_moisture_hud()

        trees_alive = sum(1 for t in trees if t['health'] > 0)
        if trees_alive == 0:
            game_state = "dying"
            death_timer = 0
            fart_clouds = create_fart_clouds(plant_boi_x, plant_boi_y + 20)

    elif game_state == "dying":
        death_timer += 1
        for cloud in fart_clouds:
            cloud['x'] += cloud['vx']
            cloud['y'] += cloud['vy']
            cloud['vy'] -= 0.1
            cloud['alpha'] -= 4
            cloud['size'] += 0.3
        if death_timer > 60:
            death_flower_size = min(death_flower_size + 0.5, 20)
        draw_game_world(show_plant_boi=False)
        fall_progress = min(death_timer / 30, 1)
        draw_dead_plant_boi(plant_boi_x, plant_boi_y, fall_progress, facing)
        draw_fart_clouds(fart_clouds)
        if death_timer > 60:
            draw_memorial_flower(plant_boi_x, plant_boi_y, death_flower_size)
        font = pygame.font.Font(None, 36)
        screen.blit(font.render(f"Score: {score}", True, BLACK), (10, 10))
        draw_health_bar()
        draw_shield_bar()
        if death_timer > 150:
            game_state = "gameover"
            title_delay = 60

    elif game_state == "gameover":
        draw_grow_over_screen()
        if a_pressed and title_delay <= 0:
            game_state = "title"
            title_delay = 30

    elif game_state == "win":
        update_animals()
        for exp in explosions:
            exp['timer'] -= 1
            for flower in exp['flowers']:
                flower['x'] += flower['vx']
                flower['y'] += flower['vy']
                flower['size'] *= 0.95
        explosions = [e for e in explosions if e['timer'] > 0]
        for lj in lumberjacks:
            if lj['health'] > 0:
                if lj['x'] < 320:
                    lj['x'] -= 3
                else:
                    lj['x'] += 3
        draw_game_world()
        draw_win_screen(rainbow_offset)
        if a_pressed and title_delay <= 0:
            game_state = "title"
            title_delay = 30

    pygame.display.flip()
    clock.tick(30)

sensor.stop()
pygame.quit()
