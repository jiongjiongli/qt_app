from PySide6.QtWidgets import (
    QApplication, QMainWindow, QPushButton,
    QWidget, QLabel, QVBoxLayout, QHBoxLayout
)
from PySide6.QtGui import QAction
from PySide6.QtCore import Qt

import sys
from functools import partial


class Window(QWidget):

    def __init__(self):
        super().__init__()

        v = QVBoxLayout()
        h = QHBoxLayout()

        for a in range(10):
            button = QPushButton(str(a))
            button.pressed.connect(
                partial(self.button_pressed, a)
            )
            h.addWidget(button)

        v.addLayout(h)
        self.label = QLabel("")
        v.addWidget(self.label)
        self.setLayout(v)

    def button_pressed(self, n):
        self.label.setText(str(n))


app = QApplication(sys.argv)
w = Window()
w.show()
app.exec()
