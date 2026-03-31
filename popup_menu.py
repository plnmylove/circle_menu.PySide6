#!/usr/bin/env python3
# -*- coding:utf-8 -*-

import sys
import math
from PySide6.QtCore import Qt, QRectF, QRect, QPointF, QPoint
from PySide6.QtGui import QPainter, QColor, QPen, QPainterPath, QFontMetrics, QRadialGradient, QGradient
from PySide6.QtWidgets import QApplication, QWidget, QVBoxLayout, QPushButton


def find_inscribed_rect(polygon, min_size=20):
    """
    从多边形 boundingRect 向内收缩，返回一个完全在多边形内部的 QRect。
    如果找不到满足条件的矩形，返回空的 QRect。
    """
    rect = polygon.boundingRect()
    # 如果外接矩形本身就在多边形内部（例如多边形就是矩形），直接返回
    if all(polygon.containsPoint(corner, Qt.OddEvenFill) 
           for corner in [rect.topLeft(), rect.topRight(), rect.bottomLeft(), rect.bottomRight()]):
        return rect

    # 向内收缩
    left, top, right, bottom = rect.left(), rect.top(), rect.right(), rect.bottom()
    while left < right and top < bottom:
        # 尝试当前矩形
        test_rect = QRect(int(left), int(top), int(right - left), int(bottom - top))
        if (test_rect.width() >= min_size and test_rect.height() >= min_size and
            all(polygon.containsPoint(corner, Qt.OddEvenFill) 
                for corner in [test_rect.topLeft(), test_rect.topRight(),
                               test_rect.bottomLeft(), test_rect.bottomRight()])):
            return test_rect
        # 收缩（从四周各缩进1像素）
        left += 1
        top += 1
        right -= 1
        bottom -= 1
    return QRect()  # 未找到

def fint_auto_scaled_font(font, rect, text, max_font_size=72, min_font_size=2):
    """
    在矩形内绘制自动缩放字号的文本（垂直居中，水平居中）
    """
    for size in range(max_font_size, min_font_size - 1, -1):
        font.setPointSize(size)
        fm = QFontMetrics(font)
        # 测量文本的宽高（可能需要考虑换行，本例简单单行）
        text_width = fm.horizontalAdvance(text)
        text_height = fm.height()
        if text_width <= rect.width() and text_height <= rect.height():
            return font
    font.setPointSize(1)
    return font

class PieMenuWidget(QWidget):
    """
    自定义饼图控件，支持设置数据和颜色。
    """
    def __init__(self, parent=None):
        super().__init__(parent)

        self.setMouseTracking(True)
        self.setWindowFlag(Qt.Popup, True)
        self.setWindowFlag(Qt.FramelessWindowHint, True)
        self.setAttribute(Qt.WA_TranslucentBackground)

        if parent:
            self.resize(parent.width()//10, parent.height()//10)

        self.theme_color = QColor(100, 100, 100, 100)
        self.menu_dict = {
            1 : {'text':'command1', 'signal':None, 'color':self.theme_color},
            2 : {'text':'command2', 'signal':None, 'color':self.theme_color},
            3 : {'text':'command3', 'signal':None, 'color':self.theme_color},
        }

        # 设置最小尺寸，保证饼图不会太小
        self.setMinimumSize(150, 150)
        # 计算扇形角度和间隔角度
        self.caculate_span()
        self.caculate_area()

    def setMenuButton(self, num, text, signal=None):
        """设置饼图数据（列表形式），并更新显示"""
        if num <= len(self.menu_dict.keys()):
            self.menu_dict[num]['text'] = text
            self.menu_dict[num]['signal'] = signal
            self.update()
        else:
            raise ValueError("Menu Index Out Of Range, Please Use 'addMenuButton'")

    def addMenuButton(self, text, signal=None):
        current_index = len(self.menu_dict.keys()) + 1
        self.menu_dict[current_index] = {'text': text, 'signal': signal, 'color': self.theme_color}
        # 计算扇形角度和间隔角度
        self.caculate_span()
        self.caculate_area()
        self.update()

    def caculate_span(self):
        
        arc_num = len(self.menu_dict.keys())
        self.span_angle = (360 / arc_num) * 0.8
        for i in range(arc_num):
            self.menu_dict[i+1]['margin'] = (360 / arc_num) * 0.2

    def caculate_area(self):

        # 确定绘制区域，保持正方形以得到正圆
        self.side = min(self.width(), self.height())
        # 留出边距
        self.rect = QRectF(
            (self.width() - self.side) / 2 + 10,
            (self.height() - self.side) / 2 + 10,
            self.side - 20,
            self.side - 20
        )
        
        self.hovered_rect = QRectF(
            (self.width() - self.side) / 2,
            (self.height() - self.side) / 2,
            self.side,
            self.side
        )

        self.center = self.rect.center()
        for i in range(len(self.menu_dict.keys())):
            self.menu_dict[i+1]['area'] = self.rect

    def paintEvent(self, event):

        # 创建 QPainter 对象
        painter = QPainter(self)

        painter.setRenderHint(QPainter.Antialiasing)  # 抗锯齿

        # 起始角度（从 0 度开始，3点钟方向为0度）
        start_angle = 0


        # 逐个绘制扇形
        for i in range(len(self.menu_dict.keys())):

            path = QPainterPath()            

            main_color = QRadialGradient(self.center, self.rect.width())
            main_color.setColorAt(0.0, self.theme_color.lighter(300))
            main_color.setColorAt(0.25, self.theme_color.lighter(200))
            main_color.setColorAt(0.5, self.theme_color.lighter(100))
            main_color.setColorAt(0.75, self.theme_color.darker(200))
            main_color.setColorAt(1.0, self.theme_color.darker(300))
            main_color.setSpread(QGradient.Spread.ReflectSpread)
            # 选择颜色（循环使用颜色列表）
            painter.setBrush(main_color)
            painter.setPen(QPen(Qt.black, -1))  # 黑色细边框

            margin_angle = self.menu_dict[i+1]['margin']

            self.paint_rect = self.menu_dict[i+1]['area']
            self.circle_rect = QRectF(
                self.paint_rect.left()+(self.paint_rect.width()/4),
                self.paint_rect.top()+(self.paint_rect.height()/4),
                self.paint_rect.width()/2,
                self.paint_rect.height()/2
                )

            # 绘制扇形
            path.arcMoveTo(self.circle_rect, start_angle)
            #point_start = path.currentPosition()
            path.arcTo(self.circle_rect, start_angle, self.span_angle)
            #pointA = path.currentPosition()
            #path.arcMoveTo(rect, start_angle+span_angle)
            #pointB = path.currentPosition()
            path.arcTo(self.paint_rect, start_angle+self.span_angle, -self.span_angle)
            #point_end = path.currentPosition()
            #path.lineTo(point_start)
            path.closeSubpath()

            cRect = path.toFillPolygon()
            self.menu_dict[i+1]['rect'] = cRect
            painter.drawPath(path)
            #painter.setBrush(QColor(50, 50, 50, 50))

            cx = self.center.x()
            cy = self.center.y()
            R = self.paint_rect.width() / 2.0
            r = self.circle_rect.width() / 2.0
            mid_r = (R + r) / 2.0
            mid_angle = start_angle + self.span_angle / 2.0
            rad = math.radians(mid_angle)
            tx = cx + mid_r * math.cos(rad)
            ty = cy - mid_r * math.sin(rad)

            text = self.menu_dict[i+1]['text']
            fm = QFontMetrics(painter.font())
            text_rect = fm.boundingRect(text)
            text_rect.moveCenter(QPoint(int(tx), int(ty)))
            painter.setPen(QPen(Qt.black, 1))
            painter.drawText(text_rect, Qt.AlignCenter, text)

            # 更新起始角度
            start_angle += self.span_angle + margin_angle

        # 可选：在中心画一个小圆（类似环形图效果）
            #painter.setBrush(Qt.white)
            #painter.drawEllipse(rect.center(), rect.width()*0.1, rect.height()*0.1)

    def mouseMoveEvent(self, event):

        pos = event.pos()
        hovered = None
        for i in range(len(self.menu_dict.keys())):
            rect = self.menu_dict[i+1]['rect']
            if rect.containsPoint(pos, Qt.OddEvenFill):
                hovered = i+1
                break

        for i in range(len(self.menu_dict.keys())):
            self.menu_dict[i+1]['color'] = self.theme_color
            self.menu_dict[i+1]['area'] = self.rect

        if hovered is not None:
            self.menu_dict[hovered]['color'] = self.theme_color.darker(450)
            self.menu_dict[hovered]['area'] = self.hovered_rect
        self.update()

    def mouseReleaseEvent(self, event):

        for i in range(len(self.menu_dict.keys())):
            rect = self.menu_dict[i+1]['rect']
            if rect.containsPoint(event.pos(), Qt.OddEvenFill):
                if self.menu_dict[i+1]['signal']:
                    self.menu_dict[i+1]['signal'].emit()
        self.close()

    def resizeEvent(self, event):

        self.caculate_area()


# 使用示例
if __name__ == "__main__":
    app = QApplication(sys.argv)

    # 创建主窗口
    window = QWidget()
    window.setWindowTitle("PieChart 示例")
    layout = QVBoxLayout(window)

    # 创建饼图控件
    chart = PieMenuWidget()
    layout.addWidget(chart)

    # 添加按钮测试动态更新数据
    def update_data():
        chart.addMenuButton('命令1')

    btn = QPushButton("随机更新数据")
    btn.clicked.connect(update_data)
    layout.addWidget(btn)

    window.resize(400, 450)
    window.show()
    sys.exit(app.exec())