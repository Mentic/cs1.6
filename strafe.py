import argparse
import time
from select import select

from evdev import InputDevice, UInput, ecodes as e


UPDATE_INTERVAL = 0.008
TURN_TICKS = 16
TURN_DURATION = UPDATE_INTERVAL * TURN_TICKS


def air_turn_offset(tick, step):
    progress = tick / TURN_TICKS
    eased = progress * progress * (3 - 2 * progress)
    return round(TURN_TICKS * step * eased)


def movement(mode, elapsed, step):
    if mode is None:
        return set(), 0
    ground = mode == e.BTN_EXTRA
    if ground and elapsed < 0.35:
        return {e.KEY_W}, 0
    phase = elapsed - 0.35 if ground else elapsed
    turn = int(phase / TURN_DURATION)
    right = turn % 2 == 0
    keys = {e.KEY_D if right else e.KEY_A}
    if ground:
        keys.add(e.KEY_W)
        if phase % 0.128 < 0.032:
            keys.add(e.KEY_LEFTCTRL)
    else:
        tick = min(TURN_TICKS - 1, int((phase - turn * TURN_DURATION) / UPDATE_INTERVAL))
        step = air_turn_offset(tick + 1, step) - air_turn_offset(tick, step)
    return keys, step if right else -step


def run(mouse, keyboard, pointer, step, follow_mouse=False):
    horizontal = 0
    steering_key = None
    last_turn = 0
    mode = None
    start = deadline = 0
    held = set()
    try:
        while True:
            timeout = None if mode is None else max(0, deadline - time.monotonic())
            if select([mouse], [], [], timeout)[0]:
                for event in mouse.read():
                    if follow_mouse and mode == e.BTN_SIDE and event.type == e.EV_REL:
                        if event.code == e.REL_X:
                            horizontal += event.value
                        continue
                    if event.type != e.EV_KEY or event.code not in (e.BTN_SIDE, e.BTN_EXTRA):
                        continue
                    if event.value == 1:
                        horizontal = 0
                        steering_key = None
                        mode = event.code
                        start = deadline = time.monotonic()
                    elif event.value == 0 and event.code == mode:
                        mode = None
            now = time.monotonic()
            if mode is not None and now < deadline:
                continue
            if follow_mouse and mode == e.BTN_SIDE:
                if horizontal:
                    steering_key = e.KEY_D if horizontal > 0 else e.KEY_A
                    last_turn = now
                elif now - last_turn >= 0.040:
                    steering_key = None
                keys = {steering_key} if steering_key is not None else set()
                horizontal = 0
                dx = 0
            else:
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
            deadline = now + UPDATE_INTERVAL
    finally:
        for key in held:
            keyboard.write(e.EV_KEY, key, 0)
        keyboard.syn()


def main():
    parser = argparse.ArgumentParser(description="Mouse4: strafe în aer. Mouse5: SGS.")
    parser.add_argument("mouse", help="Calea dispozitivului fizic al mouse-ului")
    parser.add_argument("--step", type=int, default=2, help="Pas mouse (implicit 2)")
    parser.add_argument("--follow-mouse", action="store_true",
                        help="Pe Mouse4, sincronizează A/D cu mouse-ul fizic")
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
                run(mouse, keyboard, pointer, args.step, args.follow_mouse)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        pass
