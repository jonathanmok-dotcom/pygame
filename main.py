import pygame
import sys
import random
import json
import math

# --- Game Constants ---
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
FPS = 60
BG_COLOR = (12, 12, 28)
RETRO_SCANLINE_COLOR = (255, 255, 255, 20)

# World and Level Structure
WORLDS = [
    {"name": "Grassland", "levels": 15, "theme": "green", "bg_color": (100, 200, 100)},
    {"name": "Desert", "levels": 18, "theme": "yellow", "bg_color": (200, 180, 100)},
    {"name": "Ice", "levels": 16, "theme": "blue", "bg_color": (150, 200, 255)},
    {"name": "Fire", "levels": 20, "theme": "red", "bg_color": (200, 100, 100)},
    {"name": "Castle", "levels": 1, "theme": "purple", "bg_color": (150, 100, 200)}
]

# Characters
CHARACTERS = [
    {
        "name": "Hayden",
        "color": (75, 150, 255),
        "speed": 500,
        "jump": 520,
        "hair_color": (240, 220, 100),
        "skin_color": (170, 110, 65),
        "hair_style": "spiky"
    },
    {
        "name": "Jonathan",
        "color": (255, 170, 60),
        "speed": 280,
        "jump": 560,
        "hair_color": (90, 50, 20),
        "skin_color": (255, 220, 190),
        "hair_style": "side"
    },
    {
        "name": "Abner",
        "color": (120, 220, 120),
        "speed": 320,
        "jump": 480,
        "hair_color": (40, 40, 40),
        "skin_color": (245, 205, 170),
        "hair_style": "mohawk"
    }
]

# Gamemodes
GAMEMODES = {
    "normal": {"name": "Normal", "description": "Standard gameplay"},
    "speed": {"name": "Speed Run", "description": "Faster enemies, more coins"},
    "defense": {"name": "Defense", "description": "Extra lives, slower enemies"},
    "chaos": {"name": "Chaos", "description": "Random power-ups and effects"}
}

GRAVITY = 1000
PLAYER_SPEED = 300

# Animation frames (placeholder - would need actual sprite sheets)
ANIMATION_FRAMES = {
    "walk": ["frame1", "frame2", "frame3", "frame4"],
    "jump": ["jump_frame"],
    "idle": ["idle_frame"]
}


def show_character_select(screen):
    """Display character selection menu and return chosen character."""
    font_large = pygame.font.SysFont(None, 52)
    font_medium = pygame.font.SysFont(None, 34)
    font_small = pygame.font.SysFont(None, 22)
    
    selected_character = 0
    
    while True:
        screen.fill((18, 34, 76))
        
        # Soft gradient background
        for i in range(8):
            alpha = int(255 * (1 - i / 8))
            overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT // 8), pygame.SRCALPHA)
            overlay.fill((40, 80, 180, alpha))
            screen.blit(overlay, (0, i * SCREEN_HEIGHT // 8))
        
        title_text = font_large.render("Pick Your Runner", True, (255, 255, 230))
        screen.blit(title_text, (SCREEN_WIDTH // 2 - title_text.get_width() // 2, 34))
        
        subtitle = font_small.render("Hayden, Jonathan, and Abner are ready to race.", True, (210, 210, 240))
        screen.blit(subtitle, (SCREEN_WIDTH // 2 - subtitle.get_width() // 2, 92))
        
        # Draw character options
        for i, char in enumerate(CHARACTERS):
            x = 150 + i * 220
            y = 230
            box_width = 180
            box_height = 280
            box_rect = pygame.Rect(x - box_width // 2, y - 90, box_width, box_height)
            is_selected = i == selected_character
            border_color = (255, 225, 180) if is_selected else (120, 140, 170)
            inner_color = (20, 40, 75) if is_selected else (18, 32, 64)
            pygame.draw.rect(screen, inner_color, box_rect, border_radius=18)
            pygame.draw.rect(screen, border_color, box_rect, 4 if is_selected else 2, border_radius=18)
            
            # Character portrait bubble
            bubble_center = (x, y - 20)
            bubble_radius = 60
            pygame.draw.circle(screen, (14, 24, 50), bubble_center, bubble_radius)
            pygame.draw.circle(screen, border_color, bubble_center, bubble_radius, 3)
            
            draw_character(screen, x - 20, y - 75, char, True, 'idle', 0, scale=1.0)
            
            # Character name
            name_color = (255, 255, 255) if is_selected else (190, 200, 220)
            name_text = font_medium.render(char["name"], True, name_color)
            screen.blit(name_text, (x - name_text.get_width() // 2, y + 30))
            
            # Character stats
            stats_text = font_small.render(f"Speed {char['speed']}   Jump {char['jump']}", True, (200, 200, 230))
            screen.blit(stats_text, (x - stats_text.get_width() // 2, y + 70))
            
            if is_selected:
                trait = "Speedster" if char['name'] == 'Hayden' else "High Jump" if char['name'] == 'Jonathan' else "Balanced"
                trait_text = font_small.render(trait, True, (255, 230, 170))
                screen.blit(trait_text, (x - trait_text.get_width() // 2, y + 100))
        
        # Instructions
        instr_text = font_medium.render("Use A/D or ←/→ to choose, SPACE to confirm", True, (235, 235, 235))
        screen.blit(instr_text, (SCREEN_WIDTH // 2 - instr_text.get_width() // 2, SCREEN_HEIGHT - 90))
        
        hint_text = font_small.render("Press Esc at any time to quit", True, (180, 180, 210))
        screen.blit(hint_text, (SCREEN_WIDTH // 2 - hint_text.get_width() // 2, SCREEN_HEIGHT - 60))
        
        pygame.display.flip()
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_a, pygame.K_LEFT):
                    selected_character = (selected_character - 1) % len(CHARACTERS)
                elif event.key in (pygame.K_d, pygame.K_RIGHT):
                    selected_character = (selected_character + 1) % len(CHARACTERS)
                elif event.key == pygame.K_SPACE:
                    return CHARACTERS[selected_character]
                elif event.key == pygame.K_ESCAPE:
                    pygame.quit()
                    sys.exit()

def show_world_select(screen, completed_worlds):
    """Display world selection menu."""
    font_large = pygame.font.SysFont(None, 48)
    font_medium = pygame.font.SysFont(None, 36)
    
    selected_world = 0
    
    while True:
        screen.fill((30, 50, 80))
        
        title_text = font_large.render("World Select", True, (255, 255, 255))
        screen.blit(title_text, (SCREEN_WIDTH // 2 - 120, 30))
        
        # Draw world options
        for i, world in enumerate(WORLDS):
            x = 150 + (i % 3) * 200
            y = 120 + (i // 3) * 150
            
            # World box
            if i <= completed_worlds:
                color = world["bg_color"] if i == selected_world else (80, 80, 80)
                pygame.draw.rect(screen, color, (x - 60, y - 30, 120, 60))
                
                # World name
                name_color = (255, 255, 255) if i == selected_world else (200, 200, 200)
                name_text = font_medium.render(world["name"], True, name_color)
                screen.blit(name_text, (x - 40, y - 15))
                
                # Level count
                level_text = font_medium.render(f"{world['levels']} Levels", True, (220, 220, 220))
                screen.blit(level_text, (x - 45, y + 15))
            else:
                # Locked world
                pygame.draw.rect(screen, (50, 50, 50), (x - 60, y - 30, 120, 60))
                lock_text = font_medium.render("LOCKED", True, (150, 150, 150))
                screen.blit(lock_text, (x - 35, y - 10))
        
        # Instructions
        instr_text = font_medium.render("Use Arrow Keys to select, SPACE to confirm", True, (255, 255, 255))
        screen.blit(instr_text, (SCREEN_WIDTH // 2 - 200, SCREEN_HEIGHT - 80))
        
        pygame.display.flip()
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_LEFT:
                    selected_world = max(0, selected_world - 1)
                elif event.key == pygame.K_RIGHT:
                    selected_world = min(len(WORLDS) - 1, selected_world + 1)
                elif event.key == pygame.K_UP:
                    selected_world = max(0, selected_world - 3)
                elif event.key == pygame.K_DOWN:
                    selected_world = min(len(WORLDS) - 1, selected_world + 3)
                elif event.key == pygame.K_SPACE and selected_world <= completed_worlds:
                    return selected_world


def show_level_select(screen, world_index, completed_levels):
    """Display level selection for a world."""
    font_large = pygame.font.SysFont(None, 48)
    font_medium = pygame.font.SysFont(None, 36)
    
    world = WORLDS[world_index]
    selected_level = 0
    
    while True:
        screen.fill(world["bg_color"])
        
        title_text = font_large.render(f"{world['name']} World", True, (255, 255, 255))
        screen.blit(title_text, (SCREEN_WIDTH // 2 - 120, 30))
        
        # Draw level grid
        levels_per_row = 5
        for level in range(world["levels"]):
            row = level // levels_per_row
            col = level % levels_per_row
            
            x = 100 + col * 120
            y = 120 + row * 100
            
            # Level box
            if level <= completed_levels:
                color = (100, 200, 100) if level == selected_level else (150, 150, 150)
                pygame.draw.rect(screen, color, (x - 25, y - 20, 50, 40))
                
                # Level number
                num_color = (255, 255, 255) if level == selected_level else (220, 220, 220)
                num_text = font_medium.render(str(level + 1), True, num_color)
                screen.blit(num_text, (x - 10, y - 10))
            else:
                # Locked level
                pygame.draw.rect(screen, (100, 100, 100), (x - 25, y - 20, 50, 40))
                lock_text = font_medium.render("?", True, (150, 150, 150))
                screen.blit(lock_text, (x - 5, y - 10))
        
        # Boss level (last level)
        if world_index < len(WORLDS) - 1:  # Not the final castle world
            boss_x = SCREEN_WIDTH - 100
            boss_y = SCREEN_HEIGHT - 100
            pygame.draw.rect(screen, (200, 100, 100), (boss_x - 40, boss_y - 30, 80, 60))
            boss_text = font_medium.render("BOSS", True, (255, 255, 255))
            screen.blit(boss_text, (boss_x - 25, boss_y - 15))
        
        # Instructions
        instr_text = font_medium.render("Use Arrow Keys to select, SPACE to play", True, (255, 255, 255))
        screen.blit(instr_text, (SCREEN_WIDTH // 2 - 180, SCREEN_HEIGHT - 50))
        
        pygame.display.flip()
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_LEFT:
                    selected_level = max(0, selected_level - 1)
                elif event.key == pygame.K_RIGHT:
                    selected_level = min(world["levels"] - 1, selected_level + 1)
                elif event.key == pygame.K_UP:
                    selected_level = max(0, selected_level - levels_per_row)
                elif event.key == pygame.K_DOWN:
                    selected_level = min(world["levels"] - 1, selected_level + levels_per_row)
                elif event.key == pygame.K_SPACE and selected_level <= completed_levels:
                    return selected_level


def show_gamemode_select(screen):
    """Display gamemode selection menu."""
    font_large = pygame.font.SysFont(None, 48)
    font_medium = pygame.font.SysFont(None, 36)
    font_small = pygame.font.SysFont(None, 24)
    
    selected_mode = 0
    gamemode_keys = list(GAMEMODES.keys())
    
    while True:
        screen.fill((80, 50, 120))
        
        title_text = font_large.render("Choose Gamemode", True, (255, 255, 255))
        screen.blit(title_text, (SCREEN_WIDTH // 2 - 140, 50))
        
        # Draw gamemode options
        for i, mode_key in enumerate(gamemode_keys):
            mode = GAMEMODES[mode_key]
            x = SCREEN_WIDTH // 2
            y = 150 + i * 80
            
            # Gamemode box
            color = (150, 150, 200) if i == selected_mode else (100, 100, 150)
            pygame.draw.rect(screen, color, (x - 200, y - 25, 400, 50))
            
            # Gamemode name
            name_color = (255, 255, 255) if i == selected_mode else (220, 220, 220)
            name_text = font_medium.render(mode["name"], True, name_color)
            screen.blit(name_text, (x - 180, y - 15))
            
            # Description
            desc_color = (240, 240, 240) if i == selected_mode else (200, 200, 200)
            desc_text = font_small.render(mode["description"], True, desc_color)
            screen.blit(desc_text, (x - 180, y + 10))
        
        # Instructions
        instr_text = font_medium.render("Use W/S to select, SPACE to confirm", True, (255, 255, 255))
        screen.blit(instr_text, (SCREEN_WIDTH // 2 - 180, SCREEN_HEIGHT - 80))
        
        pygame.display.flip()
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_w:
                    selected_mode = (selected_mode - 1) % len(gamemode_keys)
                elif event.key == pygame.K_s:
                    selected_mode = (selected_mode + 1) % len(gamemode_keys)
                elif event.key == pygame.K_SPACE:
                    return gamemode_keys[selected_mode]


def handle_events(game_state):
    """Process Pygame events and return (running, restart)."""
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            return False, False
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                return False, False
            if game_state['game_over'] and event.key == pygame.K_r:
                return True, True  # running, restart
    return True, False


def handle_input(game_state):
    """Handle continuous keyboard input for movement and jumping."""
    keys = pygame.key.get_pressed()
    player_speed = game_state.get('player_speed', PLAYER_SPEED)
    
    # Horizontal movement
    if keys[pygame.K_a]:
        game_state['velocity_x'] = -player_speed
    elif keys[pygame.K_d]:
        game_state['velocity_x'] = player_speed
    else:
        game_state['velocity_x'] = 0
    
    # Jumping
    if keys[pygame.K_SPACE] and game_state['on_ground']:
        game_state['velocity_y'] = -game_state['jump_power']
        game_state['on_ground'] = False
    
    # Ability (Dash)
    if keys[pygame.K_w] and game_state['ability_cooldown'] <= 0:
        dash_speed = player_speed * 2
        if game_state['facing_right']:
            game_state['velocity_x'] = dash_speed
        else:
            game_state['velocity_x'] = -dash_speed
        game_state['ability_cooldown'] = 60  # 1 second cooldown at 60 FPS
    
    return game_state


def update(dt, game_state):
    """Update game state each frame."""
    # Apply horizontal movement
    game_state['player_rect'].x += game_state['velocity_x'] * dt
    
    # Apply gravity
    game_state['velocity_y'] += GRAVITY * dt
    
    # Apply vertical movement
    game_state['player_rect'].y += game_state['velocity_y'] * dt
    
    # Ground collision against the raised floor, not the screen bottom
    ground_y = game_state.get('ground_y', int(SCREEN_HEIGHT * 0.75))
    player_in_hole = any(game_state['player_rect'].colliderect(h) for h in game_state.get('holes', []))
    ground_collision = (game_state['player_rect'].bottom >= ground_y and not player_in_hole)
    if ground_collision:
        game_state['player_rect'].bottom = ground_y
        game_state['velocity_y'] = 0
        game_state['on_ground'] = True
    
    # Fall below the screen or through a deep hole past the bottom should be death
    if game_state['player_rect'].top > SCREEN_HEIGHT:
        game_state['game_over'] = True
        game_state['win'] = False
        game_state['losses'] += 1
        return game_state
    
    # Platform collision with new types
    platform_collision = False
    for platform in game_state['platforms']:
        # Update moving platforms
        if platform['type'] == 'moving':
            platform['rect'].x += platform['move_direction'] * platform['move_speed'] * dt
            if abs(platform['rect'].x - platform['original_x']) > platform['move_range']:
                platform['move_direction'] *= -1
        elif platform['type'] == 'vertical_moving':
            platform['rect'].y += platform['move_direction'] * platform['move_speed'] * dt
            if abs(platform['rect'].y - platform['original_y']) > platform['move_range']:
                platform['move_direction'] *= -1
        
        # Check collision
        if platform['type'] == 'slope':
            if game_state['player_rect'].colliderect(platform['rect']):
                player_mid = game_state['player_rect'].centerx
                if platform['left_x'] <= player_mid <= platform['right_x']:
                    t = (player_mid - platform['left_x']) / max(1, platform['right_x'] - platform['left_x'])
                    slope_y = platform['start_y'] + (platform['end_y'] - platform['start_y']) * t
                    if (game_state['player_rect'].bottom >= slope_y - 2 and 
                        game_state['player_rect'].bottom <= slope_y + 12 and 
                        game_state['velocity_y'] >= 0):
                        game_state['player_rect'].bottom = slope_y
                        game_state['velocity_y'] = 0
                        game_state['on_ground'] = True
                        platform_collision = True
                        break
        elif game_state['player_rect'].colliderect(platform['rect']):
            # Landing on top of platform
            if (game_state['velocity_y'] > 0 and 
                game_state['player_rect'].bottom <= platform['rect'].top + 10):
                game_state['player_rect'].bottom = platform['rect'].top
                
                if platform['type'] == 'spring':
                    game_state['velocity_y'] = -game_state['jump_power'] * 1.5  # Bigger jump
                    game_state['on_ground'] = False
                elif platform['type'] == 'ice':
                    game_state['velocity_y'] = 0
                    game_state['on_ground'] = True
                    # Ice makes player slide
                    game_state['velocity_x'] *= 0.95  # Friction
                elif platform['type'] == 'breakable':
                    # Breakable platforms disappear after a few jumps
                    if 'hits' not in platform:
                        platform['hits'] = 0
                    platform['hits'] += 1
                    if platform['hits'] >= 3:
                        game_state['platforms'].remove(platform)
                        continue
                    game_state['velocity_y'] = 0
                    game_state['on_ground'] = True
                else:
                    game_state['velocity_y'] = 0
                    game_state['on_ground'] = True
                
                platform_collision = True
                break
            # Hitting platform from below (jumping up)
            elif game_state['velocity_y'] < 0:
                game_state['player_rect'].top = platform['rect'].bottom
                game_state['velocity_y'] = 0
                break
    
    # Set on_ground based on collisions
    if not ground_collision and not platform_collision:
        game_state['on_ground'] = False
    
    # Check spike collisions
    for spike in game_state['spikes']:
        if game_state['player_rect'].colliderect(spike):
            game_state['lives'] -= 1
            if game_state['lives'] <= 0:
                game_state['game_over'] = True
                game_state['win'] = False
                game_state['losses'] += 1
            else:
                # Shrink player but keep same jump power
                if game_state['size'] == 'normal':
                    game_state['size'] = 'small'
                    game_state['player_rect'].width = 30
                    game_state['player_rect'].height = 30
                    # Reset position
                    game_state['player_rect'].x = 100
                    game_state['player_rect'].y = 100
                    game_state['velocity_x'] = 0
                    game_state['velocity_y'] = 0
            break

    # Check object collisions
    for obj in list(game_state['objects']):
        if game_state['player_rect'].colliderect(obj['rect']):
            if obj['type'] == 'coin':
                game_state['score'] += obj.get('value', 1)
                game_state['objects'].remove(obj)
            elif obj['type'] == 'bonus':
                game_state['lives'] += 1
                game_state['objects'].remove(obj)
            else:
                pass

    # Update enemies
    for enemy in game_state['enemies']:
        if enemy['alive']:
            # Move enemy
            enemy['rect'].x += enemy['direction'] * enemy['speed'] * dt

            # Check support under the enemy to prevent walking off platforms
            foot_rect = enemy['rect'].copy()
            foot_rect.y += 2
            supported = False

            for platform in game_state['platforms']:
                if platform['rect'].colliderect(foot_rect) and enemy['rect'].bottom <= platform['rect'].top + 10:
                    supported = True
                    enemy['rect'].bottom = platform['rect'].top
                    if enemy['direction'] > 0 and enemy['rect'].right >= platform['rect'].right - 5:
                        enemy['direction'] = -1
                    elif enemy['direction'] < 0 and enemy['rect'].left <= platform['rect'].left + 5:
                        enemy['direction'] = 1
                    break

            if not supported:
                ground_level = SCREEN_HEIGHT - game_state['config']['ground_y_offset']
                if enemy['rect'].bottom >= ground_level:
                    supported = True
                    enemy['rect'].bottom = ground_level

            if not supported:
                enemy['direction'] *= -1
                enemy['rect'].x += enemy['direction'] * enemy['speed'] * dt

            # Keep enemies within level bounds
            if enemy['rect'].left < 0:
                enemy['rect'].left = 0
                enemy['direction'] = 1
            elif enemy['rect'].right > game_state['config']['map_length']:
                enemy['rect'].right = game_state['config']['map_length']
                enemy['direction'] = -1

    # Check enemy collisions
    for enemy in list(game_state['enemies']):
        if enemy['alive'] and game_state['player_rect'].colliderect(enemy['rect']):
            # Check if player is landing on top of enemy (defeat enemy)
            if (game_state['velocity_y'] > 0 and 
                game_state['player_rect'].bottom <= enemy['rect'].top + 10):
                # Defeat enemy
                enemy['alive'] = False
                game_state['score'] += 10  # Bonus points for defeating enemy
                game_state['velocity_y'] = -200  # Small bounce
            else:
                # Player gets hit by enemy
                game_state['lives'] -= 1
                if game_state['lives'] <= 0:
                    game_state['game_over'] = True
                    game_state['win'] = False
                    game_state['losses'] += 1
                else:
                    # Shrink player but keep same jump power
                    if game_state['size'] == 'normal':
                        game_state['size'] = 'small'
                        game_state['player_rect'].width = 30
                        game_state['player_rect'].height = 30
                        # Reset position
                        game_state['player_rect'].x = 100
                        game_state['player_rect'].y = 100
                        game_state['velocity_x'] = 0
                        game_state['velocity_y'] = 0

    # Check flagpole finish
    if not game_state.get('flag_touched', False) and game_state['player_rect'].colliderect(game_state['flag_rect']):
        game_state['flag_touched'] = True
        game_state['game_over'] = True
        game_state['win'] = True
        game_state['wins'] += 1

    # Check win condition (reach the end)
    if game_state['player_rect'].right > game_state['config']['map_length']:
        game_state['game_over'] = True
        game_state['win'] = True
        game_state['wins'] += 1

    # Update camera to keep the player centered
    target_camera = game_state['player_rect'].centerx - SCREEN_WIDTH // 2
    max_camera = max(0, game_state['config']['map_length'] - SCREEN_WIDTH)
    game_state['camera_x'] = max(0, min(target_camera, max_camera))

    # Update ability cooldown
    if game_state['ability_cooldown'] > 0:
        game_state['ability_cooldown'] -= 1

    # Update animation state
    if game_state['velocity_x'] != 0:
        game_state['animation_state'] = 'walk'
        game_state['facing_right'] = game_state['velocity_x'] > 0
        game_state['animation_frame'] += dt * 10  # Animation speed
    elif not game_state['on_ground']:
        game_state['animation_state'] = 'jump'
    else:
        game_state['animation_state'] = 'idle'
        game_state['animation_frame'] = 0
    
    return game_state


def draw(screen, game_state, background=None):
    """Render the current game state to the screen."""
    # Draw background
    if background:
        bg_copy = background.copy()
        bg_copy.set_alpha(192)
        screen.blit(bg_copy, (0, 0))
    
    # Update and draw moving clouds
    for cloud in game_state['moving_clouds']:
        # Update cloud position
        cloud['x'] += cloud['speed'] * 0.016  # Approximate dt
        if cloud['x'] > SCREEN_WIDTH + 200:
            cloud['x'] = -200
            cloud['y'] = random.randint(50, 200)  # Reset to random height
        
        # Draw cloud with transparency
        cloud_surface = pygame.Surface((cloud['size'] * 3, cloud['size'] * 2), pygame.SRCALPHA)
        cloud_color = (255, 255, 255, cloud['opacity'])
        
        # Draw cloud puffs
        pygame.draw.circle(cloud_surface, cloud_color, (cloud['size'], cloud['size']), cloud['size'])
        pygame.draw.circle(cloud_surface, cloud_color, (int(cloud['size'] * 1.8), cloud['size']), int(cloud['size'] * 1.2))
        pygame.draw.circle(cloud_surface, cloud_color, (int(cloud['size'] * 2.6), cloud['size']), cloud['size'])
        pygame.draw.circle(cloud_surface, cloud_color, (int(cloud['size'] * 1.4), int(cloud['size'] * 0.7)), int(cloud['size'] * 0.9))
        pygame.draw.circle(cloud_surface, cloud_color, (int(cloud['size'] * 2.2), int(cloud['size'] * 0.7)), int(cloud['size'] * 1.1))
        
        screen.blit(cloud_surface, (int(cloud['x']), int(cloud['y'])))
    
    # Draw deep pit holes as empty gaps showing the background
    for hole in game_state.get('holes', []):
        hole_draw = hole.copy()
        hole_draw.x -= game_state['camera_x']
        if hole_draw.right > 0 and hole_draw.left < SCREEN_WIDTH:
            # Top edge and side rim only, no fill so the background shows through
            rim_color = (180, 200, 230)
            pygame.draw.line(screen, rim_color, (hole_draw.left, hole_draw.top), (hole_draw.right, hole_draw.top), 3)
            pygame.draw.line(screen, (140, 160, 190), (hole_draw.left, hole_draw.top), (hole_draw.left, hole_draw.bottom), 2)
            pygame.draw.line(screen, (140, 160, 190), (hole_draw.right - 1, hole_draw.top), (hole_draw.right - 1, hole_draw.bottom), 2)
            # Add subtle depth lines
            for line_x in range(hole_draw.left + 24, hole_draw.right, 28):
                pygame.draw.line(screen, (120, 140, 180), (line_x, hole_draw.top + 16), (line_x, min(hole_draw.top + 120, hole_draw.bottom)), 1)
    
    # Draw spikes, but hide those inside deep pits so holes remain empty-looking
    for spike in game_state['spikes']:
        spike_draw = spike.copy()
        spike_draw.x -= game_state['camera_x']
        if any(hole.colliderect(spike_draw) for hole in game_state.get('holes', [])):
            continue
        if spike_draw.right > 0 and spike_draw.left < SCREEN_WIDTH:
            pygame.draw.rect(screen, (255, 0, 0), spike_draw)
    
    # Draw platforms with different styles
    for platform in game_state['platforms']:
        platform_draw = platform['rect'].copy()
        platform_draw.x -= game_state['camera_x']
        if platform_draw.right > 0 and platform_draw.left < SCREEN_WIDTH:
            if platform['type'] == 'spring':
                pygame.draw.rect(screen, (0, 255, 255), platform_draw)  # Cyan for spring platforms
                # Add spring coils
                for i in range(3):
                    pygame.draw.line(screen, (255, 255, 0), 
                                   (platform_draw.centerx - 10 + i*7, platform_draw.top + 5),
                                   (platform_draw.centerx - 10 + i*7, platform_draw.bottom - 5), 2)
            elif platform['type'] == 'moving':
                pygame.draw.rect(screen, (150, 75, 0), platform_draw)  # Brown for moving platforms
                # Add movement indicator
                pygame.draw.circle(screen, (255, 255, 0), platform_draw.center, 3)
            elif platform['type'] == 'vertical_moving':
                pygame.draw.rect(screen, (0, 150, 150), platform_draw)  # Teal for vertical moving
                pygame.draw.circle(screen, (255, 0, 255), platform_draw.center, 3)
            elif platform['type'] == 'breakable':
                pygame.draw.rect(screen, (150, 150, 150), platform_draw)  # Gray for breakable
                # Add cracks
                pygame.draw.line(screen, (100, 100, 100), 
                               (platform_draw.left + 10, platform_draw.top + 5),
                               (platform_draw.right - 10, platform_draw.bottom - 5), 2)
            elif platform['type'] == 'ice':
                pygame.draw.rect(screen, (200, 220, 255), platform_draw)  # Light blue for ice
                # Add ice sparkle
                pygame.draw.circle(screen, (255, 255, 255), 
                                 (platform_draw.centerx, platform_draw.centery), 2)
            elif platform['type'] == 'ground':
                pygame.draw.rect(screen, (101, 67, 33), platform_draw)  # Dark brown for ground
            elif platform['type'] == 'slope':
                # Draw sloped terrain as a polygon
                left = platform['left_x'] - game_state['camera_x']
                right = platform['right_x'] - game_state['camera_x']
                top_left = platform['start_y']
                top_right = platform['end_y']
                bottom_y = platform['rect'].bottom
                points = [
                    (left, top_left),
                    (right, top_right),
                    (right, bottom_y),
                    (left, bottom_y)
                ]
                pygame.draw.polygon(screen, (120, 90, 50), points)
            elif platform['type'] == 'castle':
                pygame.draw.rect(screen, (139, 69, 19), platform_draw)  # Castle brown
                # Add castle details
                pygame.draw.rect(screen, (105, 105, 105), 
                               (platform_draw.left + 20, platform_draw.top - 30, 40, 30))  # Tower
                pygame.draw.rect(screen, (105, 105, 105), 
                               (platform_draw.right - 60, platform_draw.top - 30, 40, 30))  # Tower
            elif platform['type'] == 'flagpole':
                pygame.draw.rect(screen, (169, 169, 169), platform_draw)  # Flag pole
                # Add flag
                flag_points = [(platform_draw.right, platform_draw.top), 
                              (platform_draw.right, platform_draw.top + 20),
                              (platform_draw.right + 30, platform_draw.top + 10)]
                pygame.draw.polygon(screen, (255, 0, 0), flag_points)
            else:
                pygame.draw.rect(screen, (139, 69, 19), platform_draw)  # Brown for normal platforms
    
    # Draw enemies
    for enemy in game_state['enemies']:
        if enemy['alive']:
            enemy_draw = enemy['rect'].copy()
            enemy_draw.x -= game_state['camera_x']
            if enemy_draw.right > 0 and enemy_draw.left < SCREEN_WIDTH:
                if enemy['type'] == 'goomba':
                    # Draw Goomba-like enemy (brown body with simple face)
                    pygame.draw.rect(screen, (139, 69, 19), enemy_draw)  # Brown body
                    # Simple face
                    eye_size = 4
                    pygame.draw.circle(screen, (255, 255, 255), 
                                     (enemy_draw.centerx - 6, enemy_draw.centery - 5), eye_size)
                    pygame.draw.circle(screen, (255, 255, 255), 
                                     (enemy_draw.centerx + 6, enemy_draw.centery - 5), eye_size)
                    pygame.draw.circle(screen, (0, 0, 0), 
                                     (enemy_draw.centerx - 6, enemy_draw.centery - 5), 2)
                    pygame.draw.circle(screen, (0, 0, 0), 
                                     (enemy_draw.centerx + 6, enemy_draw.centery - 5), 2)
                    # Frown
                    pygame.draw.arc(screen, (0, 0, 0), 
                                  (enemy_draw.centerx - 8, enemy_draw.centery, 16, 8), 
                                  3.14, 0, 2)
    
    # Draw objects
    for obj in game_state['objects']:
        obj_draw = obj['rect'].copy()
        obj_draw.x -= game_state['camera_x']
        if obj_draw.right > 0 and obj_draw.left < SCREEN_WIDTH:
            if obj['type'] == 'coin':
                pygame.draw.circle(screen, (255, 215, 0), (obj_draw.centerx, obj_draw.centery), min(obj_draw.width, obj_draw.height) // 2)
            elif obj['type'] == 'bonus':
                pygame.draw.rect(screen, (0, 200, 0), obj_draw)
            else:
                pygame.draw.rect(screen, (120, 80, 40), obj_draw)

    # Draw flag pole finish
    flag_draw = game_state['flag_rect'].copy()
    flag_draw.x -= game_state['camera_x']
    if flag_draw.right > 0 and flag_draw.left < SCREEN_WIDTH:
        pygame.draw.rect(screen, (120, 120, 120), flag_draw)
        flag_wave = int(math.sin(game_state.get('animation_frame', 0) * 3) * 8)
        banner_color = (255, 80, 80) if game_state.get('flag_touched', False) else (255, 200, 0)
        flag_points = [
            (flag_draw.right, flag_draw.top + 20),
            (flag_draw.right + 30, flag_draw.top + 12 + flag_wave),
            (flag_draw.right + 30, flag_draw.top + 32 + flag_wave),
            (flag_draw.right, flag_draw.top + 28)
        ]
        pygame.draw.polygon(screen, banner_color, flag_points)
        pygame.draw.rect(screen, (255, 255, 255), (flag_draw.right + 2, flag_draw.top + 16 + flag_wave, 26, 12), 2)
        if game_state.get('flag_touched', False):
            glow = pygame.Surface((40, 40), pygame.SRCALPHA)
            pygame.draw.circle(glow, (255, 255, 100, 100), (20, 20), 20)
            screen.blit(glow, (flag_draw.right + 10, flag_draw.top + 2))
    
    # Draw player with animation and person shape
    player_draw = game_state['player_rect'].copy()
    player_draw.x -= game_state['camera_x']
    
    character = game_state.get('character', CHARACTERS[0])
    animation_state = game_state.get('animation_state', 'idle')
    animation_frame = game_state.get('animation_frame', 0)
    facing_right = game_state.get('facing_right', True)
    
    draw_character(screen, player_draw.x, player_draw.y, character, facing_right, animation_state, animation_frame)
    
    # Draw game over message if applicable
    if game_state['game_over']:
        font = pygame.font.SysFont('couriernew', 48)
        if game_state['win']:
            text = font.render("YOU WIN!", True, (120, 255, 160))
        else:
            text = font.render("GAME OVER", True, (255, 90, 90))
        screen.blit(text, (SCREEN_WIDTH // 2 - text.get_width() // 2, SCREEN_HEIGHT // 2))
        
        restart_text = font.render("Press R to Restart", True, (255, 255, 255))
        screen.blit(restart_text, (SCREEN_WIDTH // 2 - 120, SCREEN_HEIGHT // 2 + 60))
        
        lives_text = font.render(f"Lives: {game_state['lives']}", True, (255, 255, 255))
        screen.blit(lives_text, (SCREEN_WIDTH // 2 - 60, SCREEN_HEIGHT // 2 + 120))
        
        score_text = font.render(f"Score: {game_state['score']}", True, (255, 255, 255))
        screen.blit(score_text, (SCREEN_WIDTH // 2 - 60, SCREEN_HEIGHT // 2 + 180))
    else:
        font = pygame.font.SysFont('couriernew', 24)
        lives_hud = font.render(f"LIVES: {game_state['lives']}", True, (200, 255, 190))
        screen.blit(lives_hud, (20, 20))
        score_hud = font.render(f"SCORE: {game_state['score']}", True, (200, 255, 190))
        screen.blit(score_hud, (20, 50))
        level_hud = font.render(f"LEVEL: {game_state.get('level', 1)}", True, (200, 255, 190))
        screen.blit(level_hud, (20, 80))

    # Retro scanline overlay
    scanline = pygame.Surface((SCREEN_WIDTH, 1), pygame.SRCALPHA)
    scanline.fill(RETRO_SCANLINE_COLOR)
    for y in range(0, SCREEN_HEIGHT, 4):
        screen.blit(scanline, (0, y))

    pygame.display.flip()


def show_victory_screen(screen, game_state):
    """Display victory screen when reaching level 999."""
    font_large = pygame.font.SysFont(None, 72)
    font_medium = pygame.font.SysFont(None, 36)
    
    screen.fill((0, 100, 0))
    
    victory_text = font_large.render("CONGRATULATIONS!", True, (255, 255, 0))
    screen.blit(victory_text, (SCREEN_WIDTH // 2 - 250, SCREEN_HEIGHT // 2 - 100))
    
    complete_text = font_medium.render("You reached the maximum level!", True, (255, 255, 255))
    screen.blit(complete_text, (SCREEN_WIDTH // 2 - 200, SCREEN_HEIGHT // 2 - 20))
    
    final_score_text = font_medium.render(f"Final Score: {game_state['score']}", True, (255, 255, 255))
    screen.blit(final_score_text, (SCREEN_WIDTH // 2 - 120, SCREEN_HEIGHT // 2 + 20))
    
    pygame.display.flip()
    
    # Wait for key press to exit
    waiting = True
    while waiting:
        for event in pygame.event.get():
            if event.type == pygame.QUIT or (event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE):
                waiting = False


def show_cloud_transition(screen, world_name):
    """Show cloud transition effect when entering a level."""
    clouds = []
    for i in range(20):
        clouds.append({
            'x': random.randint(-100, SCREEN_WIDTH + 100),
            'y': random.randint(-100, SCREEN_HEIGHT + 100),
            'speed': random.randint(20, 50),
            'size': random.randint(30, 80)
        })
    
    font_large = pygame.font.SysFont(None, 72)
    world_text = font_large.render(world_name, True, (255, 255, 255))
    
    for frame in range(120):  # 2 seconds at 60 FPS
        screen.fill((135, 206, 235))  # Sky blue
        
        # Update and draw clouds
        for cloud in clouds:
            cloud['x'] += cloud['speed'] * 0.016  # Approximate dt
            if cloud['x'] > SCREEN_WIDTH + 100:
                cloud['x'] = -100
            
            pygame.draw.circle(screen, (255, 255, 255), (int(cloud['x']), int(cloud['y'])), cloud['size'])
            pygame.draw.circle(screen, (255, 255, 255), (int(cloud['x'] + cloud['size'] * 0.7), int(cloud['y'])), int(cloud['size'] * 0.8))
            pygame.draw.circle(screen, (255, 255, 255), (int(cloud['x'] + cloud['size'] * 1.4), int(cloud['y'])), int(cloud['size'] * 0.6))
        
        # Draw world name with fade in
        alpha = min(255, frame * 4)
        world_text.set_alpha(alpha)
        screen.blit(world_text, (SCREEN_WIDTH // 2 - 100, SCREEN_HEIGHT // 2 - 50))
        
        pygame.display.flip()
        pygame.time.wait(16)  # ~60 FPS


def show_level_complete_screen(screen, world_index, level_index):
    """Display level complete screen."""
    font_large = pygame.font.SysFont(None, 72)
    font_medium = pygame.font.SysFont(None, 36)
    
    screen.fill((0, 100, 0))
    
    complete_text = font_large.render("LEVEL COMPLETE!", True, (255, 255, 255))
    screen.blit(complete_text, (SCREEN_WIDTH // 2 - 200, SCREEN_HEIGHT // 2 - 100))
    
    world_text = font_medium.render(f"World {world_index + 1} - Level {level_index + 1}", True, (255, 255, 255))
    screen.blit(world_text, (SCREEN_WIDTH // 2 - 120, SCREEN_HEIGHT // 2 - 20))
    
    next_text = font_medium.render("Press SPACE to continue", True, (255, 255, 255))
    screen.blit(next_text, (SCREEN_WIDTH // 2 - 120, SCREEN_HEIGHT // 2 + 20))
    
    pygame.display.flip()
    
    waiting = True
    while waiting:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
                waiting = False


def show_game_over_screen(screen, game_state):
    """Display a game over screen with a simple fade animation."""
    font_large = pygame.font.SysFont(None, 72)
    font_medium = pygame.font.SysFont(None, 36)
    overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
    overlay.fill((0, 0, 0))

    for fade in range(0, 181, 9):
        overlay.set_alpha(fade)
        screen.fill((20, 20, 30))
        screen.blit(overlay, (0, 0))
        text = font_large.render("Game Over", True, (255, 80, 80))
        screen.blit(text, (SCREEN_WIDTH // 2 - 170, SCREEN_HEIGHT // 2 - 80))
        pygame.display.flip()
        pygame.time.wait(12)

    waiting = True
    while waiting:
        screen.blit(overlay, (0, 0))
        overlay.set_alpha(180)
        game_over_text = font_large.render("Game Over", True, (255, 80, 80))
        prompt_text = font_medium.render("Press R to Restart or ESC to Quit", True, (255, 255, 255))
        lives_text = font_medium.render(f"Lives: {game_state['lives']}", True, (255, 255, 255))
        score_text = font_medium.render(f"Score: {game_state['score']}", True, (255, 255, 255))

        screen.fill((20, 20, 30))
        screen.blit(overlay, (0, 0))
        screen.blit(game_over_text, (SCREEN_WIDTH // 2 - 170, SCREEN_HEIGHT // 2 - 80))
        screen.blit(prompt_text, (SCREEN_WIDTH // 2 - 240, SCREEN_HEIGHT // 2))
        screen.blit(lives_text, (SCREEN_WIDTH // 2 - 80, SCREEN_HEIGHT // 2 + 60))
        screen.blit(score_text, (SCREEN_WIDTH // 2 - 90, SCREEN_HEIGHT // 2 + 100))
        pygame.display.flip()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_r:
                    waiting = False
                elif event.key == pygame.K_ESCAPE:
                    pygame.quit()
                    sys.exit()


def show_world_complete_screen(screen, world_index):
    """Display world complete screen."""
    font_large = pygame.font.SysFont(None, 72)
    font_medium = pygame.font.SysFont(None, 36)
    
    screen.fill((0, 0, 150))
    
    complete_text = font_large.render("WORLD COMPLETE!", True, (255, 255, 255))
    screen.blit(complete_text, (SCREEN_WIDTH // 2 - 200, SCREEN_HEIGHT // 2 - 100))
    
    world_text = font_medium.render(f"World {world_index + 1} - Boss Defeated!", True, (255, 255, 255))
    screen.blit(world_text, (SCREEN_WIDTH // 2 - 140, SCREEN_HEIGHT // 2 - 20))
    
    next_text = font_medium.render("Press SPACE to continue", True, (255, 255, 255))
    screen.blit(next_text, (SCREEN_WIDTH // 2 - 120, SCREEN_HEIGHT // 2 + 20))
    
    pygame.display.flip()
    
    # Wait for key press
    waiting = True
    while waiting:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
                waiting = False


def show_victory_screen(screen, game_state):
    """Display victory screen when all worlds are completed."""
    font_large = pygame.font.SysFont(None, 72)
    font_medium = pygame.font.SysFont(None, 36)
    
    screen.fill((255, 215, 0))  # Gold background
    
    victory_text = font_large.render("VICTORY!", True, (0, 0, 0))
    screen.blit(victory_text, (SCREEN_WIDTH // 2 - 120, SCREEN_HEIGHT // 2 - 100))
    
    complete_text = font_medium.render("All Worlds Completed!", True, (0, 0, 0))
    screen.blit(complete_text, (SCREEN_WIDTH // 2 - 140, SCREEN_HEIGHT // 2 - 20))
    
    score_text = font_medium.render(f"Final Score: {game_state['score']}", True, (0, 0, 0))
    screen.blit(score_text, (SCREEN_WIDTH // 2 - 100, SCREEN_HEIGHT // 2 + 20))
    
    pygame.display.flip()
    
    # Wait for key press to exit
    waiting = True
    while waiting:
        for event in pygame.event.get():
            if event.type == pygame.QUIT or (event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE):
                waiting = False


def init_music():
    """Initialize pygame mixer for music."""
    pygame.mixer.init()
    # Note: Would need actual music files for full implementation
    # pygame.mixer.music.load('background_music.mp3')
    # pygame.mixer.music.play(-1)


def create_background():
    """Create a pixel-art background with cliffs, trees, and blocky hills."""
    background = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
    background.fill((110, 170, 220))

    # Sky gradient
    for y in range(SCREEN_HEIGHT):
        t = y / SCREEN_HEIGHT
        blue = 225 - int(t * 90)
        green = 210 - int(t * 100)
        color = (120, green, blue)
        pygame.draw.line(background, color, (0, y), (SCREEN_WIDTH, y))

    # Distant hills and mountains
    mountain_layers = [
        ((45, 120, 155), 260),
        ((65, 145, 175), 220),
        ((85, 165, 195), 180)
    ]
    for shade, peak in mountain_layers:
        points = [
            (-120, SCREEN_HEIGHT),
            (80, SCREEN_HEIGHT - peak),
            (260, SCREEN_HEIGHT),
            (360, SCREEN_HEIGHT),
            (460, SCREEN_HEIGHT - (peak - 30)),
            (620, SCREEN_HEIGHT),
            (SCREEN_WIDTH + 120, SCREEN_HEIGHT)
        ]
        pygame.draw.polygon(background, shade, points)

    # Blocky foreground cliffs
    cliff_colors = [(110, 80, 40), (130, 95, 45), (150, 110, 55)]
    for i in range(6):
        x = 40 + i * 120
        width = 100
        height = 100 + ((i % 3) * 15)
        y = SCREEN_HEIGHT - 140 - height
        pygame.draw.rect(background, cliff_colors[i % len(cliff_colors)], (x, y, width, height))
        pygame.draw.rect(background, (70, 50, 28), (x, y, width, 16))
        for brick in range(3):
            bx = x + 10 + brick * 30
            by = y + 18
            pygame.draw.rect(background, (170, 130, 75), (bx, by, 26, 14))

    # Trees
    for i in range(5):
        tx = 120 + i * 140
        ty = SCREEN_HEIGHT - 210 - ((i % 2) * 20)
        pygame.draw.rect(background, (90, 60, 30), (tx + 14, ty + 50, 12, 40))
        pygame.draw.rect(background, (40, 120, 60), (tx, ty, 50, 40))
        pygame.draw.rect(background, (55, 145, 75), (tx - 10, ty + 16, 70, 30))

    # Clouds
    cloud_color = (245, 245, 255)
    for cx, cy in [(140, 90), (320, 70), (560, 95), (720, 85)]:
        pygame.draw.ellipse(background, cloud_color, (cx, cy, 70, 28))
        pygame.draw.ellipse(background, cloud_color, (cx + 20, cy - 12, 58, 26))
        pygame.draw.ellipse(background, cloud_color, (cx + 44, cy, 58, 28))

    return background


def generate_moving_clouds():
    """Generate moving clouds for the level."""
    clouds = []
    for i in range(8):
        clouds.append({
            'x': random.randint(-200, SCREEN_WIDTH + 200),
            'y': random.randint(50, 200),
            'speed': random.uniform(5, 15),
            'size': random.randint(20, 40),
            'opacity': random.randint(150, 220)
        })
    return clouds


def draw_character(screen, x, y, character, facing_right, animation_state, animation_frame, scale=1.0):
    """Draw a character that looks like a person instead of a cube."""
    head_radius = int(14 * scale)
    body_width = int(24 * scale)
    body_height = int(30 * scale)
    arm_length = int(18 * scale)
    leg_length = int(22 * scale)
    
    # Colors based on character
    skin_color = character.get('skin_color', (255, 218, 185))
    hair_color = character.get('hair_color', (139, 69, 19))
    shirt_color = character['color']
    pants_color = (20, 30, 100) if character['name'] != 'Abner' else (40, 50, 130)
    shoe_color = (24, 24, 24)
    
    # Animation offsets
    walk_offset = 0
    if animation_state == 'walk':
        walk_offset = math.sin(animation_frame * 0.7) * (4 * scale)
    elif animation_state == 'idle':
        walk_offset = math.sin(animation_frame * 0.4) * (1.5 * scale)
    
    # Flip for left-facing
    flip = -1 if not facing_right else 1
    
    # Draw legs
    leg_y_offset = int(5 * scale) if animation_state == 'jump' else 0
    pygame.draw.line(screen, pants_color,
                    (x + int(10 * scale), y + body_height),
                    (x + int(6 * scale) + walk_offset * flip, y + body_height + leg_length + leg_y_offset), max(1, int(4 * scale)))
    pygame.draw.line(screen, pants_color,
                    (x + int(32 * scale), y + body_height),
                    (x + int(36 * scale) - walk_offset * flip, y + body_height + leg_length + leg_y_offset), max(1, int(4 * scale)))
    pygame.draw.circle(screen, shoe_color, (x + int(6 * scale), y + body_height + leg_length + leg_y_offset), max(2, int(3 * scale)))
    pygame.draw.circle(screen, shoe_color, (x + int(36 * scale), y + body_height + leg_length + leg_y_offset), max(2, int(3 * scale)))
    
    # Draw arms
    arm_y_offset = -int(4 * scale) if animation_state == 'jump' else 0
    pygame.draw.line(screen, skin_color,
                    (x + int(8 * scale), y + int(18 * scale)),
                    (x - arm_length * flip + walk_offset, y + int(18 * scale) + arm_y_offset), max(1, int(3 * scale)))
    pygame.draw.line(screen, skin_color,
                    (x + int(38 * scale), y + int(18 * scale)),
                    (x + int(44 * scale) * flip - walk_offset, y + int(18 * scale) + arm_y_offset), max(1, int(3 * scale)))
    
    # Draw body
    pygame.draw.rect(screen, shirt_color,
                     (x + int(12 * scale), y + int(8 * scale), body_width, body_height), border_radius=max(1, int(5 * scale)))
    pygame.draw.rect(screen, pants_color,
                     (x + int(12 * scale), y + int(8 * scale) + int(body_height * 0.7), body_width, int(body_height * 0.3)))
    
    # Draw head
    pygame.draw.circle(screen, skin_color, (x + int(26 * scale), y + int(5 * scale)), head_radius)
    pygame.draw.circle(screen, (0, 0, 0), (x + int(23 * scale), y + int(3 * scale)), max(1, int(2 * scale)))
    pygame.draw.circle(screen, (0, 0, 0), (x + int(29 * scale), y + int(3 * scale)), max(1, int(2 * scale)))
    pygame.draw.arc(screen, (0, 0, 0), (x + int(22 * scale), y + int(7 * scale), max(2, int(8 * scale)), max(1, int(4 * scale))), 0, math.pi, max(1, int(1 * scale)))
    
    # Draw hair style
    hair_style = character.get('hair_style', 'default')
    if hair_style == 'spiky':
        spikes = [
            (x + int(17 * scale), y - int(8 * scale)),
            (x + int(20 * scale), y - int(16 * scale)),
            (x + int(24 * scale), y - int(10 * scale)),
            (x + int(28 * scale), y - int(18 * scale)),
            (x + int(32 * scale), y - int(10 * scale)),
            (x + int(36 * scale), y - int(14 * scale)),
            (x + int(38 * scale), y - int(6 * scale))
        ]
        pygame.draw.polygon(screen, hair_color, spikes)
    elif hair_style == 'side':
        pygame.draw.ellipse(screen, hair_color,
                            (x + int(16 * scale), y - int(12 * scale), int(22 * scale), int(18 * scale)))
        pygame.draw.rect(screen, hair_color,
                         (x + int(22 * scale), y - int(6 * scale), int(16 * scale), int(10 * scale)))
    elif hair_style == 'mohawk':
        for step in range(4):
            px = x + int(20 * scale) + step * int(5 * scale)
            pygame.draw.polygon(screen, hair_color, [
                (px, y - int(8 * scale)),
                (px + int(4 * scale), y - int(16 * scale)),
                (px + int(8 * scale), y - int(8 * scale))
            ])
    else:
        pygame.draw.rect(screen, hair_color,
                         (x + int(17 * scale), y - int(10 * scale), int(18 * scale), int(8 * scale)), border_radius=max(1, int(3 * scale)))
    return

def generate_level(config, world_index, level_index, gamemode, is_boss_level=False):
    """Generate a level based on world, level, and gamemode."""
    random.seed(config['random_seed'] + world_index * 100 + level_index)
    
    world = WORLDS[world_index]
    
    # Adjust difficulty based on gamemode
    difficulty_multiplier = 1.0
    if gamemode == "speed":
        difficulty_multiplier = 1.3
    elif gamemode == "defense":
        difficulty_multiplier = 0.8
    elif gamemode == "chaos":
        difficulty_multiplier = 1.5
    
    # Generate platforms with more variety
    platforms = []
    holes = []
    spikes = []
    num_platforms = config.get('num_platforms', 8) + (level_index // 3)  # More platforms as levels progress
    
    # Set the main ground low in the screen so pits look deep
    ground_y = int(SCREEN_HEIGHT * 0.90)
    ground_height = 22
    
    # Add connected ground segments with holes and ramps
    ground_x = 0
    while ground_x < config['map_length'] - 300:
        if random.random() < 0.22 and ground_x > 200 and ground_x < config['map_length'] - 400:
            slope_width = random.randint(120, 180)
            slope_drop = random.randint(20, 60)
            if random.choice([True, False]):
                start_y = ground_y
                end_y = ground_y + slope_drop
            else:
                start_y = ground_y + slope_drop
                end_y = ground_y
            platforms.append({
                'type': 'slope',
                'rect': pygame.Rect(ground_x, min(start_y, end_y), slope_width, abs(end_y - start_y) + ground_height),
                'left_x': ground_x,
                'right_x': ground_x + slope_width,
                'start_y': start_y,
                'end_y': end_y
            })
            ground_x += slope_width
            next_flat = random.randint(120, 180)
            platforms.append({
                'rect': pygame.Rect(ground_x, end_y, next_flat, ground_height),
                'type': 'ground'
            })
            ground_x += next_flat
            continue
        if random.random() < 0.18 and ground_x > 200 and ground_x < config['map_length'] - 400:
            hole_width = random.randint(200, 320)
            hole_rect = pygame.Rect(ground_x, ground_y, hole_width, SCREEN_HEIGHT * 2)
            holes.append(hole_rect)
            for spike_x in range(ground_x + 24, ground_x + hole_width - 24, config['spike_width'] + 24):
                spike_y = random.randint(ground_y + 80, SCREEN_HEIGHT - config['spike_height'] - 20)
                spikes.append(pygame.Rect(spike_x, spike_y, config['spike_width'], config['spike_height']))
            ground_x += hole_width
            continue
        seg_width = random.randint(180, 260)
        platforms.append({
            'rect': pygame.Rect(ground_x, ground_y, seg_width, ground_height),
            'type': 'ground'
        })
        ground_x += seg_width
    
    # Add additional floating and elevated platforms
    for i in range(num_platforms):
        platform_type = random.choice(['normal', 'spring', 'moving', 'breakable', 'ice'])
        
        if platform_type == 'moving':
            x = random.randint(400, config['map_length'] - 300)
            y = random.randint(380, 450)  # Higher platforms
            width = random.randint(80, 150)  # Smaller platforms
            height = 15
            platforms.append({
                'rect': pygame.Rect(x, y, width, height),
                'type': platform_type,
                'move_range': random.randint(50, 150),
                'move_speed': random.uniform(25, 45),  # Faster moving
                'move_direction': random.choice([1, -1]),
                'original_x': x
            })
        elif platform_type == 'ice':
            x = random.randint(400, config['map_length'] - 300)
            y = random.randint(400, 500)
            width = random.randint(100, 160)
            height = 18
            platforms.append({
                'rect': pygame.Rect(x, y, width, height),
                'type': platform_type
            })
        else:
            x = random.randint(400, config['map_length'] - 300)
            y = random.randint(380, 500)
            width = random.randint(100, 200)  # Smaller platforms
            height = 20
            platforms.append({
                'rect': pygame.Rect(x, y, width, height),
                'type': platform_type
            })
    
    # Add vertical moving platforms
    for i in range(min(2, level_index // 5)):
        x = random.randint(500, config['map_length'] - 200)
        y = random.randint(400, 480)
        width = random.randint(80, 120)
        platforms.append({
            'rect': pygame.Rect(x, y, width, 15),
            'type': 'vertical_moving',
            'move_range': random.randint(80, 120),
            'move_speed': random.uniform(15, 25),
            'move_direction': random.choice([1, -1]),
            'original_y': y
        })
    
    # Add castle at the end for final levels
    if level_index >= world['levels'] - 1 and not is_boss_level:
        castle_x = config['map_length'] - 400
        platforms.append({
            'rect': pygame.Rect(castle_x, ground_y + 20, 200, 150),
            'type': 'castle'
        })
        flag_x = config['map_length'] - 120
        flag_y = ground_y - 160
        platforms.append({
            'rect': pygame.Rect(flag_x, flag_y, 10, 160),
            'type': 'flagpole'
        })
    
    # Add additional hazards inside deep pit holes only
    num_spikes = int(config['num_spikes'] * difficulty_multiplier) + (level_index // 1) + 10
    if level_index >= 2:
        num_spikes += 6
    for _ in range(num_spikes):
        if holes:
            hole_rect = random.choice(holes)
            x = random.randint(hole_rect.left + 24, hole_rect.right - config['spike_width'] - 24)
            y = random.randint(hole_rect.top + 60, min(hole_rect.top + 180, SCREEN_HEIGHT - config['spike_height'] - 20))
            spikes.append(pygame.Rect(x, y, config['spike_width'], config['spike_height']))
    
    # Generate objects
    objects = []
    num_coins = 15 + (level_index // 2)
    num_bonus = 2 + (level_index // 5)
    
    if gamemode == "speed":
        num_coins += 10
    elif gamemode == "chaos":
        num_bonus += 3
    
    # Add coins
    for _ in range(num_coins):
        x = random.randint(300, config['map_length'] - 50)
        y = random.randint(400, 550)
        objects.append({
            'rect': pygame.Rect(x, y, 24, 24),
            'type': 'coin',
            'value': 1
        })
    
    # Add bonus items
    for _ in range(num_bonus):
        x = random.randint(500, config['map_length'] - 50)
        y = random.randint(450, 550)
        objects.append({
            'rect': pygame.Rect(x, y, 24, 24),
            'type': 'bonus'
        })
    
    # Add power-ups for chaos mode
    if gamemode == "chaos":
        powerup_types = ['speed_boost', 'extra_life', 'shield', 'double_jump']
        for _ in range(3):
            x = random.randint(400, config['map_length'] - 100)
            y = random.randint(450, 550)
            powerup_type = random.choice(powerup_types)
            objects.append({
                'rect': pygame.Rect(x, y, 30, 30),
                'type': powerup_type,
                'value': 1
            })
    
    # Add decorative objects
    for _ in range(5 + level_index // 4):
        x = random.randint(200, config['map_length'] - 100)
        y = 520
        width = random.randint(30, 50)
        height = random.randint(40, 70)
        objects.append({
            'rect': pygame.Rect(x, y, width, height),
            'type': 'decor'
        })
    
    # Generate enemies
    enemies = []
    num_enemies = 10 + (level_index // 2)  # Increased base enemies
    enemy_speed = 55 + (level_index * 3)  # Faster enemies
    
    if gamemode == "speed":
        enemy_speed *= 1.5
        num_enemies += 5
    elif gamemode == "defense":
        enemy_speed *= 0.7
        num_enemies -= 2
    
    if is_boss_level:
        # Boss enemy
        enemies.append({
            'rect': pygame.Rect(config['map_length'] - 200, 500, 60, 60),
            'type': 'boss',
            'direction': -1,
            'speed': 35,
            'alive': True,
            'health': 3
        })
    else:
        for _ in range(max(1, num_enemies)):
            x = random.randint(300, config['map_length'] - 100)
            y = 550
            width = 25 if level_index < 10 else 20  # Smaller enemies
            height = width
            direction = random.choice([1, -1])
            enemies.append({
                'rect': pygame.Rect(x, y, width, height),
                'type': 'goomba',
                'direction': direction,
                'speed': enemy_speed,
                'alive': True
            })
    
    return platforms, spikes, holes, objects, enemies


def main():
    pygame.init()
    init_music()
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    pygame.display.set_caption('Hayden, Jonathan & Abner Runner')
    
    # Game state
    completed_worlds = 0
    completed_levels = {i: 0 for i in range(len(WORLDS))}  # Levels completed per world
    
    running = True
    while running:
        # Character selection
        selected_character = show_character_select(screen)
        
        # Gamemode selection
        selected_gamemode = show_gamemode_select(screen)
        
        # World selection
        selected_world = show_world_select(screen, completed_worlds)
        
        # Level selection
        selected_level = show_level_select(screen, selected_world, completed_levels[selected_world])
        
        # Cloud transition
        show_cloud_transition(screen, WORLDS[selected_world]["name"])
        
        # Check if this is a boss level
        is_boss_level = (selected_level == WORLDS[selected_world]["levels"] - 1 and 
                        selected_world < len(WORLDS) - 1)
        
        # Load config based on difficulty
        difficulty = "easy"  # Could be chosen in menu
        config_file = f'{difficulty}.json'
        with open(config_file) as f:
            config = json.load(f)
        
        # Generate level
        platforms, spikes, holes, objects, enemies = generate_level(
            config, selected_world, selected_level, selected_gamemode, is_boss_level)
        
        # Adjust player stats based on character and gamemode
        player_speed = selected_character["speed"]
        jump_power = selected_character["jump"]
        lives = 3 if selected_gamemode == "defense" else 2
        ground_y = int(SCREEN_HEIGHT * 0.75)
        flag_rect = pygame.Rect(config['map_length'] - 120, ground_y - 160, 20, 160)
        
        game_state = {
            'player_rect': pygame.Rect(100, ground_y - 50, 50, 50),
            'velocity_x': 0,
            'velocity_y': 0,
            'on_ground': True,
            'jump_power': jump_power,
            'player_speed': player_speed,
            'spikes': spikes,
            'platforms': platforms,
            'holes': holes,
            'objects': objects,
            'enemies': enemies,
            'game_over': False,
            'win': False,
            'camera_x': 0,
            'config': config,
            'ground_y': ground_y,
            'lives': lives,
            'size': 'normal',
            'score': 0,
            'character': selected_character,
            'gamemode': selected_gamemode,
            'world': selected_world,
            'level': selected_level,
            'is_boss_level': is_boss_level,
            'animation_frame': 0,
            'animation_state': 'idle',
            'facing_right': True,
            'flag_rect': flag_rect,
            'flag_touched': False,
            'moving_clouds': generate_moving_clouds(),
            'wins': 0,
            'losses': 0,
            'ability_cooldown': 0
        }

        level_running = True
        clock = pygame.time.Clock()
        
        while level_running:
            dt = clock.tick(FPS) / 1000.0
            level_running, restart = handle_events(game_state)
            
            if restart:
                # Reset level
                platforms, spikes, holes, objects, enemies = generate_level(
                    config, selected_world, selected_level, selected_gamemode, is_boss_level)
                ground_y = game_state.get('ground_y', int(SCREEN_HEIGHT * 0.75))
                game_state['player_rect'] = pygame.Rect(100, ground_y - 50, 50, 50)
                game_state['velocity_x'] = 0
                game_state['velocity_y'] = 0
                game_state['on_ground'] = True
                game_state['game_over'] = False
                game_state['win'] = False
                game_state['camera_x'] = 0
                game_state['lives'] = 3 if selected_gamemode == "defense" else 2
                game_state['size'] = 'normal'
                game_state['spikes'] = spikes
                game_state['holes'] = holes
                game_state['platforms'] = platforms
                game_state['objects'] = objects
                game_state['wins'] = 0
                game_state['losses'] = 0
                game_state['ability_cooldown'] = 0
                game_state['enemies'] = enemies
                game_state['score'] = 0
                game_state['flag_touched'] = False
                game_state['flag_rect'] = pygame.Rect(config['map_length'] - 120, ground_y - 160, 20, 160)
            
            if not game_state['game_over']:
                game_state = handle_input(game_state)
                game_state = update(dt, game_state)
            
            background = create_background()
            draw(screen, game_state, background)
            
            # Check for level completion
            if game_state['win']:
                if is_boss_level:
                    # Boss defeated - unlock next world
                    completed_worlds = max(completed_worlds, selected_world + 1)
                    show_world_complete_screen(screen, selected_world)
                else:
                    # Regular level completed
                    completed_levels[selected_world] = max(completed_levels[selected_world], selected_level + 1)
                    show_level_complete_screen(screen, selected_world, selected_level)
                break
            
            # Check for game over
            if game_state['game_over'] and game_state['lives'] <= 0:
                show_game_over_screen(screen, game_state)
                break
        
        if not running:
            break
    
    pygame.quit()
    sys.exit()


if __name__ == '__main__':
    main()
