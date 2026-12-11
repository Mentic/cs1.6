import argparse
import time
from select import select

from evdev import InputDevice, UInput, ecodes as e


def movement(mode, elapsed, step):
    if mode is None:
        return set(), 0
    ground = mode == e.BTN_EXTRA
    if ground and elapsed < 0.35:
        return {e.KEY_W}, 0
    phase = elapsed - 0.35 if ground else elapsed
    right = int(phase / 0.128) % 2 == 0
    keys = {e.KEY_D if right else e.KEY_A}
    if ground:
        keys.add(e.KEY_W)
        if phase % 0.128 < 0.032:
            keys.add(e.KEY_LEFTCTRL)
    return keys, step if right else -step


def run(mouse, keyboard, pointer, step):
    mode = None
    start = deadline = 0
    held = set()
    try:
        while True:
            timeout = None if mode is None else max(0, deadline - time.monotonic())
            if select([mouse], [], [], timeout)[0]:
                for event in mouse.read():
                    if event.type != e.EV_KEY or event.code not in (e.BTN_SIDE, e.BTN_EXTRA):
                        continue
                    if event.value == 1:
                        mode = event.code
                        start = deadline = time.monotonic()
                    elif event.value == 0 and event.code == mode:
                        mode = None
            now = time.monotonic()
            if mode is not None and now < deadline:
                continue
            keys, dx = movement(mode, now - start, step)
            if keys != held:
                for key in held - keys:
                    keyboard.write(e.EV_KEY, key, 0)
                for key in keys - held:
                    keyboard.write(e.EV_KEY, key, 1)
                keyboard.syn()
                held = keys
            if dx:
                pointer.write(e.EV_REL, e.REL_X, dx)
                pointer.syn()
            deadline = now + 0.008
    finally:
        for key in held:
            keyboard.write(e.EV_KEY, key, 0)
        keyboard.syn()


def main():
    parser = argparse.ArgumentParser(description="Mouse4: strafe în aer. Mouse5: SGS.")
    parser.add_argument("mouse", help="Calea dispozitivului fizic al mouse-ului")
    parser.add_argument("--step", type=int, default=2, help="Pas mouse (implicit 2)")
    args = parser.parse_args()
    if args.step < 1:
        parser.error("--step trebuie să fie pozitiv")
    keys = {e.EV_KEY: [e.KEY_A, e.KEY_D, e.KEY_W, e.KEY_LEFTCTRL]}
    axes = {e.EV_KEY: [e.BTN_LEFT], e.EV_REL: [e.REL_X, e.REL_Y]}
    with InputDevice(args.mouse) as mouse:
        if not {e.BTN_SIDE, e.BTN_EXTRA}.intersection(mouse.capabilities().get(e.EV_KEY, [])):
            parser.error("Dispozitivul selectat nu are butoanele Mouse4 sau Mouse5")
        with UInput(keys, name="Strafe keyboard") as keyboard:
            with UInput(axes, name="Strafe mouse") as pointer:
                run(mouse, keyboard, pointer, args.step)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        pass
