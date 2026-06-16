import sys

from neon_arena.game import Game


def main() -> int:
    try:
        Game().run()
        return 0
    except Exception as exc:
        print("Neon Arena Shooter failed to start or crashed:")
        print(f"{type(exc).__name__}: {exc}")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
