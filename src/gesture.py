import math
from enum import Enum, auto
from dataclasses import dataclass


class Gesture(Enum):
    None = auto()
    PINCH_START = auto()
    PINCH_HOLD = auto()
    PINCH_END = auto()
    TRACKING_LOST = auto()


@dataclass
class HandState:
    detected: bool = False
    pinched: bool = False
    armed: bool = False

    ratio: float | None = None
    position: tuple[float, float] | None = None

    event: Gesture = Gesture.NONE


class GestureDetector:
    def __init__(self):
        self.start_threshold = 0.2
        self.end_threshold = 0.3

        self.status = {
            "Left": HandState(),
            "Right": HandState()
        }

        self.hands_distance: float | None = None


    @staticmethod
    def distance(p1, p2, width, height):
        return math.dist(
            (p1.x * width, p1.y * height),
            (p2.x * width, p2.y * height)
        )


    def update_hand(self, side, hand, width, height):
        state = self.status[side]

        if hand is None:
            self.reset_hand(side)
            return

        d = self.distance(
            hand[4], hand[8], width, height
        )

        L = self.distance(
            hand[0], hand[9], width, height
        )

        if L <= 1e-6:
            self.reset_hand(side)
            return

        state.ratio = d / L
        state.position = (
            (hand[4].x + hand[8].x) / 2 * width,
            (hand[4].y + hand[8].y) / 2 * height
        )

        state.event = Gesture.NONE

        if not state.armed:
            if state.ratio >= self.end_threshold:
                state.armed = True
            return

        if not state.pinched:
            if state.ratio <= self.start_threshold:
                state.pinched = True
                state.event = Gesture.PINCH_START
            return

        if state.ratio >= self.end_threshold:
            state.pinched = False
            state.event = Gesture.PINCH_END
            return

        state.event = Gesture.PINCH_HOLD


    def detect(self, hands, width, height):
        for side in self.states:
            self.update_hand(
                side,
                hands.get(side),
                width,
                height
            )

        self.update_hands_distance()

        return self.states


    def update_hands_distance(self):
        left = self.status["Left"]
        right = self.status["Right"]

        if (
            left.pinched
            and right.pinched
            and left.position is not None
            and right.position is not None
        ):
            self.hands_distance = math.dist(
                left.position,
                right.position
            )
        else:
            self.hands_distance = None


    def reset_hand(self, side):
        was_detected = self.status[side].detected

        self.status[side] = HandState()

        if was_detected:
            self.status[side].event = Gesture.TRACKING_LOST


    def result(self):
        self.reset_hand("Left")
        self.reset_hand("Right")

        self.hands_distance = None