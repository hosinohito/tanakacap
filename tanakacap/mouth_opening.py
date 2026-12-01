"""Bounded neutral calibration and closure hysteresis for geometric lip opening."""
from collections import deque
import math


class MouthOpening:
    # Ratios are inner-lip gap / outer mouth width, independent of image scale.
    # A stable wide-open startup is not a valid neutral sample.
    MAX_NEUTRAL = .055
    CLOSE_MARGIN = .008
    OPEN_MARGIN = .018

    def __init__(self):
        self.neutral = None
        self.samples = deque()
        self.closed = False
        self.pending = None
        self.pending_since = None
        self.last_time = None

    def missing(self):
        # Keep learned anatomy, discard unfinished calibration/transitions.
        self.samples.clear()
        self.closed = False
        self.pending = self.pending_since = self.last_time = None

    def update(self, ratio, now):
        if not math.isfinite(ratio) or ratio < 0 or not math.isfinite(now):
            self.missing()
            return None, False
        if self.last_time is not None and (now < self.last_time or now-self.last_time > .2):
            self.missing()
        self.last_time = now
        if self.neutral is None:
            if ratio <= self.MAX_NEUTRAL:
                self.samples.append((now, ratio))
                while self.samples and now-self.samples[0][0] > 1.0:
                    self.samples.popleft()
                # Both time and observation support: fast inference cannot
                # establish a new neutral from a momentary speech closure.
                if len(self.samples) >= 10 and now-self.samples[0][0] >= .3:
                    values = sorted(v for _, v in self.samples)
                    if values[-1]-values[0] <= .012:
                        self.neutral = (values[(len(values)-1)//2]+values[len(values)//2])/2
                        self.closed = True
                    else:
                        self.samples.popleft()
            else:
                self.samples.clear()
        # Freeze a supported neutral; do not learn upward while speaking.
        # Until it is known, use the existing geometric baseline with the same
        # hysteresis. Do not leave tiny inferred gaps amplified during startup.
        excess = ratio-(.035 if self.neutral is None else self.neutral)
        desired = False if excess >= self.OPEN_MARGIN else True if excess <= self.CLOSE_MARGIN else None
        if desired is None or desired == self.closed:
            self.pending = self.pending_since = None
        else:
            if self.pending != desired:
                self.pending, self.pending_since = desired, now
            elif now-self.pending_since >= .03:
                self.closed = desired
                self.pending = self.pending_since = None
        if self.closed:
            return 0., True
        return min(1., max(0., 3.5*(excess-self.CLOSE_MARGIN)/.45)), False
