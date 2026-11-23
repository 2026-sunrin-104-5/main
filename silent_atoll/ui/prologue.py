# Copyright (c) 2026 Junsung Lee (GitHub: aodjo). All Rights Reserved.
# SPDX-License-Identifier: LicenseRef-Junsung-Lee-Proprietary
# Prior written authorization is required for use, copying, modification,
# distribution, sublicensing, or reuse, including academic submissions.
# Subject to applicable law. See LICENSE and COPYRIGHT.md.

"""Animate the opening flight, direct collection, parachute, and island landing."""

import math

import pygame

from ..engine.prologue import DURATIONS, EXIT, PICKUP_RADIUS
from ..errors import DataError
from .drawing import GOLD, INK, LIGHT, RUST, SIZE

# Distinct supply colors keep the airplane's collectibles easy to recognize.
SUPPLY_COLORS = {
    "water": (72, 151, 186),
    "food": (189, 139, 70),
    "medkit": (177, 77, 67),
    "flashlight": (224, 185, 84),
    "radio": (123, 139, 117),
    "scrap": (135, 143, 153),
}


class PrologueView:
    """Render original in-game cutscenes and route manual collection input."""

    def __init__(self, app):
        """Initialize the view without modifying saved flight progress.

        Args:
            app (GameApp): App with the engine and shared logical canvas.
        """
        self.app = app
        self.notice = "손전등은 섬 탐사에 필요합니다. 가져갈 물자를 직접 고르세요."
        self.save_elapsed = 0
        self.held_scancodes = set()

    @property
    def progress(self):
        """Read a detached flight snapshot, or None after landing."""
        return self.app.engine.state.get("prologue")

    def persist(self):
        """Write resumable flight progress with the same atomic save slot."""
        self.app.gameplay.persist()

    def complete_transition(self):
        """Switch to camp only when the engine has actually finished landing."""
        if self.progress is None:
            self.app.gameplay.reset()
            self.app.gameplay.notice = (
                "착륙했습니다. 기내에서 가져온 물자로 생존을 시작하세요."
            )
            self.app.open("camp", "g:tab:camp")

    def dispatch(self, action):
        """Handle explicit scene skips, nearby pickup, exit, and backpack dropping.

        Args:
            action (str): Prologue action after the namespace prefix.
        """
        if self.progress is None:
            return
        try:
            if action == "next":
                if self.progress["stage"] not in ("intro", "landing"):
                    return
                self.app.engine.prologue.advance()
            elif action == "interact":
                if self.progress["stage"] != "collect":
                    return
                if math.dist(self.progress["player"], EXIT) <= PICKUP_RADIUS:
                    self.app.engine.prologue.jump()
                else:
                    crate = self.app.engine.prologue.nearby()
                    count = self.app.engine.prologue.pickup()
                    self.notice = f"{self.app.content.items[crate['item_id']]['name']} {count}개를 가방에 넣었습니다."
            elif action.startswith("drop:"):
                self.app.engine.prologue.drop(action.split(":", 1)[1])
                self.notice = (
                    "물자를 원래 위치에 내려놓았습니다. 다른 물자를 가져갈 수 있습니다."
                )
            else:
                return
        except DataError as error:
            self.notice = str(error)
            return
        self.complete_transition()
        self.persist()

    def update(self, seconds):
        """Move with held keys, animate scenes, and checkpoint once per second.

        Args:
            seconds (float): Real active frame duration, capped after pauses.
        """
        if self.progress is None:
            return
        keys = pygame.key.get_pressed()
        held = self.held_scancodes
        direction = (
            int(keys[pygame.K_d] or keys[pygame.K_RIGHT] or pygame.KSCAN_D in held)
            - int(keys[pygame.K_a] or keys[pygame.K_LEFT] or pygame.KSCAN_A in held),
            int(keys[pygame.K_s] or keys[pygame.K_DOWN] or pygame.KSCAN_S in held)
            - int(keys[pygame.K_w] or keys[pygame.K_UP] or pygame.KSCAN_W in held),
        )
        previous = self.progress["stage"]
        self.app.engine.prologue.tick(min(seconds, 0.1), direction)
        self.save_elapsed += seconds
        needs_save = (
            self.progress is None
            or previous != self.progress["stage"]
            or self.save_elapsed >= 1
        )
        self.complete_transition()
        if needs_save:
            self.persist()
            self.save_elapsed = 0

    def draw(self):
        """Draw the current stage with its own scene and real backpack inventory."""
        progress = self.progress
        if progress is None:
            return
        if progress["stage"] == "collect":
            self.draw_collection(progress)
        elif progress["stage"] == "landing":
            self.draw_landing(progress)
        else:
            self.draw_flight(progress)

    def draw_flight(self, progress):
        """Animate a storm flight or a manually steered parachute over the island.

        Args:
            progress (dict): Current validated stage, timer, and player position.
        """
        ui = self.app.ui
        elapsed = DURATIONS[progress["stage"]] - progress["remaining"]
        parachute = progress["stage"] == "parachute"
        for y in range(SIZE[1]):
            ratio = y / SIZE[1]
            pygame.draw.line(
                ui.canvas,
                (int(20 + ratio * 26), int(37 + ratio * 45), int(57 + ratio * 40)),
                (0, y),
                (SIZE[0], y),
            )
        for index in range(10):
            x = (
                int((index * 263 - elapsed * (90 if not parachute else 25)) % 2200)
                - 160
            )
            y = 180 + index % 3 * 95
            pygame.draw.ellipse(ui.canvas, (72, 89, 105), (x, y, 280, 45))
        pygame.draw.rect(ui.canvas, (26, 66, 79), (0, 560, 1832, 298))
        for index in range(18):
            x = (index * 141 + int(elapsed * 35)) % 1900
            y = 595 + index % 5 * 39
            pygame.draw.line(ui.canvas, (74, 115, 121), (x, y), (x + 74, y), 2)
        if parachute:
            pygame.draw.ellipse(ui.canvas, (75, 108, 82), (270, 605, 1290, 270))
            pygame.draw.ellipse(ui.canvas, (182, 166, 119), (240, 710, 1370, 180))
            x = int(progress["player"][0])
            y = int(250 + elapsed * 30)
            canopy = pygame.Rect(x - 120, y - 130, 240, 150)
            pygame.draw.arc(ui.canvas, GOLD, canopy, 0, math.pi, 18)
            for offset in (-118, -60, 0, 60, 118):
                pygame.draw.line(ui.canvas, LIGHT, (x + offset, y - 55), (x, y + 50), 2)
            self.draw_person(x, y + 50)
            heading, caption = (
                "바람을 따라, 섬으로",
                "A / D 또는 ← / → 로 낙하산을 조종하세요. 물자는 가방 안에 있습니다.",
            )
        else:
            x, y = 870 + int(elapsed * 16), 360 + int(math.sin(elapsed * 4) * 8)
            points = [
                (x - 320, y),
                (x + 260, y - 38),
                (x + 355, y),
                (x + 260, y + 38),
                (x - 320, y + 25),
            ]
            pygame.draw.polygon(ui.canvas, (216, 212, 193), points)
            pygame.draw.polygon(
                ui.canvas,
                (141, 158, 158),
                [(x - 80, y), (x - 170, y - 150), (x - 15, y - 130), (x + 90, y)],
            )
            pygame.draw.polygon(
                ui.canvas,
                (111, 133, 139),
                [(x - 70, y + 10), (x + 110, y + 155), (x + 240, y + 135), (x + 40, y)],
            )
            pygame.draw.polygon(
                ui.canvas,
                RUST,
                [(x - 300, y), (x - 340, y - 105), (x - 255, y - 85), (x - 210, y)],
            )
            for index in range(9):
                pygame.draw.circle(
                    ui.canvas, (48, 74, 87), (x - 170 + index * 44, y - 3), 8
                )
            for index in range(5):
                pygame.draw.circle(
                    ui.canvas,
                    (75, 75, 77),
                    (x - 350 - index * 40, y + index * 8),
                    23 + index * 6,
                )
            heading, caption = (
                "엔진이 멈췄다.",
                "기체가 빠르게 고도를 잃고 있습니다. 필요한 물자를 챙기고 탈출해야 합니다.",
            )
        pygame.draw.rect(ui.canvas, (9, 18, 24), (0, 0, 1832, 96))
        pygame.draw.rect(ui.canvas, (9, 18, 24), (0, 667, 1832, 191))
        ui.text("SILENT ATOLL  /  PROLOGUE", (80, 38), 25, GOLD, bold=True)
        ui.text(heading, (110, 693), 42, LIGHT, bold=True)
        ui.text(caption, (110, 758), 25, (192, 202, 199))
        if not parachute:
            ui.button("p:next", "물자 챙기러 가기 →", (1350, 715, 360, 60))
        ui.text("Esc · 저장 후 메인", (1480, 43), 21, (192, 202, 199))

    def draw_person(self, x, y, color=GOLD):
        """Draw the player's readable silhouette at the given logical position.

        Args:
            x (int): Center horizontal coordinate.
            y (int): Center vertical coordinate.
            color (tuple): Clothing color used to distinguish the four survivors.
        """
        canvas = self.app.ui.canvas
        pygame.draw.ellipse(canvas, (30, 41, 44), (x - 24, y + 16, 48, 18))
        pygame.draw.line(canvas, (31, 50, 54), (x - 8, y + 5), (x - 12, y + 25), 8)
        pygame.draw.line(canvas, (31, 50, 54), (x + 8, y + 5), (x + 12, y + 25), 8)
        pygame.draw.rect(canvas, color, (x - 19, y - 16, 38, 36), border_radius=9)
        pygame.draw.rect(
            canvas, (113, 86, 57), (x - 13, y - 8, 26, 22), border_radius=4
        )
        pygame.draw.circle(canvas, (222, 187, 145), (x, y - 24), 15)

    def draw_collection(self, progress):
        """Render the traversable airplane and every remaining real supply crate.

        Args:
            progress (dict): Live movement, countdown, and collection records.
        """
        ui = self.app.ui
        ui.canvas.fill((24, 37, 46))
        ui.text("충돌까지 남은 시간", (1370, 43), 24, LIGHT)
        ui.text(
            f"{math.ceil(progress['remaining']):02d}",
            (1640, 30),
            65,
            GOLD if progress["remaining"] > 10 else (236, 111, 78),
            bold=True,
        )
        ui.text("필요한 것만, 손에 닿는 만큼.", (95, 43), 43, LIGHT, bold=True)
        ui.text(
            "WASD / 방향키 이동 · E / Space 줍기 / 탈출 · 가방은 8개까지 · Esc 저장 후 메인",
            (98, 111),
            24,
            (187, 203, 203),
        )
        pygame.draw.rect(
            ui.canvas, (171, 183, 178), (80, 199, 1672, 462), border_radius=70
        )
        pygame.draw.rect(
            ui.canvas, (87, 102, 108), (105, 225, 1622, 411), border_radius=45
        )
        pygame.draw.rect(ui.canvas, (117, 129, 130), (130, 398, 1570, 78))
        for x in range(200, 1650, 150):
            for y in (210, 630):
                pygame.draw.rect(
                    ui.canvas, (111, 177, 195), (x, y, 64, 19), border_radius=8
                )
        pygame.draw.rect(
            ui.canvas, (65, 123, 96), (1600, 382, 91, 108), border_radius=9
        )
        ui.text("EXIT", (1645, 437), 25, LIGHT, bold=True, center=True)
        nearby = self.app.engine.prologue.nearby()
        for crate in self.app.content.config["prologue_rules"]["crates"]:
            left = crate["quantity"] - progress["collected"].get(crate["id"], 0)
            if not left:
                continue
            x, y = crate["position"]
            focused = nearby is not None and nearby["id"] == crate["id"]
            pygame.draw.rect(
                ui.canvas,
                GOLD if focused else (40, 55, 61),
                (x - 55, y - 47, 110, 94),
                3,
                border_radius=8,
            )
            pygame.draw.rect(
                ui.canvas,
                SUPPLY_COLORS[crate["item_id"]],
                (x - 27, y - 28, 54, 45),
                border_radius=6,
            )
            ui.text(str(left), (x, y - 7), 27, INK, bold=True, center=True)
            ui.text(
                self.app.content.items[crate["item_id"]]["name"],
                (x, y + 32),
                19,
                LIGHT,
                center=True,
            )
        self.draw_person(round(progress["player"][0]), round(progress["player"][1]))
        at_exit = math.dist(progress["player"], EXIT) <= PICKUP_RADIUS
        ui.button(
            "p:interact",
            "E · 낙하산으로 탈출" if at_exit else "E · 가까운 물자 줍기",
            (1320, 143, 410, 46),
            enabled=at_exit or nearby is not None,
        )
        inventory = self.app.engine.state["inventory"]
        capacity = self.app.content.config["prologue_rules"]["capacity"]
        ui.text(
            f"가방 {sum(inventory.values())} / {capacity}",
            (95, 680),
            28,
            GOLD,
            bold=True,
        )
        ui.text(self.notice, (340, 686), 22, LIGHT)
        for index, (item_id, item) in enumerate(self.app.content.items.items()):
            x = 100 + index * 280
            count = inventory.get(item_id, 0)
            ui.text(f"{item['name']}  {count}", (x, 730), 25, LIGHT)
            ui.button(
                "p:drop:" + item_id,
                "1개 내려놓기",
                (x, 773, 240, 43),
                enabled=count > 0,
                secondary=True,
            )

    def draw_landing(self, progress):
        """Fade the island artwork in before handing the real inventory to camp.

        Args:
            progress (dict): Landing countdown.
        """
        ui = self.app.ui
        elapsed = DURATIONS["landing"] - progress["remaining"]
        for y in range(400):
            ratio = y / 400
            pygame.draw.line(
                ui.canvas,
                (int(105 + ratio * 105), int(139 + ratio * 44), int(148 - ratio * 20)),
                (0, y),
                (1832, y),
            )
        pygame.draw.circle(ui.canvas, (244, 207, 131), (1370, 265), 66)
        pygame.draw.rect(ui.canvas, (54, 109, 124), (0, 380, 1832, 150))
        pygame.draw.polygon(
            ui.canvas,
            (212, 192, 144),
            [(0, 502), (420, 470), (1000, 530), (1832, 465), (1832, 858), (0, 858)],
        )
        for index in range(12):
            x = index * 180 + int(math.sin(elapsed + index) * 18)
            y = 480 + int(math.sin(index) * 20)
            pygame.draw.arc(ui.canvas, (185, 211, 200), (x, y, 210, 22), 0, math.pi, 3)
        for x in (210, 1640):
            pygame.draw.line(ui.canvas, (51, 72, 57), (x, 610), (x + 35, 320), 24)
            for dx, dy in ((-150, -60), (-160, 10), (150, -50), (160, 25), (15, -110)):
                pygame.draw.line(
                    ui.canvas, (54, 89, 62), (x + 35, 320), (x + 35 + dx, 320 + dy), 14
                )
        pygame.draw.polygon(
            ui.canvas,
            GOLD,
            [(330, 575), (420, 535), (510, 580), (460, 596), (360, 592)],
        )
        for index, color in enumerate(
            ((170, 132, 77), (103, 148, 151), (184, 162, 114), (159, 112, 92))
        ):
            x = 660 + index * 180
            y = 560 - int(min(elapsed, 3) * 17) + int(math.sin(elapsed * 5 + index) * 2)
            for step in range(4):
                pygame.draw.ellipse(
                    ui.canvas,
                    (166, 148, 112),
                    (x - 12 + (step % 2) * 14, y + 30 + step * 16, 7, 13),
                )
            self.draw_person(x, y, color)
        shade = pygame.Surface(SIZE, pygame.SRCALPHA)
        shade.fill((8, 18, 24, int(120 - min(1, elapsed / 3) * 120)))
        ui.canvas.blit(shade, (0, 0))
        pygame.draw.rect(ui.canvas, (9, 18, 24), (0, 0, 1832, 96))
        pygame.draw.rect(ui.canvas, (9, 18, 24), (0, 667, 1832, 191))
        ui.text("DAY 01  /  도착", (95, 35), 29, GOLD, bold=True)
        ui.text("모래 위에, 네 개의 발자국.", (110, 694), 43, LIGHT, bold=True)
        ui.text(
            "네 사람은 해변에서 다시 만났습니다. 가방 안의 물자가 당분간의 전부입니다.",
            (110, 758),
            25,
            (192, 202, 199),
        )
        ui.button("p:next", "야영지로 이동 →", (1350, 715, 360, 60))
