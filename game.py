import tkinter as tk
import random
import math
import time

class Player:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.width = 28
        self.height = 36
        self.vel_x = 0
        self.vel_y = 0
        self.speed = 6
        self.jump_power = 16
        self.on_ground = False
        self.facing_right = True
        self.animation_frame = 0
        self.size = 1
        self.invincible = False
        self.invincible_timer = 0
        
    def update(self, dt, tiles):
        if self.vel_x != 0:
            self.animation_frame += 0.4
        
        if self.invincible:
            self.invincible_timer -= dt
            if self.invincible_timer <= 0:
                self.invincible = False
                
        self.vel_y += 0.8
        if self.vel_y > 15:
            self.vel_y = 15
            
        self.x += self.vel_x
        self.handle_horizontal_collision(tiles)
        self.y += self.vel_y
        self.handle_vertical_collision(tiles)
        
    def handle_horizontal_collision(self, tiles):
        for tile in tiles:
            if (self.x + self.width > tile.x and self.x < tile.x + tile.width and
                self.y + self.height > tile.y and self.y < tile.y + tile.height):
                if self.vel_x > 0:
                    self.x = tile.x - self.width
                elif self.vel_x < 0:
                    self.x = tile.x + tile.width
                    
    def handle_vertical_collision(self, tiles):
        self.on_ground = False
        for tile in tiles:
            if (self.x + self.width > tile.x and self.x < tile.x + tile.width and
                self.y + self.height > tile.y and self.y < tile.y + tile.height):
                if self.vel_y > 0:
                    self.y = tile.y - self.height
                    self.vel_y = 0
                    self.on_ground = True
                elif self.vel_y < 0:
                    self.y = tile.y + tile.height
                    self.vel_y = 0

class Enemy:
    def __init__(self, x, y, enemy_type="goomba"):
        self.x = x
        self.y = y
        self.width = 24
        self.height = 24
        self.vel_x = -1.5
        self.alive = True
        self.type = enemy_type
        self.animation_frame = 0
        self.squashed = False
        self.squash_timer = 0
        
    def update(self, dt, tiles):
        if not self.alive:
            if self.squashed:
                self.squash_timer -= dt
                if self.squash_timer <= 0:
                    self.squashed = False
            return
            
        self.animation_frame += 0.15
        self.x += self.vel_x
        
        on_platform = False
        hit_wall = False
        
        for tile in tiles:
            if (self.x + self.width > tile.x and self.x < tile.x + tile.width and
                self.y + self.height > tile.y and self.y < tile.y + tile.height):
                hit_wall = True
                
            check_x = self.x + (self.width if self.vel_x > 0 else -5)
            if (check_x > tile.x and check_x < tile.x + tile.width and
                self.y + self.height >= tile.y and self.y + self.height <= tile.y + 10):
                on_platform = True
                
        if hit_wall or not on_platform:
            self.vel_x *= -1

class Tile:
    def __init__(self, x, y, tile_type="ground"):
        self.x = x
        self.y = y
        self.width = 32
        self.height = 32
        self.type = tile_type

class Coin:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.width = 20
        self.height = 20
        self.collected = False
        self.bob_offset = 0
        self.spin_frame = 0
        self.sparkle_timer = 0
        
    def update(self, dt):
        self.bob_offset += 0.12
        self.spin_frame += 0.25
        self.sparkle_timer += dt

class PowerUp:
    def __init__(self, x, y, power_type="mushroom"):
        self.x = x
        self.y = y
        self.width = 24
        self.height = 24
        self.type = power_type
        self.collected = False
        self.vel_x = 1.2
        self.vel_y = 0
        
    def update(self, dt, tiles):
        if self.collected:
            return
            
        self.vel_y += 0.5
        if self.vel_y > 10:
            self.vel_y = 10
            
        self.x += self.vel_x
        self.y += self.vel_y
        
        for tile in tiles:
            if (self.x + self.width > tile.x and self.x < tile.x + tile.width and
                self.y + self.height > tile.y and self.y < tile.y + tile.height):
                if self.vel_y > 0:
                    self.y = tile.y - self.height
                    self.vel_y = 0
                elif self.vel_x > 0:
                    self.vel_x = -1.2
                elif self.vel_x < 0:
                    self.vel_x = 1.2

class Particle:
    def __init__(self, x, y, vel_x, vel_y, color, life, size=3):
        self.x = x
        self.y = y
        self.vel_x = vel_x
        self.vel_y = vel_y
        self.color = color
        self.life = life
        self.max_life = life
        self.size = size
        
    def update(self, dt):
        self.x += self.vel_x
        self.y += self.vel_y
        self.vel_y += 0.4
        self.life -= dt
        return self.life > 0

class Game:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Super Mario Spectacular - Python 3.14.0")
        self.root.resizable(False, False)
        
        self.width = 800
        self.height = 600
        self.canvas = tk.Canvas(self.root, width=self.width, height=self.height, bg='#87CEEB')
        self.canvas.pack()
        
        self.state = "menu"
        self.score = 0
        self.lives = 3
        self.camera_x = 0
        self.world_width = 3200
        self.time_left = 400
        
        self.player = Player(100, 400)
        self.tiles = []
        self.enemies = []
        self.coins = []
        self.powerups = []
        self.particles = []
        
        self.keys = set()
        self.root.bind('<KeyPress>', self.key_press)
        self.root.bind('<KeyRelease>', self.key_release)
        self.root.focus_set()
        
        self.create_level()
        self.last_time = time.time()
        self.game_loop()
        
    def key_press(self, event):
        self.keys.add(event.keysym.lower())
        
    def key_release(self, event):
        self.keys.discard(event.keysym.lower())
        
    def create_level(self):
        self.tiles = []
        self.enemies = []
        self.coins = []
        self.powerups = []
        self.particles = []
        
        for x in range(0, self.world_width, 32):
            if not ((200 <= x <= 280) or (600 <= x <= 720) or (1200 <= x <= 1360) or (2000 <= x <= 2200)):
                self.tiles.append(Tile(x, self.height - 64, "ground"))
                
        platform_data = [
            (320, 450, 3), (500, 350, 2), (700, 250, 3),
            (900, 400, 2), (1100, 300, 2), (1400, 200, 3),
            (1600, 350, 1), (1750, 250, 1), (1900, 400, 2),
            (2250, 300, 2), (2500, 200, 1), (2700, 350, 2),
            (2900, 250, 3)
        ]
        
        for x, y, count in platform_data:
            for i in range(count):
                self.tiles.append(Tile(x + i * 32, y, "platform"))
                
        coin_positions = [350, 550, 750, 950, 1150, 1450, 1650, 1800, 1950, 2300, 2550, 2750, 2950]
        for x in coin_positions:
            y = 200 + random.randint(0, 200)
            self.coins.append(Coin(x, y))
            
        enemy_positions = [400, 850, 1500, 1850, 2350, 2800]
        for i, x in enumerate(enemy_positions):
            enemy_type = "goomba" if i < 3 else "koopa"
            enemy = Enemy(x, self.height - 88, enemy_type)
            enemy.vel_x = -(1.5 + i * 0.4)
            self.enemies.append(enemy)
            
        powerup_positions = [600, 1300, 2100]
        for x in powerup_positions:
            self.powerups.append(PowerUp(x, 400, "mushroom"))
            
        self.flag = {'x': self.world_width - 100, 'y': 300}
        
    def update_camera(self):
        target_x = self.player.x - self.width // 3
        self.camera_x += (target_x - self.camera_x) * 0.12
        self.camera_x = max(0, min(self.camera_x, self.world_width - self.width))
        
    def check_collisions(self):
        for enemy in self.enemies:
            if (enemy.alive and
                self.player.x + self.player.width > enemy.x and
                self.player.x < enemy.x + enemy.width and
                self.player.y + self.player.height > enemy.y and
                self.player.y < enemy.y + enemy.height):
                
                if self.player.vel_y > 0 and self.player.y < enemy.y:
                    enemy.alive = False
                    enemy.squashed = True
                    enemy.squash_timer = 0.8
                    self.player.vel_y = -12
                    self.score += 100
                    for _ in range(8):
                        self.particles.append(Particle(
                            enemy.x + enemy.width//2, enemy.y,
                            random.uniform(-4, 4), random.uniform(-6, -2),
                            random.choice(['yellow', 'orange', 'red']), 1.2, random.randint(2, 5)
                        ))
                else:
                    if not self.player.invincible:
                        if self.player.size > 1:
                            self.player.size = 1
                            self.player.height = 36
                            self.player.invincible = True
                            self.player.invincible_timer = 2.5
                        else:
                            self.lives -= 1
                            if self.lives <= 0:
                                self.state = "game_over"
                            else:
                                self.player.x = 100
                                self.player.y = 400
                                self.camera_x = 0
                                self.player.invincible = True
                                self.player.invincible_timer = 2.5
                        
        for coin in self.coins:
            if (not coin.collected and
                abs(self.player.x - coin.x) < 30 and
                abs(self.player.y - coin.y) < 30):
                coin.collected = True
                self.score += 50
                for _ in range(6):
                    self.particles.append(Particle(
                        coin.x, coin.y,
                        random.uniform(-3, 3), random.uniform(-4, -1),
                        random.choice(['gold', 'yellow', 'orange']), 1.0, random.randint(2, 4)
                    ))
                    
        for powerup in self.powerups:
            if (not powerup.collected and
                abs(self.player.x - powerup.x) < 30 and
                abs(self.player.y - powerup.y) < 30):
                powerup.collected = True
                if powerup.type == "mushroom":
                    if self.player.size == 1:
                        self.player.size = 2
                        self.player.height = 44
                        self.score += 1000
                        
        if (self.player.x + self.player.width > self.flag['x'] and
            self.player.x < self.flag['x'] + 30):
            self.score += 1000 + int(self.time_left * 10)
            self.state = "win"
            
        if self.player.y > self.height + 100:
            self.lives -= 1
            if self.lives <= 0:
                self.state = "game_over"
            else:
                self.player.x = 100
                self.player.y = 400
                self.camera_x = 0
                
    def handle_input(self):
        if self.state == "playing":
            self.player.vel_x = 0
            
            if 'left' in self.keys or 'a' in self.keys:
                self.player.vel_x = -self.player.speed
                self.player.facing_right = False
            if 'right' in self.keys or 'd' in self.keys:
                self.player.vel_x = self.player.speed
                self.player.facing_right = True
            if ('space' in self.keys or 'up' in self.keys) and self.player.on_ground:
                self.player.vel_y = -self.player.jump_power
                self.player.on_ground = False
                
        elif self.state == "menu":
            if 'space' in self.keys or 'return' in self.keys:
                self.state = "playing"
                self.reset_game()
                
        elif self.state in ["game_over", "win"]:
            if 'r' in self.keys:
                self.state = "playing"
                self.reset_game()
            elif 'escape' in self.keys or 'q' in self.keys:
                self.state = "menu"
                
    def update_game_timer(self, dt):
        if self.state == "playing":
            self.time_left -= dt
            if self.time_left <= 0:
                self.lives -= 1
                if self.lives <= 0:
                    self.state = "game_over"
                else:
                    self.time_left = 400
                    self.player.x = 100
                    self.player.y = 400
                    self.camera_x = 0
                    
    def reset_game(self):
        self.score = 0
        self.lives = 3
        self.camera_x = 0
        self.time_left = 400
        self.player = Player(100, 400)
        self.create_level()
        
    def draw_background(self):
        # Dynamic sky with time-based colors
        time_factor = max(0, self.time_left / 400)
        for i in range(0, self.height // 2, 6):
            r = int(135 + (i / (self.height // 2)) * 60 * time_factor)
            g = int(206 - (i / (self.height // 2)) * 40)
            b = int(255 - (i / (self.height // 2)) * 30)
            color = f"#{r:02x}{g:02x}{b:02x}"
            self.canvas.create_rectangle(0, i, self.width, i + 6, fill=color, outline=color)
            
        # Animated mountains with depth
        mountain_offset = self.camera_x * 0.15
        for layer in range(3):
            for i in range(4):
                x = (i * 250 - mountain_offset * (layer + 1)) % (self.width + 300)
                height = 120 - layer * 30
                y_base = self.height // 2 + layer * 20
                points = [x, y_base, x + 80, y_base - height, x + 160, y_base - height//2, x + 240, y_base]
                shade = 100 - layer * 20
                color = f"#{shade:02x}{shade//2:02x}{shade//3:02x}"
                self.canvas.create_polygon(points, fill=color, outline='')
            
        # Parallax clouds with shadows
        cloud_offset = self.camera_x * 0.25
        for i in range(8):
            x = (i * 120 - cloud_offset) % (self.width + 150)
            y = 50 + (i % 4) * 20 + math.sin(time.time() + i) * 5
            self.draw_enhanced_cloud(x, y, 1 + (i % 3) * 0.3)
            
        # Dynamic sun/moon with rays
        celestial_x, celestial_y = 680, 70
        if time_factor > 0.3:
            # Sun with rays
            self.canvas.create_oval(celestial_x-25, celestial_y-25, celestial_x+25, celestial_y+25, 
                                  fill='#FFD700', outline='#FFA500', width=3)
            for angle in range(0, 360, 45):
                rad = math.radians(angle + time.time() * 20)
                x1 = celestial_x + math.cos(rad) * 30
                y1 = celestial_y + math.sin(rad) * 30
                x2 = celestial_x + math.cos(rad) * 40
                y2 = celestial_y + math.sin(rad) * 40
                self.canvas.create_line(x1, y1, x2, y2, fill='#FFD700', width=2)
        else:
            # Moon with glow
            self.canvas.create_oval(celestial_x-30, celestial_y-30, celestial_x+30, celestial_y+30, 
                                  fill='#E6E6FA', outline='#D3D3D3', width=2)
            self.canvas.create_oval(celestial_x-35, celestial_y-35, celestial_x+35, celestial_y+35, 
                                  fill='', outline='#E6E6FA', width=1)
            
    def draw_enhanced_cloud(self, x, y, scale):
        # Cloud with multiple layers for depth
        base_size = 15 * scale
        self.canvas.create_oval(x-base_size*1.5, y-base_size*0.6, x+base_size*1.5, y+base_size*0.6, 
                              fill='white', outline='lightgray')
        self.canvas.create_oval(x-base_size, y-base_size, x+base_size, y+base_size*0.3, 
                              fill='white', outline='lightgray')
        self.canvas.create_oval(x-base_size*0.3, y-base_size*0.8, x+base_size*1.8, y+base_size*0.5, 
                              fill='white', outline='lightgray')
        
    def draw_player(self):
        x = self.player.x - self.camera_x
        y = self.player.y
        
        # Invincibility flashing
        if self.player.invincible and int(self.player.invincible_timer * 12) % 2:
            return
            
        # Enhanced Mario with detailed features
        scale = self.player.size
        walk_offset = int(self.player.animation_frame) % 2
        
        # Body with shading
        body_y = y + 10 + walk_offset
        self.canvas.create_rectangle(x + 6, body_y, x + 22, body_y + 14*scale, 
                                   fill='#DC143C', outline='#8B0000', width=2)
        # Body highlight
        self.canvas.create_rectangle(x + 7, body_y + 1, x + 12, body_y + 6, 
                                   fill='#FF6B6B', outline='')
        
        # Overalls with details
        self.canvas.create_rectangle(x + 8, y + 18, x + 20, y + self.player.height, 
                                   fill='#0066CC', outline='#003366', width=2)
        # Overall straps
        self.canvas.create_rectangle(x + 10, y + 12, x + 12, y + 20, fill='#0066CC', outline='#003366')
        self.canvas.create_rectangle(x + 16, y + 12, x + 18, y + 20, fill='#0066CC', outline='#003366')
        
        # Head with shading
        head_size = 14 * scale
        self.canvas.create_oval(x + 7, y, x + 7 + head_size, y + head_size, 
                              fill='#FFDBAC', outline='#D2B48C', width=2)
        # Head highlight
        self.canvas.create_oval(x + 9, y + 2, x + 13, y + 6, fill='#FFE4B5', outline='')
        
        # Enhanced hat with logo
        self.canvas.create_arc(x + 5, y - 3, x + 23, y + 10*scale, start=0, extent=180, 
                             fill='#DC143C', outline='#8B0000', width=2)
        # Hat logo (M)
        self.canvas.create_text(x + 14, y + 2, text="M", fill='white', font=('Arial', 8, 'bold'))
        
        # Detailed eyes with pupils
        eye_y = y + 4*scale
        self.canvas.create_oval(x + 9, eye_y, x + 12, eye_y + 3, fill='white', outline='black')
        self.canvas.create_oval(x + 16, eye_y, x + 19, eye_y + 3, fill='white', outline='black')
        # Pupils
        pupil_offset = 1 if self.player.facing_right else -1
        self.canvas.create_oval(x + 10 + pupil_offset, eye_y + 1, x + 11 + pupil_offset, eye_y + 2, fill='black')
        self.canvas.create_oval(x + 17 + pupil_offset, eye_y + 1, x + 18 + pupil_offset, eye_y + 2, fill='black')
        
        # Enhanced mustache
        mustache_y = y + 7*scale
        self.canvas.create_oval(x + 10, mustache_y, x + 18, mustache_y + 3, fill='#8B4513', outline='#654321')
        
        # Nose
        self.canvas.create_oval(x + 13, y + 6*scale, x + 15, y + 8*scale, fill='#FFDBAC', outline='#D2B48C')
        
        # Arms when jumping
        if not self.player.on_ground:
            self.canvas.create_oval(x + 2, y + 14, x + 8, y + 18, fill='#FFDBAC', outline='#D2B48C')
            self.canvas.create_oval(x + 20, y + 14, x + 26, y + 18, fill='#FFDBAC', outline='#D2B48C')
            
        # Shoes with laces
        shoe_y = y + self.player.height - 6
        self.canvas.create_oval(x + 6, shoe_y, x + 12, shoe_y + 6, fill='#8B4513', outline='#654321', width=2)
        self.canvas.create_oval(x + 16, shoe_y, x + 22, shoe_y + 6, fill='#8B4513', outline='#654321', width=2)
        
    def draw_tiles(self):
        for tile in self.tiles:
            x = tile.x - self.camera_x
            if -50 < x < self.width + 50:
                if tile.type == "ground":
                    # Enhanced ground with texture
                    self.canvas.create_rectangle(x, tile.y, x + tile.width, tile.y + tile.height, 
                                               fill='#8B4513', outline='#654321', width=2)
                    # Grass layer with individual blades
                    self.canvas.create_rectangle(x, tile.y, x + tile.width, tile.y + 8, 
                                               fill='#32CD32', outline='#228B22', width=1)
                    # Grass texture
                    for i in range(0, tile.width, 3):
                        blade_height = random.randint(3, 6)
                        self.canvas.create_line(x + i, tile.y, x + i, tile.y + blade_height, 
                                              fill='#228B22', width=1)
                    # Dirt texture
                    for i in range(3):
                        dot_x = x + random.randint(2, tile.width-2)
                        dot_y = tile.y + random.randint(10, tile.height-2)
                        self.canvas.create_oval(dot_x, dot_y, dot_x+2, dot_y+2, fill='#654321', outline='')
                else:
                    # Enhanced floating platforms
                    self.canvas.create_rectangle(x, tile.y, x + tile.width, tile.y + tile.height, 
                                               fill='#CD853F', outline='#8B4513', width=3)
                    # Wood grain effect
                    for i in range(tile.y + 4, tile.y + tile.height, 3):
                        self.canvas.create_line(x + 2, i, x + tile.width - 2, i, fill='#8B4513', width=1)
                    # Metal corners
                    corner_size = 4
                    self.canvas.create_rectangle(x, tile.y, x + corner_size, tile.y + corner_size, 
                                               fill='silver', outline='gray')
                    self.canvas.create_rectangle(x + tile.width - corner_size, tile.y, 
                                               x + tile.width, tile.y + corner_size, 
                                               fill='silver', outline='gray')
                        
    def draw_enemies(self):
        for enemy in self.enemies:
            x = enemy.x - self.camera_x
            if -50 < x < self.width + 50:
                if enemy.squashed:
                    self.canvas.create_oval(x, enemy.y + enemy.height - 6, 
                                          x + enemy.width, enemy.y + enemy.height, 
                                          fill='brown', outline='black', width=2)
                elif enemy.alive:
                    anim_offset = int(enemy.animation_frame * 3) % 2
                    
                    if enemy.type == "goomba":
                        # Enhanced Goomba
                        self.canvas.create_oval(x, enemy.y + anim_offset, 
                                              x + enemy.width, enemy.y + enemy.height, 
                                              fill='#8B4513', outline='#654321', width=2)
                        # Goomba face
                        eye_y = enemy.y + 6 + anim_offset
                        self.canvas.create_oval(x + 5, eye_y, x + 8, eye_y + 3, fill='white', outline='black')
                        self.canvas.create_oval(x + 16, eye_y, x + 19, eye_y + 3, fill='white', outline='black')
                        self.canvas.create_oval(x + 6, eye_y + 1, x + 7, eye_y + 2, fill='black')
                        self.canvas.create_oval(x + 17, eye_y + 1, x + 18, eye_y + 2, fill='black')
                        # Angry eyebrows
                        self.canvas.create_line(x + 4, eye_y - 1, x + 9, eye_y + 2, fill='black', width=2)
                        self.canvas.create_line(x + 15, eye_y + 2, x + 20, eye_y - 1, fill='black', width=2)
                        # Fangs
                        self.canvas.create_polygon([x + 8, eye_y + 6, x + 10, eye_y + 8, x + 12, eye_y + 6], 
                                                 fill='white', outline='black')
                        self.canvas.create_polygon([x + 12, eye_y + 6, x + 14, eye_y + 8, x + 16, eye_y + 6], 
                                                 fill='white', outline='black')
                    else:  # koopa
                        # Enhanced Koopa
                        self.canvas.create_oval(x, enemy.y, x + enemy.width, enemy.y + enemy.height, 
                                              fill='#228B22', outline='#006400', width=2)
                        # Shell pattern
                        self.canvas.create_arc(x + 3, enemy.y + 3, x + enemy.width - 3, enemy.y + enemy.height - 3,
                                             start=0, extent=180, outline='#FFD700', width=3)
                        # Shell segments
                        for i in range(3):
                            seg_y = enemy.y + 6 + i * 4
                            self.canvas.create_arc(x + 4, seg_y, x + enemy.width - 4, seg_y + 6,
                                                 start=0, extent=180, outline='#FFA500', width=1)
                        
    def draw_coins(self):
        for coin in self.coins:
            if not coin.collected:
                x = coin.x - self.camera_x
                if -50 < x < self.width + 50:
                    bob_y = coin.y + math.sin(coin.bob_offset) * 4
                    
                    # Enhanced spinning coin
                    spin_width = abs(math.sin(coin.spin_frame)) * 10 + 6
                    
                    # Coin glow effect
                    self.canvas.create_oval(x - spin_width - 2, bob_y - 12, x + spin_width + 2, bob_y + 12, 
                                          fill='#FFD700', outline='', stipple='gray25')
                    
                    # Main coin
                    self.canvas.create_oval(x - spin_width, bob_y - 10, x + spin_width, bob_y + 10, 
                                          fill='#FFD700', outline='#FFA500', width=3)
                    
                    # Coin details when visible
                    if spin_width > 8:
                        self.canvas.create_text(x, bob_y, text="$", fill='#FF8C00', font=('Arial', 12, 'bold'))
                        # Inner circle
                        self.canvas.create_oval(x - spin_width + 3, bob_y - 7, x + spin_width - 3, bob_y + 7, 
                                              fill='', outline='#FF8C00', width=2)
                        
                    # Sparkle effects
                    if coin.sparkle_timer > 0:
                        for i in range(3):
                            sparkle_x = x + random.randint(-15, 15)
                            sparkle_y = bob_y + random.randint(-15, 15)
                            self.canvas.create_text(sparkle_x, sparkle_y, text="✦", 
                                                  fill='yellow', font=('Arial', 6))
                        
    def draw_powerups(self):
        for powerup in self.powerups:
            if not powerup.collected:
                x = powerup.x - self.camera_x
                if -50 < x < self.width + 50:
                    if powerup.type == "mushroom":
                        # Enhanced mushroom
                        # Stem with texture
                        self.canvas.create_rectangle(x + 6, powerup.y + 12, x + powerup.width - 6, 
                                                   powerup.y + powerup.height, 
                                                   fill='#F5DEB3', outline='#D2B48C', width=2)
                        # Stem rings
                        for i in range(2):
                            ring_y = powerup.y + 14 + i * 4
                            self.canvas.create_line(x + 7, ring_y, x + powerup.width - 7, ring_y, 
                                                  fill='#D2B48C', width=1)
                        
                        # Cap with gradient effect
                        self.canvas.create_oval(x - 2, powerup.y, x + powerup.width + 2, powerup.y + 16, 
                                              fill='#DC143C', outline='#8B0000', width=3)
                        # Cap highlight
                        self.canvas.create_oval(x + 2, powerup.y + 2, x + 10, powerup.y + 8, 
                                              fill='#FF6B6B', outline='')
                        
                        # Enhanced spots
                        spots = [(x + 4, powerup.y + 4, 4), (x + 14, powerup.y + 6, 3), (x + 8, powerup.y + 10, 2)]
                        for spot_x, spot_y, size in spots:
                            self.canvas.create_oval(spot_x, spot_y, spot_x + size, spot_y + size, 
                                                  fill='white', outline='lightgray')
                        
    def draw_particles(self):
        for particle in self.particles:
            x = particle.x - self.camera_x
            if -50 < x < self.width + 50:
                alpha = particle.life / particle.max_life
                size = int(particle.size * alpha)
                if size > 0:
                    # Particle with glow
                    self.canvas.create_oval(x - size - 1, particle.y - size - 1, 
                                          x + size + 1, particle.y + size + 1, 
                                          fill=particle.color, outline='', stipple='gray25')
                    self.canvas.create_oval(x - size, particle.y - size, 
                                          x + size, particle.y + size, 
                                          fill=particle.color, outline='')
                          
    def draw_flag(self):
        x = self.flag['x'] - self.camera_x
        if -50 < x < self.width + 50:
            # Enhanced flag pole
            self.canvas.create_rectangle(x - 2, self.flag['y'], x + 2, self.height - 64, 
                                       fill='#8B4513', outline='#654321', width=2)
            # Pole segments
            for i in range(self.flag['y'], self.height - 64, 20):
                self.canvas.create_line(x - 2, i, x + 2, i, fill='#654321', width=1)
            
            # Animated flag
            flag_wave = math.sin(time.time() * 4) * 3
            points = [x, self.flag['y'], x + 50 + flag_wave, self.flag['y'] + 10, 
                     x + 45 + flag_wave, self.flag['y'] + 25, x, self.flag['y'] + 30]
            self.canvas.create_polygon(points, fill='#228B22', outline='#006400', width=3)
            
            # Flag details
            self.canvas.create_text(x + 25, self.flag['y'] + 15, text="★", fill='#FFD700', 
                                  font=('Arial', 16, 'bold'))
            self.canvas.create_text(x + 25, self.flag['y'] + 22, text="GOAL", fill='white', 
                                  font=('Arial', 8, 'bold'))
            
    def draw_hud(self):
        # Enhanced HUD with gradients
        self.canvas.create_rectangle(5, 5, 300, 95, fill='black', outline='white', width=3)
        self.canvas.create_rectangle(7, 7, 298, 93, fill='#1a1a1a', outline='gray')
        
        # Score with glow
        score_text = f"SCORE: {self.score:07d}"
        self.canvas.create_text(16, 21, text=score_text, fill='#FFD700', 
                              font=('Arial', 11, 'bold'), anchor='w')
        self.canvas.create_text(15, 20, text=score_text, fill='yellow', 
                              font=('Arial', 11, 'bold'), anchor='w')
        
        # Lives with heart animation
        heart_beat = 1 + math.sin(time.time() * 3) * 0.1
        lives_text = f"LIVES: {'♥' * self.lives}"
        self.canvas.create_text(15, 40, text=lives_text, fill='#FF1493', 
                              font=('Arial', int(11 * heart_beat), 'bold'), anchor='w')
        
        # Time with warning effects
        time_color = '#FF4500' if self.time_left < 100 else '#00FF00'
        if self.time_left < 50:
            time_color = '#FF0000' if int(time.time() * 4) % 2 else '#FFFF00'
        time_text = f"TIME: {int(self.time_left):03d}"
        self.canvas.create_text(15, 60, text=time_text, fill=time_color, 
                              font=('Arial', 11, 'bold'), anchor='w')
        
        # Enhanced progress bar
        progress = min(1.0, self.player.x / self.world_width)
        bar_width = 140
        self.canvas.create_rectangle(15, 75, 15 + bar_width, 85, fill='#333333', outline='white', width=2)
        
        # Progress gradient
        for i in range(int(bar_width * progress)):
            color_val = int(255 * (i / bar_width))
            color = f"#{255-color_val:02x}{color_val:02x}00"
            self.canvas.create_line(15 + i, 76, 15 + i, 84, fill=color)
            
        self.canvas.create_text(85, 80, text="PROGRESS", fill='white', font=('Arial', 8, 'bold'))
        
    def draw_menu(self):
        # Animated title with effects
        title_y = 120 + math.sin(time.time() * 2) * 8
        title_scale = 1 + math.sin(time.time() * 3) * 0.05
        
        # Title shadow
        self.canvas.create_text(402, title_y + 2, text="SUPER MARIO SPECTACULAR", 
                              fill='#8B0000', font=('Arial', int(32 * title_scale), 'bold'))
        # Main title
        self.canvas.create_text(400, title_y, text="SUPER MARIO SPECTACULAR", 
                              fill='#FF4500', font=('Arial', int(32 * title_scale), 'bold'))
        
        # Subtitle with glow
        self.canvas.create_text(400, 190, text="Python 3.14.0 Ultimate Edition", 
                              fill='#4169E1', font=('Arial', 16, 'bold'))
        
        # Animated menu options
        blink = int(time.time() * 3) % 2
        play_color = '#FFFF00' if blink else '#FFD700'
        
        self.canvas.create_text(400, 300, text="Press SPACE or ENTER to Play", 
                              fill=play_color, font=('Arial', 20, 'bold'))
        
        # Enhanced controls display
        controls = [
            "ENHANCED CONTROLS:",
            "Arrow Keys or WASD - Move Mario",
            "SPACE or UP - Super Jump",
            "R - Restart Game",
            "ESC - Return to Menu"
        ]
        
        for i, control in enumerate(controls):
            color = '#FFD700' if i == 0 else '#E0E0E0'
            font_size = 16 if i == 0 else 13
            weight = 'bold' if i == 0 else 'normal'
            self.canvas.create_text(400, 370 + i * 28, text=control, 
                                  fill=color, font=('Arial', font_size, weight))
        
        # Feature highlights with icons
        features_y = 520
        self.canvas.create_text(400, features_y, 
                              text="★ Enhanced Graphics ★ Smooth Animations ★ Particle Effects ★ Dynamic Scenery ★", 
                              fill='#32CD32', font=('Arial', 12, 'bold'))
        
        # Floating particles in menu
        for i in range(5):
            particle_x = 100 + i * 150 + math.sin(time.time() + i) * 30
            particle_y = 250 + math.cos(time.time() * 2 + i) * 20
            self.canvas.create_text(particle_x, particle_y, text="✦", 
                                  fill=random.choice(['gold', 'yellow', 'orange']), 
                                  font=('Arial', random.randint(8, 12)))
        
    def draw_game_over(self):
        # Dramatic game over with effects
        self.canvas.create_rectangle(100, 100, 700, 500, fill='black', outline='red', width=5)
        self.canvas.create_rectangle(105, 105, 695, 495, fill='#1a0000', outline='#8B0000', width=2)
        
        # Animated "GAME OVER" with shake
        shake_x = random.randint(-3, 3)
        shake_y = random.randint(-3, 3)
        self.canvas.create_text(400 + shake_x + 2, 180 + shake_y + 2, text="GAME OVER", 
                              fill='#8B0000', font=('Arial', 36, 'bold'))
        self.canvas.create_text(400 + shake_x, 180 + shake_y, text="GAME OVER", 
                              fill='#FF0000', font=('Arial', 36, 'bold'))
        
        # Enhanced stats with icons
        stats = [
            f"💰 Final Score: {self.score:,}",
            f"🏃 Distance: {int(self.player.x)}m",
            f"🪙 Coins: {sum(1 for coin in self.coins if coin.collected)}",
            f"👹 Enemies Defeated: {sum(1 for enemy in self.enemies if not enemy.alive)}"
        ]
        
        for i, stat in enumerate(stats):
            self.canvas.create_text(400, 250 + i * 30, text=stat, 
                                  fill='white', font=('Arial', 16, 'bold'))
        
        # Animated options
        blink = int(time.time() * 2) % 2
        restart_color = '#FFFF00' if blink else '#FFD700'
        
        self.canvas.create_text(400, 420, text="Press R to Restart", 
                              fill=restart_color, font=('Arial', 18, 'bold'))
        self.canvas.create_text(400, 450, text="Press ESC for Menu", 
                              fill='#87CEEB', font=('Arial', 18, 'bold'))
        
    def draw_win(self):
        # Victory celebration with fireworks
        self.canvas.create_rectangle(100, 100, 700, 500, fill='black', outline='gold', width=5)
        self.canvas.create_rectangle(105, 105, 695, 495, fill='#001a00', outline='#FFD700', width=2)
        
        # Animated victory text
        bounce = math.sin(time.time() * 6) * 5
        self.canvas.create_text(400, 160 + bounce + 2, text="VICTORY!", 
                              fill='#B8860B', font=('Arial', 40, 'bold'))
        self.canvas.create_text(400, 160 + bounce, text="VICTORY!", 
                              fill='#FFD700', font=('Arial', 40, 'bold'))
        
        # Firework particles
        for i in range(15):
            firework_x = 150 + i * 35 + math.sin(time.time() * 3 + i) * 40
            firework_y = 200 + math.cos(time.time() * 4 + i) * 30
            colors = ['red', 'yellow', 'blue', 'green', 'purple', 'orange']
            self.canvas.create_text(firework_x, firework_y, text="✦", 
                                  fill=random.choice(colors), 
                                  font=('Arial', random.randint(10, 16)))
        
        # Enhanced final stats
        time_bonus = max(0, int(self.time_left * 10))
        total_score = self.score + time_bonus
        
        stats = [
            f"Base Score: {self.score:,}",
            f"Time Bonus: {time_bonus:,}",
            f"TOTAL SCORE: {total_score:,}"
        ]
        
        for i, stat in enumerate(stats):
            color = '#FFD700' if i == 2 else 'white'
            size = 20 if i == 2 else 16
            self.canvas.create_text(400, 280 + i * 35, text=stat, 
                                  fill=color, font=('Arial', size, 'bold'))
        
        # Performance grade with effects
        if total_score > 15000:
            grade, grade_color = "★ S+ RANK - LEGENDARY! ★", '#FFD700'
        elif total_score > 10000:
            grade, grade_color = "★ S RANK - PERFECT! ★", '#C0C0C0'
        elif total_score > 7000:
            grade, grade_color = "A RANK - EXCELLENT!", '#CD7F32'
        elif total_score > 5000:
            grade, grade_color = "B RANK - GOOD!", '#FFA500'
        else:
            grade, grade_color = "C RANK - TRY AGAIN!", '#FF4500'
            
        grade_pulse = 1 + math.sin(time.time() * 4) * 0.1
        self.canvas.create_text(400, 400, text=grade, fill=grade_color, 
                              font=('Arial', int(18 * grade_pulse), 'bold'))
        
        self.canvas.create_text(400, 450, text="Press R to Play Again | Press ESC for Menu", 
                              fill='yellow', font=('Arial', 14, 'bold'))
        
    def update_game(self):
        current_time = time.time()
        dt = current_time - self.last_time
        self.last_time = current_time
        
        if self.state == "playing":
            self.player.update(dt, self.tiles)
            
            for enemy in self.enemies:
                enemy.update(dt, self.tiles)
                
            for coin in self.coins:
                coin.update(dt)
                
            for powerup in self.powerups:
                powerup.update(dt, self.tiles)
                
            self.particles = [p for p in self.particles if p.update(dt)]
                
            self.update_camera()
            self.check_collisions()
            self.update_game_timer(dt)
            
        self.handle_input()
        
    def draw_game(self):
        self.canvas.delete("all")
        
        if self.state == "menu":
            self.draw_menu()
        elif self.state == "playing":
            self.draw_background()
            self.draw_tiles()
            self.draw_coins()
            self.draw_powerups()
            self.draw_enemies()
            self.draw_particles()
            self.draw_flag()
            self.draw_player()
            self.draw_hud()
        elif self.state == "game_over":
            self.draw_game_over()
        elif self.state == "win":
            self.draw_win()
            
    def game_loop(self):
        self.update_game()
        self.draw_game()
        self.root.after(16, self.game_loop)
        
    def run(self):
        self.root.mainloop()

if __name__ == "__main__":
    game = Game()
    game.run()