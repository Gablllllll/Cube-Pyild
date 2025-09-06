from ursina import *
import random
import json

app = Ursina()

window.color=color.light_gray
camera.position = (0,0,-30)
cube_size = 2
spawn_distance = 20
player_size = 1
outline_thickness = 0.1
gameover = False
proximity_threshold = 10
warning_sound = Audio('gab-bg.mp3', loop=True, autoplay=True)
warning_sound.volume = 0.2

score = 0
high_score = 0

try:
    with open('high_score.json') as f:
        high_score = json.load(f)
except FileNotFoundError:
    high_score = 0

game_over_text = Text(text="Game Over!", scale=4, origin=(0, -2), color=color.red, enabled=False)
restart_text = Text(text='Hit "Space bar" to restart.', scale=2, origin=(0, -1), color=color.red, enabled=False)
title_text = Text(text="CUBE PYILD", scale=4, origin= (0,-3), color=color.red, enabled = True)
score_text = Text(text=f"Score: {score}", scale=2, origin=(0, -8), color=color.black, enabled=False)
high_score_text = Text(text=f"High Score: {high_score}", scale=2, origin=(0, -4), color=color.black)

def start_game():
    global gameover, score

    gameover = False
    score = 0
    score_text.text = f"Score: {score}"
    score_text.enabled = True
    high_score_text.enabled = False
    start_button.disable()
    screen.enabled = True
    title_text.enabled = False
    for cube in cubes:
        cube.enabled = True

start_button = Button(
    text='Start Game',
    color= color.black,
    text_color=color.white,
    scale=(0.5, 0.2),
    position=(0,0),
    on_click=start_game

)

class Screen(Entity):
    def __init__(self):
        super().__init__(
            model='cube',
            color=color.green,
            scale=(1,1,1),
            position=(0,0,0),
            collider='box'
        )

        self.outline_top = Entity(
            parent=self,
            model='cube',
            color=color.black90,
            scale=(player_size + outline_thickness, outline_thickness, player_size + outline_thickness),
            position=(0, (player_size + outline_thickness)/ 2.2, 0)
        )
        self.outline_bottom = Entity(
            parent=self,
            model='cube',
            color=color.black90,
            scale=(player_size + outline_thickness, outline_thickness, player_size + outline_thickness),
            position=(0, -(player_size + outline_thickness) / 2.2, 0)
        )
        self.outline_left = Entity(
            parent=self,
            model='cube',
            color=color.black90,
            scale=(outline_thickness + outline_thickness, player_size + outline_thickness),
            position=(-(player_size + outline_thickness) / 2.2, 0,0)
        )
        self.outline_right = Entity(
            parent=self,
            model='cube',
            color=color.black90,
            scale=(outline_thickness,player_size + outline_thickness, player_size + outline_thickness),
            position=((player_size + outline_thickness) / 2.2, 0,0)
        )

        self.x = clamp(self.x, -10, 10)
        self.y = clamp(self.y, -5, 5)
        self.speed = 10

    def update(self):
        global gameover, score
        nearest_distance = float('inf')

        if not gameover:

            if held_keys['a']:
                self.x -= self.speed * time.dt
            if held_keys['d']:
                self.x += self.speed * time.dt
            if held_keys['w']:
                self.y += self.speed * time.dt
            if held_keys['s']:
                self.y -= self.speed * time.dt

            score += 1
            score_text.text = f"Score: {score}"
            check_for_new_high_score(score)

            if score > high_score:
                high_score_text.text = f"High Score: {score}"

            self.x = clamp(self.x, -10, 10)
            self.y = clamp(self.y, -5, 5)

            for cube in cubes:
                distance = distance_xz(self.position, cube.position)
            if distance < nearest_distance:
                nearest_distance = distance

            # Adjust the sound volume based on the nearest obstacle
            if nearest_distance < proximity_threshold:
                warning_sound.volume = min(1, 0.2 + 0.8 * (proximity_threshold - nearest_distance) / proximity_threshold)
            else:
                warning_sound.volume = 0.1

            for cube in cubes:
                if self.intersects(cube.cube):
                    gameover = True
                    game_over_text.enabled = True
                    restart_text.enabled = True
                    break

    def input(self, key):
        if key == 'space' and gameover:
            self.restart_game()
            game_over_text.enabled = False
            restart_text.enabled = False

    def restart_game(self):
        global gameover, score

        gameover = False
        self.x = 0
        self.y = 0
        for cube in cubes:
            cube.position = (random.uniform(-10, 10), random.uniform(-5, 5), spawn_distance)
            cube.speed = random.randint(5, 15)

        score = 0
        score_text.text = f"Score: {score}"

def save_high_score(new_high_score):
    with open('high_score.json', 'w') as f:
        json.dump(new_high_score, f)

def check_for_new_high_score(current_score):
    global high_score

    if current_score > high_score:
        save_high_score(current_score)
        high_score = current_score
        high_score_text.text = f"High Score: {high_score}"


class ObstacleCube(Entity):
    def __init__(self):
        super().__init__()

        self.cube = Entity(
            parent=self,
            model='cube',
            color=color.white,
            scale=(cube_size, cube_size, cube_size),
            position=(0, 0, 0),
            collider='box',
        )
        self.outline_top = Entity(
            parent=self,
            model='cube',
            collider='box',
            color=color.black90,
            scale=(cube_size + outline_thickness, outline_thickness, cube_size + outline_thickness),
            position=(0,(cube_size + outline_thickness) / 2.1, 0)
        )
        self.outline_bottom = Entity(
            parent=self,
            model='cube',
            collider='box',
            color=color.black90,
            scale=(cube_size + outline_thickness, outline_thickness, cube_size + outline_thickness),
            position=(0, -(cube_size + outline_thickness) / 2.1, 0)
        )
        self.outline_top = Entity(
            parent=self,
            model='cube',
            collider='box',
            color=color.black90,
            scale=(outline_thickness, cube_size + outline_thickness, cube_size + outline_thickness),
            position=(-(cube_size + outline_thickness) / 2.1,0, 0)
        )
        self.outline_top = Entity(
            parent=self,
            model='cube',
            collider='box',
            color=color.black90,
            scale=(outline_thickness, cube_size + outline_thickness, cube_size + outline_thickness),
            position=((cube_size + outline_thickness) / 2.1,0, 0)
        )

        self.position = (random.uniform(-10, 10),random.uniform(-5, 5),spawn_distance)
        self.speed = random.randint(5,10)

    def update(self):
        global gameover
        if not gameover:

            self.position -= (0, 0, self.speed * time.dt)

            if self.z < -spawn_distance:
                self.position = (random.uniform(-10, 10), random.uniform(-5, 5), spawn_distance)
                self.speed = random.randint(5, 10)

start_button.on_click = start_game

screen = Screen()
cubes = [ObstacleCube() for _ in range(10)]

screen.enabled = False
for cube in cubes:
    cube.enabled = True

app.run()