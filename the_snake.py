import sys
from random import choice

import pygame as pg

SCREEN_WIDTH, SCREEN_HEIGHT = 640, 480
GRID_SIZE = 20
GRID_WIDTH = SCREEN_WIDTH // GRID_SIZE
GRID_HEIGHT = SCREEN_HEIGHT // GRID_SIZE

CENTR_OF_GAME_FIELD = (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)

UP = (0, -1)
DOWN = (0, 1)
LEFT = (-1, 0)
RIGHT = (1, 0)

TURNS = {
    pg.K_UP: (UP, DOWN),
    pg.K_DOWN: (DOWN, UP),
    pg.K_LEFT: (LEFT, RIGHT),
    pg.K_RIGHT: (RIGHT, LEFT),
}

BLACK = (0, 0, 0)
LIGHT_BLUE = (93, 216, 228)
RED = (255, 0, 0)
GREEN = (0, 255, 0)

BOARD_BACKGROUND_COLOR = BLACK
BORDER_COLOR = LIGHT_BLUE
APPLE_COLOR = RED
SNAKE_COLOR = GREEN

SPEED = 20

screen = pg.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT), 0, 32)
pg.display.set_caption('Змейка')
clock = pg.time.Clock()


class GameObject:
    """Базовый класс игрового объекта."""

    def __init__(
            self,
            position: tuple[int, int] = CENTR_OF_GAME_FIELD,
            body_color: tuple[int, int, int] = BLACK,
    ):
        self.position = position
        self.body_color = body_color

    def draw(self):
        """Отрисовывает игровой объект."""
        raise NotImplementedError(
            f'Класс {type(self).__name__} должен реализовать метод draw().'
        )

    def _draw_cell(self, position):
        """Рисует клетку игрового объекта с рамкой."""
        rect = pg.Rect(position, (GRID_SIZE, GRID_SIZE))
        pg.draw.rect(screen, self.body_color, rect)
        pg.draw.rect(screen, BORDER_COLOR, rect, 1)


class Apple(GameObject):
    """Класс яблока."""

    def __init__(
            self,
            body_color: tuple[int, int, int] = APPLE_COLOR,
            occupied_positions=(),
    ):
        super().__init__(body_color=body_color)
        self.randomize_position(occupied_positions)

    def randomize_position(self, occupied_positions=()):
        """Устанавливает яблоко в случайную свободную клетку."""
        occupied_cells = set(occupied_positions)
        free_positions = [
            (column * GRID_SIZE, row * GRID_SIZE)
            for column in range(GRID_WIDTH)
            for row in range(GRID_HEIGHT)
            if (column * GRID_SIZE, row * GRID_SIZE) not in occupied_cells
        ]
        self.position = choice(free_positions) if free_positions else None

    def draw(self):
        """Отрисовывает яблоко."""
        if self.position is not None:
            self._draw_cell(self.position)


class Snake(GameObject):
    """Класс змейки."""

    def __init__(
            self,
            body_color: tuple[int, int, int] = SNAKE_COLOR,
            length: int = 1,
            direction: tuple[int, int] = RIGHT,
            next_direction=None,
            last=None,
    ):
        super().__init__(body_color=body_color)
        self.length = length
        self.positions: list[tuple[int, int]] = [self.position]
        self.direction = direction
        self.next_direction = next_direction
        self.last = last

    def get_head_position(self):
        """Возвращает позицию головы змейки."""
        return self.positions[0]

    def move(self):
        """Перемещает змейку на одну ячейку в направлении движения."""
        head_position_x, head_position_y = self.get_head_position()
        head_position_x += self.direction[0] * GRID_SIZE
        head_position_y += self.direction[1] * GRID_SIZE
        head_position_x %= SCREEN_WIDTH
        head_position_y %= SCREEN_HEIGHT
        self.positions.insert(0, (head_position_x, head_position_y))

        self.last = None
        if len(self.positions) > self.length:
            self.last = self.positions.pop()

    def update_direction(self):
        """Обновляет текущее направление движения змейки."""
        if self.next_direction:
            self.direction = self.next_direction
            self.next_direction = None

    def reset(self):
        """Сбрасывает змейку в исходное состояние."""
        self.length = 1
        self.positions = [self.position]
        self.direction = choice([UP, DOWN, LEFT, RIGHT])
        self.next_direction = None
        self.last = None

    def draw(self):
        """Стирает освободившуюся клетку хвоста и рисует голову."""
        if self.last is not None:
            last_rect = pg.Rect(self.last, (GRID_SIZE, GRID_SIZE))
            pg.draw.rect(screen, BOARD_BACKGROUND_COLOR, last_rect)

        self._draw_cell(self.get_head_position())


def handle_keys(game_object):
    """Обрабатывает действия игрока."""
    for event in pg.event.get():
        if event.type == pg.QUIT or (
            event.type == pg.KEYDOWN and event.key == pg.K_ESCAPE
        ):
            pg.quit()
            sys.exit()
        elif event.type == pg.KEYDOWN and event.key in TURNS:
            new_direction, opposite = TURNS[event.key]
            if game_object.direction != opposite:
                game_object.next_direction = new_direction


def main():
    """Запускает игровой цикл змейки."""
    pg.init()
    snake = Snake()
    apple = Apple(occupied_positions=snake.positions)

    while True:
        clock.tick(SPEED)

        handle_keys(snake)
        snake.update_direction()
        snake.move()

        head_position = snake.get_head_position()
        if apple.position == head_position:
            snake.length += 1
            apple.randomize_position(snake.positions)
        elif head_position in snake.positions[4:]:
            snake.reset()
            if apple.position is None or apple.position in snake.positions:
                apple.randomize_position(snake.positions)
            screen.fill(BOARD_BACKGROUND_COLOR)

        snake.draw()
        apple.draw()
        pg.display.update()


if __name__ == '__main__':
    main()
