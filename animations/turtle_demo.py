import colorsys
import turtle


def run() -> None:
    screen = turtle.Screen()
    screen.title("Turtle - Neon Spiral")
    screen.bgcolor("black")
    screen.setup(width=900, height=700)

    pen = turtle.Turtle()
    pen.speed(0)
    pen.hideturtle()
    pen.pensize(2)

    for i in range(180):
        hue = 0.12 - i / 180 * 0.12
        red, green, blue = colorsys.hsv_to_rgb(hue, 1, 1)
        pen.pencolor(red, green, blue)
        pen.forward(i * 3)
        pen.right(165)

    turtle.done()
