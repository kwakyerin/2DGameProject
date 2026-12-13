from pico2d import*
from transform_effect import transform_effect
from effect import Effect, FireEffect, FireAttackEffect, BubbleEffect
from Pink import Pink
from Blue import Blue
from Yellow import Yellow
from stage_01 import stage_01
from stage_01_1 import stage_01_1
from stage_02 import stage_02
from stage_02_1 import stage_02_1
from stage_03 import stage_03
from eventmap import eventmap
from bossmap import bossmap
from monster_01 import monster_01
from monster_02 import monster_02
from monster_05 import monster_05
from monster_cloud import Cloud
from UI import UI
from item import Item
from collision import CHARACTER_HALF_HEIGHT, CHARACTER_HALF_WIDTH
from game_screens import GameScreens
from audio_manager import GameAudio

SCREEN_WIDTH = 1100
SCREEN_HEIGHT = 650
SCREEN_EDGE = 25
GAME_CLEAR_BUTTON_DELAY = 1.5
GAME_CLEAR_BUTTON_WIDTH = 300
GAME_CLEAR_BUTTON_HEIGHT = 100
GAME_CLEAR_BUTTON_GAP = 40
GAME_CLEAR_BUTTON_Y = 180
GAME_OVER_BUTTON_HOVER_SCALE = 1.08
RESPAWN_EDGE_PADDING = 10
AUTO_RESPAWN_AFTER_DEATH = False
STAGES = (stage_01, stage_01_1, stage_02, stage_02_1, stage_03, eventmap, bossmap)
ARROW_GATED_STAGES = (0, 1, 2, 3)
ITEM_CHARACTER_CLASSES = {
    'pink': Pink,
    'blue': Blue,
    'yellow': Yellow,
}
TRANSFORM_KEY_COLORS = {
    SDLK_1: 'pink',
    SDLK_2: 'blue',
    SDLK_3: 'yellow',
}
START_STAGE = stage_01

#월드 구성하는 객체들 초기화
def reset_world():
    global running, character, transformeffect, treat_effect
    global fire_effect, fire_attack_effect, bubble_effect
    global ui, game_clear_image, game_cleared, game_clear_shown_at, game_clear_buttons
    global game_over, game_over_image, game_over_buttons, game_over_mouse_position
    global stage1,stage_index,monsters,centipedes,items,attack_hit
    global cloud_monsters, stage_02_1_monsters
    global unlocked_colors

    running=True
    game_cleared=False
    game_over=False
    game_over_mouse_position = None
    game_clear_shown_at = None
    stage_index=STAGES.index(START_STAGE)
    stage1=STAGES[stage_index]()
    character=Pink()
    monsters = [
        monster_01(250, 55),
        monster_01(850, 55),
        monster_01(200, 402, draw_y_offset=5),
        monster_01(730, 507, draw_y_offset=5),
    ]
    centipedes = [monster_02(x, 55) for x in (250, 550, 850)]
    cloud_monsters = [
        Cloud(x, y, SCREEN_WIDTH, SCREEN_HEIGHT)
        for x, y in ((200, 405), (900, 405))
    ]
    stage_02_1_monsters = [monster_05(690, 260), monster_05(560, 540)]
    items = {
        1: [Item('blue', 550, 205)],
        3: [Item('yellow', 200, 100)],
    }
    unlocked_colors = {'pink'}
    attack_hit=False
    transformeffect=transform_effect(character.x,character.y)
    treat_effect=Effect()
    fire_effect=FireEffect()
    fire_attack_effect=FireAttackEffect()
    bubble_effect=BubbleEffect()
    ui=UI()
    audio.sync_game_state(
        stage_index,
        game_over=False,
        game_cleared=False,
        raining=False,
        thunder_active=False,
    )
    game_clear_image=load_image('UI/GameClear.png')
    center_x = SCREEN_WIDTH // 2
    button_offset = (GAME_CLEAR_BUTTON_WIDTH + GAME_CLEAR_BUTTON_GAP) // 2
    game_clear_buttons = (
        ('first', load_image('UI/First.png'), center_x - button_offset),
        ('end', load_image('UI/End.png'), center_x + button_offset),
    )
    game_over_image = load_image('UI/GameOver.png')
    game_over_buttons = (
        ('restart', load_image('UI/Restart.png'), center_x - button_offset),
        ('first', load_image('UI/First.png'), center_x + button_offset),
    )
    pass


def game_clear_buttons_visible():
    return (
        game_clear_shown_at is not None
        and get_time() - game_clear_shown_at >= GAME_CLEAR_BUTTON_DELAY
    )


def game_over_button_at(position):
    if position is None:
        return None

    mouse_x, mouse_y = position
    if abs(mouse_y - GAME_CLEAR_BUTTON_Y) >= GAME_CLEAR_BUTTON_HEIGHT / 2:
        return None
    for action, _, x in game_over_buttons:
        if abs(mouse_x - x) < GAME_CLEAR_BUTTON_WIDTH / 2:
            return action
    return None


def is_raining():
    return stage_index in (2, 3) and (
        stage1.white_flash_active
        or stage1.rain_opacity > 0
        or stage1.rain_density > 0
    )

def stop_active_skills():
    treat_effect.is_active = False
    fire_effect.is_active = False
    bubble_effect.is_active = False
    fire_attack_effect.projectiles.clear()


def play_enemy_death_sound(monster):
    if monster.state != 'death':
        return
    if isinstance(monster, monster_01):
        audio.play_effect('slime_dead')
    elif isinstance(monster, monster_02):
        audio.play_effect('stage_01_01_dead')
    elif isinstance(monster, monster_05):
        audio.play_effect('bat_dead')


def is_skill_active():
    return (
        treat_effect.is_active
        or fire_effect.is_active
        or bubble_effect.is_active
        or bool(fire_attack_effect.projectiles)
    )

def can_transform_color(color):
    return color in unlocked_colors and not is_skill_active()

def get_skill_cooldown_progress(effect):
    if not effect.is_active:
        return 1
    return min(effect.elapsed_time / effect.DURATION, 1)

def start_death_if_out_of_lives():
    global game_over

    if ui.lost_hearts >= UI.HEART_COUNT:
        character.die()
        stop_active_skills()
        transformeffect.is_active = False
        game_over = True

def get_visible_stage_items():
    if stage_index in (1, 3) and not are_stage_monsters_defeated():
        return ()
    return items.get(stage_index, ())


def collect_items(stage_items):
    if is_skill_active():
        return

    for item in stage_items[:]:
        if item.check_collision(character):
            unlocked_colors.add(item.color)
            transform_character(ITEM_CHARACTER_CLASSES[item.color])
            stage_items.remove(item)

def get_respawn_position():
    platforms = getattr(stage1, 'platforms', None)
    if platforms:
        is_platform_active = getattr(stage1, '_is_platform_active', None)
        if callable(is_platform_active):
            platforms = [
                platform
                for platform in platforms
                if is_platform_active(platform)
            ]
        if platforms:
            platform = min(platforms, key=lambda value: value['x'])
            x = platform['x'] + platform.get('collision_offset_x', 0)
            x = max(
                SCREEN_EDGE + RESPAWN_EDGE_PADDING,
                min(
                    SCREEN_WIDTH - SCREEN_EDGE - RESPAWN_EDGE_PADDING,
                    x,
                ),
            )
            platform_top = (
                platform['y'] + platform['height'] / 2
                + platform.get('collision_offset_y', 0)
            )
            return x, platform_top + CHARACTER_HALF_HEIGHT

    if hasattr(stage1, 'left') and hasattr(stage1, 'top'):
        x = max(
            SCREEN_EDGE + RESPAWN_EDGE_PADDING,
            stage1.left + CHARACTER_HALF_WIDTH,
        )
        return x, stage1.top + CHARACTER_HALF_HEIGHT

    raise RuntimeError('Current stage has no respawn platform')

def damage_character():
    character.hurt()
    ui.lose_heart()
    ui.was_hurt = character.is_hurt


def respawn_after_fall():
    damage_character()
    place_character_at_respawn()


def place_character_at_respawn():
    character.x, character.y = get_respawn_position()
    character.speed = 0
    character.vy = 0
    character.on_ground = True
    character.is_attack = False
    character.frame = 0
    character.animation_time = 0

#게임 상태 업데이트
def update_world():
    global stage1,stage_index,attack_hit,game_cleared

    if game_cleared:
        return

    if character.is_dead:
        character.update()
        if (
            AUTO_RESPAWN_AFTER_DEATH
            and character.frame == character.DEATH_FRAME_COUNT - 1
            and character.animation_time >= character.DEATH_FRAME_DELAY
        ):
            place_character_at_respawn()
            character.is_dead = False
            ui.restore_health()
            if stage_index in (0, 1):
                for monster in get_stage_monsters():
                    # Spawning in contact should not count as a new hit.
                    monster.check_character_contact(character)
        return

    # Use the clear state from the previous frame so the arrow is drawn first.
    can_advance = stage_index not in ARROW_GATED_STAGES or is_stage_cleared()
    # Make a newly revealed orb collectible after it has been drawn.
    previous_stage_index = stage_index
    stage_items = get_visible_stage_items()
    previous_x = character.x
    previous_y = character.y
    character.update()
    active_monsters = get_stage_monsters()
    was_boss_dashing = (
        isinstance(stage1, bossmap) and stage1.boss.state == 'dash'
    )
    for monster in active_monsters:
        monster.update(character, stage1)
    if (
        isinstance(stage1, bossmap)
        and not was_boss_dashing
        and stage1.boss.state == 'dash'
    ):
        audio.play_effect('boss_run')
    if stage_index == 4 and stage1.monster.apply_black_hole(character, bubble_effect.is_active):
        damage_character()
    if character.is_attack and not attack_hit:
        for monster in active_monsters:
            if monster.hit_by(character):
                play_enemy_death_sound(monster)
                attack_hit = True
                break

    if character.x >= SCREEN_WIDTH - SCREEN_EDGE:
        if can_advance and stage_index < len(STAGES) - 1:
            stage_index += 1
            stage1 = STAGES[stage_index]()
            ui.next_visible_since = None
            character.x = SCREEN_EDGE
            previous_x = character.x
        else:
            character.x = SCREEN_WIDTH - SCREEN_EDGE
            previous_x = character.x
    elif character.x <= SCREEN_EDGE:
        character.x = SCREEN_EDGE
        previous_x = character.x

    if previous_stage_index == 2 and stage_index != 2:
        for cloud in cloud_monsters:
            cloud.leave_stage()
    elif previous_stage_index == 3 and stage_index != 3:
        for monster in stage_02_1_monsters:
            monster.leave_stage()

    stage1.resolve_character_collision(character, previous_x, previous_y)
    if character.y + CHARACTER_HALF_HEIGHT < 0:
        respawn_after_fall()
    else:
        if stage_index != previous_stage_index:
            stage_items = get_visible_stage_items()
        collect_items(stage_items)

    if stage_index == 0:
        stage1.update_leaves()
    elif stage_index == 1:
        stage1.update_leaves()
    elif stage_index in (2, 3):
        stage1.update_rain()
    elif stage_index == 4:
        stage1.update_asteroids(character, bubble_effect.is_active)

    if is_raining():
        stop_active_skills()

    hurt = getattr(character, 'hurt', None)
    if stage_index in (0, 1):
        touching_monster = False
        for monster in get_stage_monsters():
            if bubble_effect.is_active:
                monster.character_touching = False
            elif monster.check_character_contact(character):
                touching_monster = True
        if (
            touching_monster
            and callable(hurt)
            and not bubble_effect.is_active
        ):
            hurt()
    if stage_index == 2:
        for cloud in cloud_monsters:
            cloud.update_water(character, bubble_effect.is_active)
    elif stage_index == 3:
        for monster in stage_02_1_monsters:
            if monster.dash_hits(character) and not bubble_effect.is_active:
                character.hurt()
    elif (
        isinstance(stage1, bossmap)
        and not bubble_effect.is_active
        and not character.is_hurt
        and stage1.boss.attacks_hit(character, previous_x)
    ):
        damage_character()
    ui.update(character.is_hurt)
    start_death_if_out_of_lives()

    transformeffect.x=character.x
    transformeffect.y=character.y
    
    transformeffect.update()
    treat_effect.update(character.x, character.y)
    fire_effect.update(character.x, character.y)
    fire_attack_effect.update()
    attack_targets = get_stage_monsters()
    if attack_targets:
        for projectile in fire_attack_effect.projectiles[:]:
            frame = FireAttackEffect.FRAME_RECTS[projectile['frame']]
            projectile_width = frame[2] * FireAttackEffect.DRAW_SCALE
            projectile_height = frame[3] * FireAttackEffect.DRAW_SCALE
            for monster in attack_targets:
                if monster.hit_by_fire_attack(
                    projectile['x'],
                    projectile['y'],
                    projectile_width,
                    projectile_height,
                ):
                    play_enemy_death_sound(monster)
                    fire_attack_effect.projectiles.remove(projectile)
                    break
    bubble_effect.update(character.x, character.y)
    if (
        isinstance(stage1, bossmap)
        and stage1.boss.state == 'dead'
    ):
        if not game_cleared:
            audio.play_effect('boss_dead')
        game_cleared = True
        stop_active_skills()
    audio.sync_game_state(
        stage_index,
        game_over=game_over,
        game_cleared=game_cleared,
        raining=is_raining(),
        thunder_active=(
            stage_index in (2, 3) and stage1.white_flash_active
        ),
    )
    pass

#화면에 그리기
def render_world():
    global game_clear_shown_at

    clear_canvas()
    stage1.draw()
    for monster in get_stage_monsters():
        monster.draw()
    if stage_index == 4:
        stage1.draw_hazards()
    arrow_visible = isinstance(stage1, eventmap) or (
        stage_index < len(STAGES) - 1
        and are_stage_monsters_defeated()
        and not items.get(stage_index)
    )
    arrow_base_y = stage1.get_exit_platform_top() if arrow_visible and stage_index == 2 else 0
    ui.draw_next(arrow_visible, base_y=arrow_base_y)
    for item in get_visible_stage_items():
        item.draw()
    transformeffect.draw()
    treat_effect.draw()
    fire_effect.draw()
    character.draw()
    fire_attack_effect.draw()
    bubble_effect.draw()
    if stage_index in (2, 3):
        stage1.draw_white_flash()
    ui.draw({
        'pink': get_skill_cooldown_progress(treat_effect),
        'blue': get_skill_cooldown_progress(bubble_effect),
        'yellow': get_skill_cooldown_progress(fire_effect),
    }, unlocked_colors)
    if game_cleared:
        game_clear_image.draw(
            SCREEN_WIDTH / 2,
            SCREEN_HEIGHT / 2,
            900,
            300,
        )
        if game_clear_buttons_visible():
            for _, image, x in game_clear_buttons:
                image.draw(
                    x, GAME_CLEAR_BUTTON_Y,
                    GAME_CLEAR_BUTTON_WIDTH, GAME_CLEAR_BUTTON_HEIGHT,
                )
    elif game_over:
        game_over_image.draw(
            SCREEN_WIDTH / 2,
            SCREEN_HEIGHT / 2,
            900,
            300,
        )
        hovered_button = game_over_button_at(game_over_mouse_position)
        for action, image, x in game_over_buttons:
            scale = (
                GAME_OVER_BUTTON_HOVER_SCALE
                if action == hovered_button else 1
            )
            image.draw(
                x, GAME_CLEAR_BUTTON_Y,
                round(GAME_CLEAR_BUTTON_WIDTH * scale),
                round(GAME_CLEAR_BUTTON_HEIGHT * scale),
            )
    update_canvas()
    if game_cleared and game_clear_shown_at is None:
        game_clear_shown_at = get_time()


def is_stage_cleared():
    if stage_index == 3:
        return 'yellow' in unlocked_colors

    return (
        stage_index in ARROW_GATED_STAGES
        and are_stage_monsters_defeated()
        and (stage_index != 1 or not items.get(stage_index))
    )


def are_stage_monsters_defeated():
    stage_monsters = get_stage_monsters()
    return bool(stage_monsters) and all(
        monster.state == 'dead' for monster in stage_monsters
    )


def get_stage_monsters():
    if stage_index == 0:
        return monsters
    if stage_index == 1:
        return centipedes
    if stage_index == 2:
        return cloud_monsters
    if stage_index == 3:
        return stage_02_1_monsters
    if stage_index == 4:
        return (stage1.monster,)
    if isinstance(stage1, bossmap):
        return (stage1.boss,)
    return ()

#캐릭터를 바꿀 때 현재 플레이 상태 유지
def transform_character(character_class):
    global character

    audio.play_effect('change')
    previous_character = character
    character = character_class()
    for attribute in (
        'x', 'y', 'frame', 'speed', 'dir', 'on_ground', 'vy',
        'gravity', 'jump_power', 'is_attack', 'animation_time',
        'is_hurt', 'hurt_animation_time',
    ):
        setattr(character, attribute, getattr(previous_character, attribute))
    transformeffect.start()

    # 현재 스테이지가 색깔 타일 맵일 때만 적용
    if isinstance(stage1, eventmap):

        if character_class == Pink:
            stage1.change_color(1)

        elif character_class == Blue:
            stage1.change_color(2)

        elif character_class == Yellow:
            stage1.change_color(3)

    transformeffect.start()

#컨트롤 관리
def handle_events():
    global running, character, attack_hit, game_over_mouse_position

    event_list = get_events()

    for event in event_list:
        if event.type == SDL_QUIT or (
            event.type == SDL_KEYDOWN and event.key == SDLK_ESCAPE
        ):
            running = False
            return

        if game_cleared:
            if (
                event.type == SDL_MOUSEBUTTONDOWN
                and event.button == SDL_BUTTON_LEFT
                and game_clear_buttons_visible()
            ):
                mouse_y = SCREEN_HEIGHT - 1 - event.y
                if abs(mouse_y - GAME_CLEAR_BUTTON_Y) < GAME_CLEAR_BUTTON_HEIGHT / 2:
                    for action, _, x in game_clear_buttons:
                        if abs(event.x - x) < GAME_CLEAR_BUTTON_WIDTH / 2:
                            audio.play_effect('click')
                            if action == 'end':
                                running = False
                            return action
            continue

        if game_over:
            if event.type in (SDL_MOUSEMOTION, SDL_MOUSEBUTTONDOWN):
                game_over_mouse_position = (
                    event.x, SCREEN_HEIGHT - 1 - event.y,
                )
            if (
                event.type == SDL_MOUSEBUTTONDOWN
                and event.button == SDL_BUTTON_LEFT
            ):
                action = game_over_button_at(game_over_mouse_position)
                if action is not None:
                    audio.play_effect('click')
                    return action
            continue

        if event.type==SDL_KEYDOWN:
            if character.is_dead:
                continue
            elif event.key==SDLK_a:
                character.dir=-1
                character.speed=4
                character.frame=0
                character.is_attack=False
            elif event.key==SDLK_d:
                character.dir=1
                character.speed=4
                character.frame=0
                character.is_attack=False
            elif event.key==SDLK_j:
                if isinstance(character, Yellow) and fire_effect.is_active:
                    fire_attack_effect.start(
                        character.x, character.y, character.dir
                    )
                    character.is_attack = False
                    character.frame = 0
                    character.animation_time = 0
                    character.speed = 0
                else:
                    was_attacking = character.is_attack
                    character.attack()
                    if not was_attacking and character.is_attack:
                        attack_hit = False
                    character.speed=0
            elif event.key==SDLK_w:
                character.jump()
            elif event.key in TRANSFORM_KEY_COLORS:
                color = TRANSFORM_KEY_COLORS[event.key]
                if can_transform_color(color):
                    transform_character(ITEM_CHARACTER_CLASSES[color])
            elif event.key==SDLK_k:
                if not is_raining():
                    if isinstance(character, Yellow):
                        fire_effect.start(character.x, character.y)
                    elif isinstance(character, Blue):
                        bubble_effect.start(character.x, character.y)
                    elif not treat_effect.is_active:
                        treat_effect.start(character.x, character.y)
                        ui.heal()

        elif event.type==SDL_KEYUP and not character.is_dead:
            if event.key==SDLK_a and character.dir==-1:
                character.speed=0
                character.frame=0
            elif event.key==SDLK_d and character.dir==1:
                character.speed=0
                character.frame=0


def main(show_start=True):
    global audio

    open_canvas(SCREEN_WIDTH, SCREEN_HEIGHT)
    try:
        audio = GameAudio()
        while True:
            if show_start:
                audio.set_music(None)
                screens = GameScreens(
                    SCREEN_WIDTH, SCREEN_HEIGHT,
                    lambda: audio.play_effect('click'),
                )
                if not screens.show_start_menu():
                    return

            reset_world()
            while running:
                action = handle_events()
                if action in ('first', 'restart') or not running:
                    break
                update_world()
                render_world()
                delay(0.01)
            if not running:
                return
            show_start = action != 'restart'
    finally:
        close_canvas()


if __name__ == '__main__':
    main(show_start=True)
