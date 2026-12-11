"""Edge-jump local pe X11, cu un reper vizual calibrat de jucător."""

import argparse
import time
from select import select


def signature(frame):
    # Average color in tiles to reduce sensitivity to individual texture pixels.
    result = []
    for row in range(4):
        for col in range(4):
            samples = [frame.pixel(x, y)
                       for y in range(row * 12, row * 12 + 12, 3)
                       for x in range(col * 24, col * 24 + 24, 4)]
            for channel in zip(*samples):
                result.append(sum(channel) / len(channel))
    return result


def distance(first, second):
    return sum(abs(a - b) for a, b in zip(first, second)) / len(first)


def run(args):
    from evdev import InputDevice, UInput, ecodes as e
    import mss

    with mss.mss() as screen, InputDevice(args.keyboard) as keyboard, UInput(
        {e.EV_KEY: [e.KEY_SPACE]}, name="Edge jump keyboard"
    ) as output:
        if not {e.KEY_F6, e.KEY_F7}.issubset(keyboard.capabilities().get(e.EV_KEY, [])):
            raise ValueError("Alege dispozitivul tastaturii cu F6 și F7.")
        if not 1 <= args.monitor < len(screen.monitors):
            raise ValueError("Monitor indisponibil.")
        monitor = screen.monitors[args.monitor]
        region = dict(left=monitor["left"] + monitor["width"] // 2 - 48,
                      top=monitor["top"] + int(monitor["height"] * 0.65) - 24,
                      width=96, height=48)
        reference = None
        active = ready = False
        release_at = None
        print("F6 memorează marginea. Ține F7 la apropiere.", flush=True)
        try:
            while True:
                timeout = 0.008 if active or release_at is not None else None
                if select([keyboard], [], [], timeout)[0]:
                    for event in keyboard.read():
                        if event.type != e.EV_KEY:
                            continue
                        if event.code == e.KEY_F6 and event.value == 1:
                            reference = signature(screen.grab(region))
                            active = ready = False
                            print("Reper memorat.", flush=True)
                        if event.code == e.KEY_F7 and event.value != 2:
                            active = event.value == 1 and reference is not None
                            ready = False
                if release_at is not None and time.monotonic() >= release_at:
                    output.write(e.EV_KEY, e.KEY_SPACE, 0)
                    output.syn()
                    release_at = None
                if active and release_at is None:
                    error = distance(reference, signature(screen.grab(region)))
                    if error > 2 * args.threshold:
                        ready = True
                    elif ready and error <= args.threshold:
                        output.write(e.EV_KEY, e.KEY_SPACE, 1)
                        output.syn()
                        release_at = time.monotonic() + 0.04
                        active = ready = False
        finally:
            output.write(e.EV_KEY, e.KEY_SPACE, 0)
            output.syn()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("keyboard")
    parser.add_argument("--monitor", type=int, default=1)
    parser.add_argument("--threshold", type=int, default=12)
    args = parser.parse_args()
    if not 1 <= args.threshold <= 100:
        parser.error("--threshold trebuie să fie între 1 și 100")
    try:
        run(args)
    except KeyboardInterrupt:
        pass
