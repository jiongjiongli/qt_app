from PySide6.QtWidgets import (QWidget, QSlider, QLineEdit, QLabel, QPushButton, QScrollArea,QApplication,
                             QHBoxLayout, QVBoxLayout, QMainWindow,
                             QFileDialog)
from PySide6.QtCore import Qt, QSize
from PySide6 import QtWidgets
import os
import sys
import matplotlib.pyplot as plt
import matplotlib.image as mpimg
from matplotlib.backends.backend_qtagg import FigureCanvas


class MyScrollArea(QScrollArea):
    def __init__(self, imageWidget):
        super().__init__()
        self.setWidget(imageWidget)
        self.imageWidget = imageWidget
        self.scale_factor = 1.0
        self.setMouseTracking(True)

        self.original_width = self.imageWidget.width()
        self.original_height = self.imageWidget.height()

    def wheelEvent(self, event) -> None:
        if event.angleDelta().y() > 0:
            zoom = 1.1
        else:
            zoom = 1 / 1.1

        old_scale = self.scale_factor
        self.scale_factor *= zoom
        self.scale_factor = max(0.1, min(self.scale_factor, 10))

        # Position of cursor relative to viewport
        mouse_pos = event.position()
        mouse_x = mouse_pos.x()
        mouse_y = mouse_pos.y()

        h_scroll = self.horizontalScrollBar()
        v_scroll = self.verticalScrollBar()

        # Absolute position in the content (canvas) before zoom
        abs_x = h_scroll.value() + mouse_x
        abs_y = v_scroll.value() + mouse_y

        # Relative position in image (unscaled)
        img_x = abs_x / old_scale
        img_y = abs_y / old_scale

        # Resize canvas by fixed size
        new_width = self.original_width * self.scale_factor
        new_height = self.original_height * self.scale_factor
        self.imageWidget.setFixedSize(new_width, new_height)

        self.imageWidget.draw()  # trigger re-render

        # New absolute position of same image point
        new_abs_x = img_x * self.scale_factor
        new_abs_y = img_y * self.scale_factor

        # Adjust scroll to keep mouse on same image point
        h_scroll.setValue(int(new_abs_x - mouse_x))
        v_scroll.setValue(int(new_abs_y - mouse_y))

class ImageCanvas(FigureCanvas):
    def __init__(self, figure, scroll_area):
        super().__init__(figure)
        self.scroll_area = scroll_area
        self.setMouseTracking(True)
        self.setFocusPolicy(Qt.StrongFocus)
        self.last_mouse_pos = None
        self.scale_factor = 1.0
        self.original_width = self.width()
        self.original_height = self.height()

    def wheelEvent(self, event):
        delta = event.angleDelta().y()
        if delta == 0:
            return

        # Save old scale
        old_scale = self.scale_factor

        # Update scale factor
        if delta > 0:
            self.scale_factor *= 1.1
        else:
            self.scale_factor /= 1.1

        self.scale_factor = max(0.1, min(self.scale_factor, 10))

        # Get mouse position relative to the widget (canvas)
        mouse_pos = event.position()
        mouse_x = mouse_pos.x()
        mouse_y = mouse_pos.y()

        # Scrollbar references
        h_scroll = self.scroll_area.horizontalScrollBar()
        v_scroll = self.scroll_area.verticalScrollBar()

        # Absolute position in content (canvas) before scaling
        abs_x = h_scroll.value() + mouse_x
        abs_y = v_scroll.value() + mouse_y

        # Compute image-relative coordinate (i.e., unscaled)
        img_x = abs_x / old_scale
        img_y = abs_y / old_scale

        # Resize canvas
        new_width = self.original_width * self.scale_factor
        new_height = self.original_height * self.scale_factor
        self.setFixedSize(new_width, new_height)

        # Compute new absolute position of that image point
        new_abs_x = img_x * self.scale_factor
        new_abs_y = img_y * self.scale_factor

        # Set scroll so that the mouse stays pointing at the same image point
        h_scroll.setValue(int(new_abs_x - mouse_x))
        v_scroll.setValue(int(new_abs_y - mouse_y))

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.last_mouse_pos = event.position()

    def mouseMoveEvent(self, event):
        if self.last_mouse_pos is not None:
            dx = event.position().x() - self.last_mouse_pos.x()
            dy = event.position().y() - self.last_mouse_pos.y()

            h_scroll = self.scroll_area.horizontalScrollBar()
            v_scroll = self.scroll_area.verticalScrollBar()
            h_scroll.setValue(h_scroll.value() - dx)
            v_scroll.setValue(v_scroll.value() - dy)

            self.last_mouse_pos = event.position()

    def mouseReleaseEvent(self, event):
        self.last_mouse_pos = None

    def set_original_size(self, w, h):
        self.original_width = w
        self.original_height = h
        self.setFixedSize(w, h)

class MainWindow(QMainWindow):

    def __init__(self):
        super().__init__()

        self.layout = QVBoxLayout()

        self.image_scrollArea = QScrollArea()
        # self.image_scrollArea = MyScrollArea(self.imageCanvas)
        self.image_scrollArea.setWidgetResizable(True)
        self.image_scrollArea.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOn)
        self.image_scrollArea.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOn)

        self.imageFigure = plt.figure()
        self.imageAxes = self.imageFigure.add_subplot(111)

        self.imageCanvas = ImageCanvas(self.imageFigure, self.image_scrollArea)
        # self.imageCanvas = FigureCanvas(self.imageFigure)

        self.canvasContainer = QWidget()
        self.canvasLayout = QVBoxLayout()
        self.canvasLayout.addWidget(self.imageCanvas)
        self.canvasContainer.setLayout(self.canvasLayout)



        self.image_scrollArea.setWidget(self.canvasContainer)

        self.layout.addWidget(self.image_scrollArea)

        self.load_button = QPushButton("Load Image")
        self.load_button.clicked.connect(self.load_image)
        self.layout.addWidget(self.load_button)

        self.widget = QWidget()
        self.widget.setLayout(self.layout)

        self.setCentralWidget(self.widget)

        # self.imageCanvas.setFixedSize(1000, 500)
        # self.imageAxes.set_xlim(0, 1000)
        # self.imageAxes.set_ylim(500, 0)
        # self.setGeometry(600, 100, 1000, 900)
        self.setWindowTitle('Scroll Area Demonstration')
        self.show()

    def load_image(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self, "Open Image", os.getcwd(),
            "Image Files (*.png *.jpg *.bmp *.jpeg *.tif *.tiff)"
        )
        if file_path:
            self.imageAxes.clear()
            img = mpimg.imread(file_path)
            self.imageAxes.imshow(img)
            # self.imageAxes.axis('off')
            self.imageCanvas.draw()

app = QtWidgets.QApplication(sys.argv)
main = MainWindow()
sys.exit(app.exec())
