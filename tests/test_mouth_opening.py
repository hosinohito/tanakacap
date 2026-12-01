import numpy as np
import pytest

from tanakacap.mouth_opening import MouthOpening
from tanakacap.motion_gate import DirectionGate
from tanakacap.retarget import FaceFilter, packet_from_landmarks
from test_mouth_width import face_points


def calibrate(fps=30):
    model = MouthOpening()
    for i in range(fps+1):
        value, closed = model.update(.045, i/fps)
    assert model.neutral == pytest.approx(.045)
    assert value == 0 and closed
    return model


@pytest.mark.parametrize('fps', [15, 30, 60, 120])
def test_neutral_needs_time_support_and_transitions_use_elapsed_time(fps):
    model = MouthOpening()
    for i in range(int(.3*fps)):
        model.update(.045, i/fps)
        assert model.neutral is None
    model = calibrate(fps)
    assert model.update(.075, 1.1)[1]
    switched = None
    for i in range(1, fps):
        value, closed = model.update(.075, 1.1+i/fps)
        if not closed:
            switched = i/fps
            break
    assert .03 <= switched <= .03+1/fps+1e-8
    assert .1 < value < .25  # A small opening survives, not only broad vowels.
    model.update(.045, 1.3)
    assert model.update(.045, 1.3+.03+1/fps) == (0., True)


def test_open_startup_and_variable_speech_are_not_neutral():
    model = MouthOpening()
    for i in range(120):
        value, closed = model.update(.14, i/30)
        assert value > .7 and not closed and model.neutral is None
    for i in range(120, 180):
        model.update(.02 if i % 2 else .05, i/30)
    assert model.neutral is None
    for i in range(180, 211):
        value, closed = model.update(.045, i/30)
    assert model.neutral == pytest.approx(.045) and closed


def test_uncalibrated_small_opening_is_not_forced_to_neutral():
    model = MouthOpening()
    for i in range(30):
        value, closed = model.update(.075, i/30)
        assert value > .2 and not closed and model.neutral is None
    # Fixed fallback applies closure hysteresis even before calibration exists.
    for i in range(30, 34):
        value, closed = model.update(.04, i/30)
    assert value == 0 and closed and model.neutral is None


def test_neutral_does_not_drift_up_during_speech():
    model = calibrate()
    for i in range(31, 331):
        model.update(.10 if i % 30 < 15 else .055, i/30)
    assert model.neutral == pytest.approx(.045)
    value, closed = model.update(.10, 12.)
    value, closed = model.update(.10, 12.05)
    assert value > .3 and not closed


def test_closure_hysteresis_and_short_spikes():
    model = calibrate()
    for i in range(31, 60):
        assert model.update(.058 if i % 2 else .052, i/30) == (0., True)
    assert model.update(.10, 2.)[1]
    assert model.update(.045, 2.02) == (0., True)
    model.update(.10, 2.1)
    assert not model.update(.10, 2.14)[1]
    # A single low outlier cannot close an active vowel.
    model.update(.045, 2.16)
    assert not model.update(.10, 2.18)[1]


def test_loss_retains_neutral_but_discards_pending_confirmation():
    model = calibrate()
    model.update(.12, 1.1)
    model.missing()
    assert model.neutral == pytest.approx(.045)
    model.update(.045, 2.)
    assert model.update(.045, 2.05) == (0., True)
    model = MouthOpening()
    for i in range(8):
        model.update(.045, i/30)
    model.missing()
    for i in range(5):
        model.update(.045, 2+i/30)
    assert model.neutral is None


def test_confirmed_zero_clears_only_one_gate_channel_and_history():
    gate = DirectionGate(.015, float('inf'), 3, 1)
    for i in range(8):
        gate.update([.01, .7], i/30)
    gate.settle_component(0, 0.)
    result = gate.update([0., .7], 8/30)
    assert result == pytest.approx([0., .7])


def test_real_face_filter_calibrates_closure_keeps_other_expressions_and_reopens():
    filt = FaceFilter(3, 1)
    for i in range(31):
        points, scores = face_points()
        points[23+62, 1] = 180-80*.045/2
        points[23+66, 1] = 180+80*.045/2
        packet = filt.update(packet_from_landmarks(points, scores, i), i/30)
    assert packet['faceTracked'] and packet['mouth'] == 0
    for i in range(31, 41):
        points[23+66, 1] = points[23+62, 1]+80*.075
        packet = filt.update(packet_from_landmarks(points, scores, i), i/30)
    assert packet['mouth'] > .1
    for i in range(41, 51):
        points[23+66, 1] = points[23+62, 1]+80*.045
        packet = filt.update(packet_from_landmarks(points, scores, i), i/30)
    assert packet['mouth'] == 0
    assert packet['mouthWidth'] == pytest.approx(0)
    assert np.isfinite(list(filt.expression.accepted)).all()
