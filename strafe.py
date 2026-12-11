import argparse
import time
from select import select

from evdev import InputDevice, UInput, ecodes as e


def run(mouse, keyboard, pointer, step):
    start = None
    deadline = 0
    held = None
    try:
        while True:
            timeout = None if start is None else max(0, deadline - time.monotonic())
            if select([mouse], [], [], timeout)[0]:
                for event in mouse.read():
                    if event.type == e.EV_KEY and event.code == e.BTN_SIDE:
                        if event.value == 1:
                            start = deadline = time.monotonic()
                        elif event.value == 0:
                            start = None
            now = time.monotonic()
            if start is None:
                key = None
            elif now >= deadline:
                right = int((now - start) / 0.128) % 2 == 0
                key = e.KEY_D if right else e.KEY_A
            else:
                continue
            if key != held:
                if held is not None:
                    keyboard.write(e.EV_KEY, held, 0)
                if key is not None:
                    keyboard.write(e.EV_KEY, key, 1)
                keyboard.syn()
                held = key
            if key is not None:
                pointer.write(e.EV_REL, e.REL_X, step if key == e.KEY_D else -step)
                pointer.syn()
                deadline = now + 0.008
    finally:
        if held is not None:
            keyboard.write(e.EV_KEY, held, 0)
            keyboard.syn()


def main():
    parser = argparse.ArgumentParser(description="Strafe cât timp ții apăsat Mouse4")
    parser.add_argument("mouse", help="Calea dispozitivului fizic al mouse-ului")
    parser.add_argument("--step", type=int, default=2, help="Pas mouse (implicit 2)")
    args = parser.parse_args()
    if args.step < 1:
        parser.error("--step trebuie să fie pozitiv")
    keys = {e.EV_KEY: [e.KEY_A, e.KEY_D]}
    axes = {e.EV_KEY: [e.BTN_LEFT], e.EV_REL: [e.REL_X, e.REL_Y]}
    with InputDevice(args.mouse) as mouse:
        if e.BTN_SIDE not in mouse.capabilities().get(e.EV_KEY, []):
            parser.error("Dispozitivul selectat nu are butonul Mouse4 (BTN_SIDE)")
        with UInput(keys, name="Strafe keyboard") as keyboard:
            with UInput(axes, name="Strafe mouse") as pointer:
                run(mouse, keyboard, pointer, args.step)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        pass
