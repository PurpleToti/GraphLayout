# Example file showing a basic pygame "game loop"
import enum
from typing import List
import pygame
import math

# pygame setup
pygame.init()
screen = pygame.display.set_mode((1280, 720))
screen_center = pygame.Vector2(1280/2, 720/2)
clock = pygame.time.Clock()
running = True

def circle_points(center, radius, steps, offset: float=0):
    cx, cy = center
    for i in range(steps):
        angle = 2 * math.pi * i / steps + offset
        x = cx + radius * math.cos(angle)
        y = cy + radius * math.sin(angle)
        yield (x, y)

def point_angle(center, point):
    return math.atan2(point[1] - center[1], point[0] - center[0])

def center_angle(a1, a2):
    return (a2 - a1) % (2 * math.pi)

class PlaceSlot:
    color = "#f05050"
    width = 2
    ray = 5

    def __init__(self, position: pygame.Vector2) -> None:
        self.position = position

    def draw(self):
        pygame.draw.circle(screen, PlaceSlot.color, self.position, PlaceSlot.ray, width=PlaceSlot.width)



class PathSlot:
    color = "#50f050"
    width = 2

    def __init__(self, p1: PlaceSlot, p2: PlaceSlot) -> None:
        self.p1 = p1
        self.p2 = p2

    def draw(self):
        pygame.draw.line(screen, PathSlot.color, self.p1.position, self.p2.position, width=PathSlot.width)

class LevelCircle:
    color = "#c0c0c0"
    outer_level_width = 2

    def __init__(self, level, position: pygame.Vector2, ray: float) -> None:
        self.level = level
        self.position = position
        self.ray = ray

    def draw(self):
        if self.level == 0:
            pygame.draw.circle(screen, LevelCircle.color, self.position, 5, width=0)
        else:
            pygame.draw.circle(screen, LevelCircle.color,
                self.position, self.ray, width=LevelCircle.outer_level_width)

class MapBuilder:
    def __init__(self, num_levels: int, max_radius: int) -> None:
        self.num_levels = num_levels
        self.max_radius = max_radius

        self.initLevelCircles()
        self.initPlaces()
        self.initPaths()

    def initLevelCircles(self):
        self.level_circles: List[LevelCircle] = []
        for level in range(self.num_levels):
            self.level_circles.append(
                LevelCircle(level, screen_center,
                    (self.max_radius / self.num_levels) * level),
            )

    def initPlaces(self):
        places_per_level = [1]
        self.places_slot: List[List[PlaceSlot]] = [[PlaceSlot(screen_center)]]
        for level in range(1, self.num_levels):
            previous = places_per_level[level - 1]
            places_per_level.append(previous * 2)
            level_circle = self.level_circles[level]
            self.places_slot.append([])

            offset = 0
            if places_per_level[level-1] > 1:
                p1 = self.places_slot[level - 1][0].position
                p2 = self.places_slot[level - 1][1].position
                a1 = point_angle(self.level_circles[level-1].position, p1)
                a2 = point_angle(self.level_circles[level-1].position, p2)
                offset = a1 + center_angle(a1, a2) / 4

            for position in circle_points(level_circle.position, level_circle.ray, places_per_level[level], offset=offset):
                self.places_slot[level].append(PlaceSlot(pygame.Vector2(position[0], position[1])))

    def initPaths(self):
        self.paths = []

        for i, places_level in enumerate(self.places_slot):
            if (i == len(self.places_slot) - 1):
                continue

            places_below = self.places_slot[i + 1]
            num_places_below = len(places_below)

            for j, place in enumerate(places_level):
                child1_index = (j * 2) % num_places_below
                child2_index = (j * 2 - 1) % num_places_below

                self.paths.append(PathSlot(place, places_below[child2_index]))
                self.paths.append(PathSlot(place, places_below[child1_index]))

    def draw(self):
        for level_circle in self.level_circles:
            pass
            # level_circle.draw()

        for path in self.paths:
            path.draw()

        for level_places in self.places_slot:
            for place in level_places:
                place.draw()

builder = MapBuilder(10, 400)

while running:
    # poll for events
    # pygame.QUIT event means the user clicked X to close your window
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    # fill the screen with a color to wipe away anything from last frame
    screen.fill("#101010")

    # RENDER YOUR GAME HERE
    builder.draw()

    # flip() the display to put your work on screen
    pygame.display.flip()

    clock.tick(60)  # limits FPS to 60

pygame.quit()
