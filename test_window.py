#！/usr/bin/env python3
# -*- coding:utf-8 -*-

from PySide6.QtWidgets import QApplication, QWidget, QVBoxLayout, QPushButton
from PySide6.QtCore import QPoint, Signal
from PySide6.QtGui import QColor
from popup_menu import PieMenuWidget

import sys

class PopupWindow(QWidget):

	red_signal = Signal()

	def __init__(self, parent=None):
		super().__init__(parent)

		self.resize(1400, 500)
		layout = QVBoxLayout(self)
		btn = QPushButton('Random Change')
		btn.setFixedHeight(40)
		layout.addStretch()
		layout.addWidget(btn)

		self.red_signal.connect(self.turnRed)

	def turnRed(self):

		self.setStyleSheet('background: red;')

	def mousePressEvent(self, event):

		popup = PieMenuWidget(self)
		popup.theme_color = QColor(50, 170, 100)
		popup.addMenuButton('加大')
		popup.setMenuButton(2, 'red', signal=self.red_signal)
		popup.move(event.globalPos()-QPoint(popup.width()//2, popup.height()//2))
		popup.show()


if __name__ == '__main__':
	app = QApplication()

	win = PopupWindow()
	win.show()
	sys.exit(app.exec())