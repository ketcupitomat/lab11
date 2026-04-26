import pygame
import random
import sys

pygame.init()

# ================= НАСТРОЙКИ =================
CELL = 20
COLS, ROWS = 30, 25
HUD_H = 50

WIDTH = CELL * COLS
HEIGHT = CELL * ROWS + HUD_H

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Snake")

clock = pygame.time.Clock()

# Скорость (СДЕЛАНО МЕДЛЕННЕЕ)
BASE_FPS = 6
FPS_PER_LEVEL = 1
MAX_FPS = 12

FOODS_PER_LEVEL = 4

# Цвета
WHITE = (255, 255, 255)
GREEN = (50, 200, 50)
DARK_GREEN = (0, 150, 0)
RED = (200, 0, 0)
BLACK = (0, 0, 0)
GRAY = (40, 40, 40)

font = pygame.font.SysFont(None, 30)

# Направления
UP = (0, -1)
DOWN = (0, 1)
LEFT = (-1, 0)
RIGHT = (1, 0)
OPPOSITE = {UP: DOWN, DOWN: UP, LEFT: RIGHT, RIGHT: LEFT}


# ================= ФУНКЦИЯ ЕДЫ =================
def generate_food(snake):
    """Еда НЕ появляется на змее"""
    while True:
        x = random.randint(1, COLS - 2)
        y = random.randint(1, ROWS - 2)
        if (x, y) not in snake:
            return (x, y)


# ================= ЗМЕЯ =================
class Snake:
    def __init__(self):
        self.body = [(COLS // 2, ROWS // 2)]
        self.direction = RIGHT
        self.next_dir = RIGHT
        self.grow = False

    def move(self):
        self.direction = self.next_dir
        head = self.body[0]
        new_head = (head[0] + self.direction[0], head[1] + self.direction[1])

        self.body.insert(0, new_head)

        if not self.grow:
            self.body.pop()
        else:
            self.grow = False

    def change_direction(self, new_dir):
        if new_dir != OPPOSITE[self.direction]:
            self.next_dir = new_dir

    def draw(self, screen):
        for i, (x, y) in enumerate(self.body):
            color = DARK_GREEN if i == 0 else GREEN
            pygame.draw.rect(
                screen, color,
                (x * CELL, y * CELL + HUD_H, CELL, CELL)
            )

    def hit_wall(self):
        x, y = self.body[0]
        return not (1 <= x < COLS - 1 and 1 <= y < ROWS - 1)

    def hit_self(self):
        return self.body[0] in self.body[1:]


# ================= ИГРА =================
def main():
    snake = Snake()
    food = generate_food(snake.body)
    food_value = random.choice([1, 2, 3])
    food_timer = 0
    FOOD_LIFETIME = 40  # ~6 секунд при FPS=6 


    score = 0
    level = 1
    foods_eaten = 0
    fps = BASE_FPS

    running = True
    game_over = False

    while running:
        clock.tick(fps)

        # -------- СОБЫТИЯ --------
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if event.type == pygame.KEYDOWN:
                if game_over:
                    if event.key == pygame.K_r:
                        return main()
                else:
                    if event.key == pygame.K_UP:
                        snake.change_direction(UP)
                    if event.key == pygame.K_DOWN:
                        snake.change_direction(DOWN)
                    if event.key == pygame.K_LEFT:
                        snake.change_direction(LEFT)
                    if event.key == pygame.K_RIGHT:
                        snake.change_direction(RIGHT)

        if not game_over:
            snake.move()

            # --- СТОЛКНОВЕНИЯ ---
            if snake.hit_wall() or snake.hit_self():
                game_over = True

            # --- ЕДА ---
            elif snake.body[0] == food:
                snake.grow = True
                score += food_value  # учитываем вес еды
                food_timer = 0       # сброс таймера
                food_value = random.choice([1, 2, 3])
                foods_eaten += 1
                food = generate_food(snake.body)

                # --- УРОВНИ ---
                if foods_eaten % FOODS_PER_LEVEL == 0:
                    level += 1
                    fps = min(MAX_FPS, BASE_FPS + (level - 1) * FPS_PER_LEVEL)
            food_timer += 1

            # Если еда "пропала"
            if food_timer > FOOD_LIFETIME:
                food = generate_food(snake.body)
                food_value = random.choice([1, 2, 3])
                food_timer = 0
        # -------- ОТРИСОВКА --------
        screen.fill(BLACK)

        # Сетка
        for x in range(COLS):
            for y in range(ROWS):
                pygame.draw.rect(
                    screen, (30, 30, 30),
                    (x * CELL, y * CELL + HUD_H, CELL, CELL), 1
                )

        # HUD
        pygame.draw.rect(screen, GRAY, (0, 0, WIDTH, HUD_H))
        score_text = font.render(f"Score: {score}", True, WHITE)
        level_text = font.render(f"Level: {level}", True, WHITE)

        screen.blit(score_text, (10, 10))
        screen.blit(level_text, (10, 30))

        # Еда
        # Цвет зависит от ценности еды
        if food_value == 1:
            color = (200, 0, 0)      # красный
        elif food_value == 2:
            color = (255, 165, 0)    # оранжевый
        else:
            color = (255, 255, 0)    # жёлтый

        pygame.draw.rect(
            screen, color,
            (food[0] * CELL, food[1] * CELL + HUD_H, CELL, CELL)
        )

        # Змея
        snake.draw(screen)

        # Game Over
        if game_over:
            text = font.render("GAME OVER (R to restart)", True, RED)
            screen.blit(text, (WIDTH // 2 - 120, HEIGHT // 2))

        pygame.display.update()


if __name__ == "__main__":
    main()