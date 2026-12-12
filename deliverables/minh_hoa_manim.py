# /// script
# requires-python = ">=3.11,<3.13"
# dependencies = ["manim==0.19.0"]
# ///
"""Hai hoạt ảnh cho slide 6 và 14. Chạy trong môi trường riêng với Python 3.11.

    python -m pip install manim==0.19.0
    python -m manim -r 1920,600 --fps 30 minh_hoa_manim.py GhepToken XepHangULD

Kết quả là hai video MP4 trong media/videos. Không cần LaTeX.
Các xác suất là ví dụ minh họa trên slide, không phải dự đoán từ checkpoint.
"""
from math import log
import numpy as np
from manim import (
    Scene, Text, VGroup, Line, Rectangle, FadeIn, FadeOut,
    MoveAlongPath, CubicBezier,
    config, BOLD, NORMAL, LEFT, UP,
)

config.frame_height = 5.625
config.frame_width = 18
config.background_color = "#F2F6F8"
NAVY, TEAL, GOLD, SLATE = "#17334A", "#00776D", "#AC4B17", "#476376"
GRID, PALE = "#BED0D9", "#D8E3E9"


def point(x, y):
    return np.array([x, y, 0.])


def label(value, x, y, height=.38, color=NAVY, bold=True, limit=17):
    t = Text(value, font="Calibri", weight=BOLD if bold else NORMAL,
             font_size=48, color=color, disable_ligatures=True)
    t.height = height
    if t.width > limit:
        t.width = limit
    return t.move_to(point(x, y))


def line(y):
    return Line(point(-8.65, y), point(8.65, y), color=GRID, stroke_width=2)


def num(x, n=2):
    return f"{x:.{n}f}".replace(".", ",")


def travel(obj, dest, lift):
    """Hai nhãn đổi vị trí theo hai cung riêng để vẫn đọc được khi di chuyển."""
    a, b = obj.get_center(), point(*dest)
    off = UP * lift
    path = CubicBezier(a, a + .30*(b-a) + off, a + .70*(b-a) + off, b)
    return MoveAlongPath(obj, path)


def bar(x, y, value, width, color):
    base = Rectangle(width=width, height=.20, fill_opacity=1,
                     fill_color=PALE, stroke_width=0).move_to(point(x, y))
    fill = Rectangle(width=width*value, height=.20, fill_opacity=1,
                     fill_color=color, stroke_width=0).move_to(base).align_to(base, LEFT)
    return VGroup(base, fill)


def token(x, y, code, name, prob):
    color = TEAL if name == "A" else GOLD
    return VGroup(
        label(f"ID {code}", x-2.52, y, .29, SLATE),
        label(name, x-1.62, y, .48, color),
        bar(x+.13, y, prob, 2.50, color),
        label(f"{prob:.0%}", x+2.25, y, .40, color),
    )


def step(text):
    return label(text, 0, 2.19, .43)


class GhepToken(Scene):
    """So hai dãy theo mã trước, sau đó ghép lại theo token."""
    def construct(self):
        teacher, student = (.8, .2), (.2, .8)  # Theo thứ tự A, B
        kl = sum(p*log(p/q) for p,q in zip(teacher,student))
        x1, x2 = -2.18, 5.05
        a, b = token(x1, .93, 0, "A", teacher[0]), token(x2, .93, 1, "B", teacher[1])
        u, v = token(x1, -.57, 0, "B", student[1]), token(x2, -.57, 1, "A", student[0])
        head = step("Hai bộ tách token gán mã cho A và B theo thứ tự ngược nhau")
        foot = label("Teacher ưu tiên A. Student ưu tiên B.", 0, -2.09, .41)
        self.add(head, line(1.60), label("Teacher", -7.02, .93, .40),
                 label("Student", -7.02, -.57, .40), a,b,u,v, line(-1.49),foot)
        self.wait(2.6)
        wrong = step("Ghép theo ID đặt hai token khác nhau vào cùng một cột")
        eq = label("80% so với 80%    và    20% so với 20%     →     KL = 0", 0, -2.09, .41, GOLD)
        self.play(FadeOut(head), FadeOut(foot),run_time=.35)
        self.play(FadeIn(wrong), FadeIn(eq),*[m[0].animate.set_color(GOLD) for m in (a,b,u,v)],run_time=.55)
        self.wait(3.2)
        align = step("Đổi vị trí hai dự đoán của student để ghép A với A và B với B")
        self.play(FadeOut(wrong),FadeOut(eq),*[m[0].animate.set_color(SLATE) for m in (a,b,u,v)],run_time=.4)
        self.play(FadeIn(align),run_time=.5)
        self.play(travel(u,(v.get_center()[0],-.57),-.64),
                  travel(v,(u.get_center()[0],-.57),.85),run_time=2.0)
        correct = label("80% so với 20%    và    20% so với 80%",0,-2.09,.41)
        self.play(FadeIn(correct),run_time=.5)
        self.wait(2.1)
        result = label(f"KL = 0,8 × ln(4) + 0,2 × ln(0,25) ≈ {num(kl,3)}",0,-2.09,.45,TEAL)
        self.play(FadeOut(align), FadeOut(correct),run_time=.35)
        self.play(FadeIn(step("Ghép đúng token cho thấy hai mô hình ưu tiên hai lựa chọn khác nhau")),
                  FadeIn(result),run_time=.50)
        self.wait(3.45)


class XepHangULD(Scene):
    """Một bước ULD với hai từ vựng có kích thước khác nhau."""
    def construct(self):
        p, q = [.25,.65,.10], [.45,.55]
        xs=[-3.0,1.67,6.34]
        def value(x,y,v,c):
            return VGroup(bar(x-.64,y,v,2.18,c),label(num(v),x+1.25,y,.37,c))
        top=[value(x,.74,n,TEAL) for x,n in zip(xs,p)]
        low=[value(x,-.41,n,GOLD) for x,n in zip(xs,q)]
        intro=step("Ví dụ ở một bước sinh với ba lựa chọn của teacher và hai của student")
        action=label("Xếp xác suất của mỗi mô hình từ cao xuống thấp",0,-2.12,.39)
        self.add(intro, line(1.62), label("Teacher",-7.05,.74,.37),
                 label("Student",-7.05,-.41,.37),*top,*low,line(-1.12),action)
        self.wait(2.4)
        for row in [top,low]:
            a,b=(m.get_center() for m in row[:2])
            self.play(travel(row[0], b[:2], .45), travel(row[1], a[:2], -.45),run_time=1.25)
        p.sort(reverse=True)
        q.sort(reverse=True)
        self.play(FadeOut(action),FadeOut(intro),run_time=.35)
        ranks=VGroup(*[label(f"Hạng {i}",x,2.15,.36) for i,x in enumerate(xs,1)])
        addzero=label("Đệm 0 vào cuối dãy ngắn hơn để so cùng số hạng",0,-2.12,.40)
        self.play(FadeIn(ranks),FadeIn(addzero),run_time=.45)
        self.wait(.7)
        q.append(0.)
        zero=label("0,00",xs[2]+1.25,-.41,.37,GOLD)
        self.play(FadeIn(zero, shift=UP*.15),run_time=.65)
        self.wait(1.8)
        self.play(FadeOut(addzero),run_time=.3)
        diff=[round(abs(a-b),2) for a,b in zip(p,q)]
        self.play(FadeIn(label("Chênh lệch",-7.05,-1.58,.32,SLATE)),run_time=.35)
        for x,v in zip(xs,diff):
            self.play(FadeIn(label(num(v),x,-1.58,.37,NAVY),shift=UP*.1),run_time=.65)
        self.wait(.8)
        formula=" + ".join(num(v) for v in diff)
        self.play(FadeIn(label(f"ULD tại bước này = {formula} = {num(sum(diff))}",0,-2.37,.36,TEAL)),run_time=.65)
        self.wait(3.4)
