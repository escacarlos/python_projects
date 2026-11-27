import argparse
import importlib
import re
import pygame


DEMOS = {
    "chain": "applications.chain.application",
    "rigid-body": "applications.rigid_body.application",
    "soft-body": "applications.soft_body.application",
    "final": "applications.final.application",
}


def parse_size(value: str) -> tuple[int, int]:
    match = re.fullmatch(r"(\d+)x(\d+)", value.lower())
    if match is None:
        raise argparse.ArgumentTypeError("size must use WIDTHxHEIGHT, for example 1280x720")
    width, height = (int(part) for part in match.groups())
    if width < 320 or height < 240:
        raise argparse.ArgumentTypeError("window size must be at least 320x240")
    return width, height


def main() -> None:
    parser = argparse.ArgumentParser(description="Run one of the shared 2D physics demos.")
    parser.add_argument("demo", choices=DEMOS)
    parser.add_argument("--size", type=parse_size, default=(1280, 720))
    parser.add_argument("--frames", type=int, help=argparse.SUPPRESS)
    args = parser.parse_args()
    if args.frames is not None and args.frames < 0:
        parser.error("--frames cannot be negative")

    pygame.init()
    screen = pygame.display.set_mode(args.size)
    pygame.display.set_caption(f"2D Physics Engine - {args.demo}")
    module = importlib.import_module(DEMOS[args.demo])
    application = module.DemoApplication(screen)
    try:
        application.run(args.frames)
    finally:
        pygame.quit()


if __name__ == "__main__":
    main()
