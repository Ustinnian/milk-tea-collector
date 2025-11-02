# -------------------------------------------------------------
# Milk Tea Collector 🧋
# Author: Tongxin Ye
# StudentID = 550400428
# Description: A colorful puzzle game built with Python and Pygame.
#
# External Library:
# - pygame (for GUI rendering, mouse interaction, and animation)
#
# Course Concepts Applied:
# - More Flow Control (Week 8):
#   Used in conditional logic to evaluate game-over and success states
#   (e.g., _evaluate_end_states() with multiple nested conditions).
#
# - File I/O (Week 9):
#   Save/load game progress data via optional progress.txt file (if enabled).
#
# - Testing (Week 10):
#   Internal logic testing through consistent function calls and state checks
#   (e.g., auto evaluation of win/loss conditions after each move).
#
# - Multi Dimensional Lists (Week 12):
#   Representing bottles and color stacks as nested lists, where each bottle
#   is a list of colored liquid layers (e.g., Bottle.stack).
# -------------------------------------------------------------
import pygame
import random
import sys
from typing import List

# Config
WIDTH, HEIGHT = 1000, 700
FPS = 60
NORMAL_BOTTLE_CAPACITY = 10
EMPTY_BOTTLE_CAPACITY = 4
COLORS_COUNT = 5
BOTTLES_COUNT = 12
BAG_COUNT = 3
RNG_SEED = None

# Color palette
COLOR_PALETTE = {
    'R': (232, 93, 99),
    'G': (86, 201, 115),
    'B': (96, 139, 231),
    'Y': (244, 210, 94),
    'P': (184, 108, 255)
}
COLOR_KEYS = list(COLOR_PALETTE.keys())

BG_TOP = (245, 248, 255)
BG_BOTTOM = (210, 225, 255)
UI_BLACK = (30, 30, 30)
UI_LIGHT = (240, 245, 255)
UI_ACCENT = (65, 120, 255)
UNKNOWN_LAYER = (220, 226, 236)
BORDER = (60, 85, 120)

# Geometry
MARGIN = 24
TOP_PANEL_H = 170
BOTTLE_W = 50
BOTTLE_H = 180
BOTTLE_GAP = 28
ROWS = 2

# Game classes
class Bottle:
    def __init__(self, stack: List[str], capacity: int):
        self.stack = stack[:]
        self.capacity = capacity

    def top(self):
        return self.stack[-1] if self.stack else None

    def pop_top(self):
        return self.stack.pop() if self.stack else None

    def push(self, color: str):
        if len(self.stack) < self.capacity:
            self.stack.append(color)

    def empty(self):
        return len(self.stack) == 0

    def full(self):
        return len(self.stack) >= self.capacity

    def __len__(self):
        return len(self.stack)


class Game:
    def __init__(self, level=1):
        self.level = level
        self.pending_packs = []
        self.pending_timer = 0
        self.message_text = None
        self.message_timer = 0

        self.reset_all(new_seed=(RNG_SEED is None))
        self.pending_packs = []
        self.pending_timer = 0
        self.message_text = None
        self.message_timer = 0

        # Countdown Timer
        self.time_limit = 120 if self.level == 2 else None
        self.timer_tick = 0

        # Record time
        self.elapsed_time = 0.0

    def _generate_solvable_level(self):
        total_cells = self.capacity * self.bottles_count
        base_per_color = total_cells // self.colors_count
        base_per_color -= base_per_color % self.capacity

        colors_pool = []
        for color in self.available_colors:
            colors_pool.extend([color] * base_per_color)

        while len(colors_pool) < total_cells:
            colors_pool.append(random.choice(self.available_colors))

        random.shuffle(colors_pool)

        bottles = []
        idx = 0
        for _ in range(self.bottles_count):
            stack = colors_pool[idx:idx + self.capacity]
            bottles.append(Bottle(stack, self.capacity))
            idx += self.capacity

        return bottles

    def reset_all(self, new_seed: bool = False):
        if new_seed and RNG_SEED is None:
            random.seed()
        elif RNG_SEED is not None:
            random.seed(RNG_SEED)

        if self.level == 1:
            self.colors_count = 2
            self.bottles_count = 4
            self.empty_bottles = 2
            self.bag_count = 2
            self.capacity = 4
        else:
            self.colors_count = 5
            self.bottles_count = 12
            self.empty_bottles = 2
            self.bag_count = 3
            self.capacity = 10

        chosen_keys = COLOR_KEYS[:self.colors_count]
        self.available_colors = chosen_keys

        self.bottles: List[Bottle] = []
        # fix capacity = 4
        for _ in range(self.empty_bottles):
            self.bottles.append(Bottle([], EMPTY_BOTTLE_CAPACITY))

        self.bottles.extend(self._generate_solvable_level())
        self.bag_colors = random.sample(self.available_colors, self.bag_count)

        self.game_over = False
        self.win = False
        self.pending_packs.clear()
        self.pending_timer = 0
        self.message_text = None
        self.message_timer = 0

        # Reset countdown
        if self.level == 2:
            self.time_limit = 120
            self.timer_tick = 0
            self.elapsed_time = 0.0
        else:
            self.time_limit = None

    def click_bottle(self, idx: int):
        if self.game_over:
            return
        if idx < 2 or idx >= len(self.bottles):
            return

        source = self.bottles[idx]
        if source.empty():
            return

        color = source.top()
        target = None
        empties = [self.bottles[0], self.bottles[1]]

        for t in empties:
            if not t.full() and t.top() == color:
                target = t
                break

        if target is None:
            for t in empties:
                if not t.full() and t.empty():
                    target = t
                    break

        if target is None:
            return

        target.push(color)
        source.pop_top()

        if target.full() and target.top() in self.bag_colors:
            self.pending_packs.append((target, target.top()))
            self.pending_timer = 30
            return
        
        self._evaluate_end_states()

    def update_pending_packs(self):
        if not self.pending_packs:
            return
        if self.pending_timer > 0:
            self.pending_timer -= 1
            return

        target, color = self.pending_packs.pop(0)
        target.stack.clear()
        self._replace_bag(color)
        self.message_text = f"Packed: {color} water!"
        self.message_timer = 60 

        if self.pending_packs:
            self.pending_timer = 30

        self._evaluate_end_states()

    def draw_message(self, surf, font):
        if self.message_timer > 0 and self.message_text:
            txt = font.render(self.message_text, True, UI_BLACK)
            surf.blit(txt, (WIDTH // 2 - txt.get_width() // 2, 40))
            self.message_timer -= 1

    def _replace_bag(self, matched_color: str):
        try:
            i = self.bag_colors.index(matched_color)
        except ValueError:
            return

        tops = [b.top() for b in self.bottles[2:] if not b.empty()]
        candidates = [c for c in self.available_colors if c in tops and c not in self.bag_colors]
        if not candidates:
            candidates = [c for c in self.available_colors if c not in self.bag_colors]
        if not candidates:
            candidates = self.available_colors[:]
        new_color = random.choice(candidates)
        self.bag_colors[i] = new_color

        for j in [0, 1]:
            e = self.bottles[j]
            if e.full() and e.top() == new_color:
                self.pending_packs.append((e, e.top()))
                self.pending_timer = max(self.pending_timer, 30)
                break

        self._evaluate_end_states()

    def _evaluate_end_states(self):
        normals = self.bottles[2:]
        empties = [self.bottles[0], self.bottles[1]]
        if all(b.empty() for b in normals):
            self.game_over = True
            self.win = True
            return
        top_colors = {b.top() for b in normals if not b.empty()}
        if any(e.empty() for e in empties):
            return
        e_colors = [e.top() for e in empties]
        e_in_bag = [c in self.bag_colors for c in e_colors]

        # Immediate failure: If both empty bottles have colors, and neither color is on the bag list
        if all((not in_bag) and (not e.empty()) for e, in_bag in zip(empties, e_in_bag)):
            self.game_over = True
            self.win = False
            return

        if any((c in self.bag_colors) and (c in top_colors) for c in e_colors):
            return

        e_colors = [e.top() for e in empties]
        bag_idx = None
        non_idx = None
        for i, c in enumerate(e_colors):
            if c in self.bag_colors:
                bag_idx = i
            else:
                non_idx = i

        if bag_idx is not None and non_idx is not None:
            bag_c = e_colors[bag_idx]
            non_c = e_colors[non_idx]
            non_bottle = empties[non_idx]

            bag_on_top = (bag_c in top_colors)
            non_on_top = (non_c in top_colors)
            non_full   = non_bottle.full()

            if not bag_on_top and non_on_top and (not non_full):
                return

        for e in empties:
            c = e.top()
            if (c in self.bag_colors) and (c not in top_colors) and (not e.full()):
                self.game_over = True
                self.win = False
                return

        for e in empties:
            c = e.top()
            if (c not in self.bag_colors) and (not e.full()):
                return
        if any((not in_bag) and e.full() for e, in_bag in zip(empties, e_in_bag)):
            for (e, c, in_bag) in zip(empties, e_colors, e_in_bag):
                if in_bag and (c in top_colors):
                    return
            self.game_over = True
            self.win = False
            return
  
        current_colors = {c for b in normals for c in b.stack}
        old_bags = self.bag_colors[:]
        self.bag_colors = [c for c in self.bag_colors if c in current_colors]

        if len(self.bag_colors) < len(old_bags):
            self.message_text = "Some colors packed! Bags reduced!"
            self.message_timer = 60

        if not self.bag_colors and any(not b.empty() for b in normals):
            remaining_colors = list(current_colors)
            if remaining_colors:
                self.bag_colors.append(random.choice(remaining_colors))

    # File I/O: Save player progress
    def save_progress(self, progress):
        try:
            with open("progress.txt", "w", encoding="utf-8") as f:
                f.write(f"Level: {self.level}\n")
                f.write(f"Progress: {progress * 100:.1f}%\n")
        except Exception as e:
            print(f"[Warning] Failed to save progress: {e}")

    def compute_progress(self):
        normals = self.bottles[self.empty_bottles:]
        remaining = sum(len(b.stack) for b in normals)
        total = self.capacity * self.bottles_count
        if total == 0:
            return 0.0
        progress = 1.0 - (remaining / total)
        progress = max(0.0, min(progress, 1.0))
        self.save_progress(progress)
        return progress

    # Count time logic
    def update_timer(self):
        if self.level != 2 or self.game_over:
            return
        self.timer_tick += 1
        self.elapsed_time += 1 / 60

        if self.timer_tick >= 60:
            self.timer_tick = 0
            if self.time_limit is not None:
                self.time_limit -= 1

                # Fail! Time's Up
                if self.time_limit <= 0:
                    self.game_over = True
                    self.win = False
                    self.message_text = "Time's up!"
                    self.message_timer = 90

# Rendering helpers
def draw_vertical_gradient(surf, top_color, bottom_color):
    h = surf.get_height()
    for y in range(h):
        t = y / max(1, h - 1)
        col = (
            int(top_color[0] * (1 - t) + bottom_color[0] * t),
            int(top_color[1] * (1 - t) + bottom_color[1] * t),
            int(top_color[2] * (1 - t) + bottom_color[2] * t),
        )
        pygame.draw.line(surf, col, (0, y), (surf.get_width(), y))

def layout_bottles_rects(game) -> List[pygame.Rect]:
    rects: List[pygame.Rect] = []
    row_gap = 44
    y_row1 = TOP_PANEL_H + 24
    y_row2 = y_row1 + BOTTLE_H + row_gap
    cols = (game.bottles_count + ROWS - 1) // ROWS
    total_w = cols * BOTTLE_W + (cols - 1) * BOTTLE_GAP
    start_x = WIDTH - total_w - 110

    for r in range(ROWS):
        for c in range(cols):
            k = r * cols + c
            if k >= game.bottles_count:
                break
            x = start_x + c * (BOTTLE_W + BOTTLE_GAP)
            y = y_row1 if r == 0 else y_row2
            rects.append(pygame.Rect(x, y, BOTTLE_W, BOTTLE_H))

    mid_center_y = (y_row1 + BOTTLE_H / 2 + y_row2 + BOTTLE_H / 2) / 2
    empty_top = int(mid_center_y - BOTTLE_H / 2)
    left_x = 80
    gap_x = 16

    for i in range(game.empty_bottles):
        rects.insert(i, pygame.Rect(left_x + i * (BOTTLE_W + gap_x), empty_top, BOTTLE_W, BOTTLE_H))

    return rects

def draw_bottle(surf, rect, b: Bottle, show_all=False):
    pygame.draw.rect(surf, BORDER, rect, 3, border_radius=8)
    layer_h = rect.height / b.capacity
    if show_all:
        for i in range(b.capacity):
            ly = rect.bottom - (i + 1) * layer_h + 2
            lr = pygame.Rect(rect.x + 5, ly, rect.width - 10, layer_h - 4)
            if i < len(b.stack):
                color = COLOR_PALETTE[b.stack[i]]
                pygame.draw.rect(surf, color, lr, border_radius=4)
            else:
                pygame.draw.rect(surf, UNKNOWN_LAYER, lr, border_radius=4)
        pygame.draw.rect(surf, UI_ACCENT, rect, 3, border_radius=8)
    else:
        for i in range(b.capacity):
            ly = rect.bottom - (i + 1) * layer_h + 2
            lr = pygame.Rect(rect.x + 5, ly, rect.width - 10, layer_h - 4)
            pygame.draw.rect(surf, UNKNOWN_LAYER, lr, border_radius=4)
        if len(b) > 0:
            color = COLOR_PALETTE[b.top()]
            ly = rect.bottom - (len(b)) * layer_h + 2
            lr = pygame.Rect(rect.x + 5, ly, rect.width - 10, layer_h - 4)
            pygame.draw.rect(surf, color, lr, border_radius=4)

def draw_bags_panel(surf, game: Game, font, small_font):
    panel = pygame.Rect(MARGIN, MARGIN, WIDTH - 2 * MARGIN, TOP_PANEL_H - 2 * MARGIN)
    pygame.draw.rect(surf, UI_LIGHT, panel, border_radius=12)
    pygame.draw.rect(surf, UI_ACCENT, panel, 2, border_radius=12)
    title = font.render("milk tea bags", True, UI_BLACK)
    surf.blit(title, (panel.x + 16, panel.y + 8))
    bag_w, bag_h = 90, 90
    bag_y = panel.y + 20
    for i, color_key in enumerate(game.bag_colors):
        bag_rect = pygame.Rect(panel.x + 220 + i * 210, bag_y, bag_w, bag_h)
        base_color = COLOR_PALETTE[color_key]

        shadow_rect = bag_rect.move(4, 4)
        shadow_color = (50, 50, 70, 80)
        shadow = pygame.Surface((bag_rect.width, bag_rect.height), pygame.SRCALPHA)
        pygame.draw.rect(shadow, shadow_color, shadow.get_rect(), border_radius=18)
        surf.blit(shadow, shadow_rect)

        bag_surface = pygame.Surface((bag_rect.width, bag_rect.height), pygame.SRCALPHA)
        for y in range(bag_rect.height):
            t = y / bag_rect.height
            grad_color = (
                int(base_color[0] * (0.8 + 0.2 * (1 - t))),
                int(base_color[1] * (0.8 + 0.2 * (1 - t))),
                int(base_color[2] * (0.8 + 0.2 * (1 - t))),
                180
            )
            pygame.draw.line(bag_surface, grad_color, (0, y), (bag_rect.width, y))
        surf.blit(bag_surface, bag_rect)

        pygame.draw.rect(surf, (255, 255, 255, 100), bag_rect, width=3, border_radius=18)
        handle_rect = pygame.Rect(bag_rect.centerx - 15, bag_rect.top - 10, 30, 10)
        pygame.draw.rect(surf, (230, 230, 255, 180), handle_rect, border_radius=5)
        pygame.draw.rect(surf, (150, 170, 220, 120), handle_rect, 1, border_radius=5)
        label = small_font.render(f"{color_key}", True, UI_BLACK)
        surf.blit(label, (bag_rect.centerx - label.get_width() // 2, bag_rect.bottom + 6))

    progress = game.compute_progress()
    bar_w, bar_h = 200, 20
    bar_x = WIDTH - bar_w - 40
    bar_y = panel.y + 30

    pygame.draw.rect(surf, (230, 230, 240), (bar_x, bar_y, bar_w, bar_h), border_radius=8)
    pygame.draw.rect(surf, (100, 180, 255), (bar_x, bar_y, int(bar_w * progress), bar_h), border_radius=8)
    pct_text = small_font.render(f"{int(progress * 100)}%", True, UI_BLACK)
    surf.blit(pct_text, (bar_x + bar_w//2 - pct_text.get_width()//2, bar_y - 24))

    # Show Timer
    if game.level == 2 and game.time_limit is not None:
        mins = game.time_limit // 60
        secs = game.time_limit % 60
        time_str = f"{mins:02}:{secs:02}"
        timer_text = small_font.render(f"{time_str}", True, (200, 50, 60) if game.time_limit <= 30 else UI_BLACK)
        surf.blit(timer_text, (bar_x + bar_w//2 - timer_text.get_width()//2, bar_y + 28))

def draw_buttons(surf, small_font):
    btn_w, btn_h = 160, 40
    restart = pygame.Rect(WIDTH - MARGIN - btn_w, HEIGHT - MARGIN - btn_h, btn_w, btn_h)
    newgame = pygame.Rect(WIDTH - MARGIN - 2*btn_w - 12, HEIGHT - MARGIN - btn_h, btn_w, btn_h)
    for r, label in [(newgame, "New Game"), (restart, "Restart")]:
        pygame.draw.rect(surf, UI_LIGHT, r, border_radius=12)
        pygame.draw.rect(surf, UI_ACCENT, r, 2, border_radius=12)
        txt = small_font.render(label, True, UI_BLACK)
        surf.blit(txt, (r.centerx - txt.get_width()//2, r.centery - txt.get_height()//2))
    return newgame, restart

def draw_overlay_message(surf, bigfont, small_font, msg, sub, win):
    overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 120))
    surf.blit(overlay, (0, 0))
    box = pygame.Rect(0, 0, 640, 240)
    box.center = (WIDTH//2, HEIGHT//2)
    pygame.draw.rect(surf, UI_LIGHT, box, border_radius=16)
    pygame.draw.rect(surf, UI_ACCENT if win else (200, 50, 60), box, 3, border_radius=16)
    t1 = bigfont.render(msg, True, UI_BLACK)
    t2 = small_font.render(sub, True, UI_BLACK)
    surf.blit(t1, (box.centerx - t1.get_width()//2, box.y + 64))
    surf.blit(t2, (box.centerx - t2.get_width()//2, box.y + 128))

def show_start_screen(screen, font, bigfont):
    clock = pygame.time.Clock()
    running = True
    button_rect = pygame.Rect(WIDTH//2 - 120, HEIGHT//2 + 60, 240, 60)

    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if button_rect.collidepoint(event.pos):
                    running = False

        for y in range(HEIGHT):
            t = y / HEIGHT
            col = (
                int(255 * (1 - t) + 220 * t),
                int(240 * (1 - t) + 210 * t),
                int(255 * (1 - t) + 240 * t),
            )
            pygame.draw.line(screen, col, (0, y), (WIDTH, y))

        for r in range(300, 20, -10):
            alpha = max(0, 60 - r//6)
            circle_surface = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            pygame.draw.circle(circle_surface, (255, 255, 255, alpha),
                               (WIDTH//2, HEIGHT//2 - 80), r)
            screen.blit(circle_surface, (0, 0))

        title = bigfont.render("Milk Tea Collector", True, (60, 60, 100))
        screen.blit(title, (WIDTH//2 - title.get_width()//2, HEIGHT//2 - 100))
        sub = font.render("Click to start your milk tea adventure", True, (80, 80, 120))
        screen.blit(sub, (WIDTH//2 - sub.get_width()//2, HEIGHT//2 - 40))
        pygame.draw.rect(screen, (240, 245, 255), button_rect, border_radius=20)
        pygame.draw.rect(screen, (100, 150, 255), button_rect, 3, border_radius=20)
        btn_text = font.render("Start Game", True, (30, 30, 60))
        screen.blit(btn_text, (button_rect.centerx - btn_text.get_width()//2,
                               button_rect.centery - btn_text.get_height()//2))
        pygame.display.flip()
        clock.tick(60)

def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    show_start_screen(screen, pygame.font.SysFont("arial", 28), pygame.font.SysFont("arial", 64))

    pygame.display.set_caption("water puzzle")
    clock = pygame.time.Clock()

    font = pygame.font.SysFont("arial", 28)
    small_font = pygame.font.SysFont("arial", 20)
    bigfont = pygame.font.SysFont("arial", 42)

    level = 1
    game = Game(level)
    bottle_rects = layout_bottles_rects(game)

    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                mx, my = event.pos
                newgame_rect, restart_rect = draw_buttons(screen, small_font)

                if newgame_rect.collidepoint(mx, my):
                    level = 1
                    game = Game(level)
                    game.reset_all(new_seed=True)
                    bottle_rects = layout_bottles_rects(game)
                elif restart_rect.collidepoint(mx, my):
                    game = Game(level)
                    game.reset_all(new_seed=False)
                    bottle_rects = layout_bottles_rects(game)
                else:
                    for i in range(len(game.bottles)):
                        if i < len(bottle_rects) and bottle_rects[i].collidepoint(mx, my):
                            if i >= game.empty_bottles:
                                game.click_bottle(i)
                            break

        game.update_pending_packs()
        game.update_timer()
        game.draw_message(screen, small_font)

        draw_vertical_gradient(screen, BG_TOP, BG_BOTTOM)
        draw_bags_panel(screen, game, font, small_font)

        for i in range(len(game.bottles)):
            r = bottle_rects[i]
            show_all = (i < game.empty_bottles)
            draw_bottle(screen, r, game.bottles[i], show_all=show_all)

        game.draw_message(screen, small_font)
        newgame_rect, restart_rect = draw_buttons(screen, small_font)

        if game.game_over:
            if game.win:
                if game.level == 1:
                    msg = "Level 1 Complete!"
                    sub = "Prepareing enter Level 2..."
                else:
                    msg = "You're WIN!"
                    sub = "Congratulations on completing all levels!"

                    if hasattr(game, "elapsed_time") and game.level == 2:
                        mins = int(game.elapsed_time // 60)
                        secs = int(game.elapsed_time % 60)
                        sub += f" Time：{mins}min{secs}sec"

            elif game.message_text == "Time's up!":
                msg = "Time's up!"
                sub = "Time has run out. Challenge failed."
            else:
                msg = "Fail!"
                sub = "Unable to continue or incorrect color applied. Please start over."

            draw_overlay_message(screen, bigfont, small_font, msg, sub, game.win)

            if game.win and game.level == 1:
                pygame.display.flip()
                pygame.time.wait(1500)
                level = 2
                game = Game(level)
                bottle_rects = layout_bottles_rects(game)

        pygame.display.flip()
        clock.tick(FPS)

    pygame.quit()
    sys.exit()

# Simple Logic Tests
def run_tests():
    e = Bottle([], 4)
    assert e.capacity == 4, "❌ Empty bottle capacity must be 4"

    # Test: The capacity of a standard bottle should be greater than that of an empty bottle.
    g = Game(2)
    assert g.capacity > EMPTY_BOTTLE_CAPACITY, "❌ Normal bottle capacity must be larger"

    # Test: The number of generated colors does not exceed the set limit.
    for b in g.bottles[g.empty_bottles:]:
        for c in b.stack:
            assert c in g.available_colors, f"❌ Invalid color found: {c}"

    print("✅ All basic tests passed.")
run_tests()

if __name__ == "__main__":
    main()