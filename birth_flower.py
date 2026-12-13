from pathlib import Path

from particle_assemble import render

DATE = "December 14, 2008"
FLOWER = "Sea Pink"
MEANING = "Compassion"


def main() -> None:
    project_dir = Path(__file__).resolve().parent
    output = render(
        project_dir / "Sea Pink.jpg",
        project_dir / "Sea Pink_anim.mp4",
        mode="grow",
        rough=0.9,
        thresh=10,
    )
    print(f"Created: {output}")
    print(f"{DATE} - Happy Birthday!")
    print(f"Birth flower: {FLOWER} ({MEANING})")


if __name__ == "__main__":
    main()
