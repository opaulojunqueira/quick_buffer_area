# -*- coding: utf-8 -*-
"""
/***************************************************************************
 QuickBufferAreaDialog
                                 A QGIS plugin
 Cria buffer (em metros) para uma camada e adiciona campos de área (m² e ha).
                             -------------------
        begin                : 2026-02-17
        copyright            : (C) 2026 by Paulo Junqueira
        email                : contato@paulojunqueira.com
 ***************************************************************************/
/***************************************************************************
 *   GNU GPL v2+                                                           *
 ***************************************************************************/
"""

import os
from qgis.PyQt import uic, QtWidgets
from qgis.PyQt.QtCore import Qt, QSize
from qgis.PyQt.QtGui import QColor, QPainter, QPixmap, QIcon, QPalette
from qgis.PyQt.QtWidgets import (
    QToolButton, QWidget, QVBoxLayout, QHBoxLayout,
    QCheckBox, QPushButton, QLabel, QDoubleSpinBox, QSpinBox,
    QFrame, QSizePolicy
)

FORM_CLASS, _ = uic.loadUiType(os.path.join(
    os.path.dirname(__file__), 'quick_buffer_area_dialog_base.ui'))

# --------------- Arrow icon generation ---------------
_arrow_cache = {}


def _make_arrow_pixmap(direction, color="#555", size=8):
    """Generate a small triangle arrow pixmap (up or down)."""
    key = (direction, color, size)
    if key in _arrow_cache:
        return _arrow_cache[key]
    pix = QPixmap(size, size)
    pix.fill(QColor(0, 0, 0, 0))
    p = QPainter(pix)
    p.setRenderHint(QPainter.Antialiasing)
    p.setPen(Qt.NoPen)
    p.setBrush(QColor(color))
    from qgis.PyQt.QtGui import QPolygon
    from qgis.PyQt.QtCore import QPoint
    m = size
    half = m // 2
    if direction == "up":
        p.drawPolygon(QPolygon([
            QPoint(half, 1),
            QPoint(m - 1, m - 1),
            QPoint(1, m - 1),
        ]))
    else:
        p.drawPolygon(QPolygon([
            QPoint(1, 1),
            QPoint(m - 1, 1),
            QPoint(half, m - 1),
        ]))
    p.end()
    _arrow_cache[key] = pix
    return pix


def _ensure_arrow_images(plugin_dir):
    """Save arrow PNGs to icons dir (only once) for stylesheet use."""
    icon_dir = os.path.join(plugin_dir, "icons")
    if not os.path.exists(icon_dir):
        os.makedirs(icon_dir)
        
    up_path = os.path.join(icon_dir, "arrow_up.png")
    dn_path = os.path.join(icon_dir, "arrow_down.png")
    combo_path = os.path.join(icon_dir, "arrow_combo.png")
    if not os.path.exists(up_path):
        _make_arrow_pixmap("up", "#555", 8).save(up_path)
    if not os.path.exists(dn_path):
        _make_arrow_pixmap("down", "#555", 8).save(dn_path)
    if not os.path.exists(combo_path):
        _make_arrow_pixmap("down", "#666", 10).save(combo_path)
    return up_path, dn_path, combo_path


# --------------- Color swatch ---------------
def _color_icon(color, size=16):
    pix = QPixmap(size, size)
    pix.fill(QColor(0, 0, 0, 0))
    p = QPainter(pix)
    p.setRenderHint(QPainter.Antialiasing)
    p.setPen(QColor("#999"))
    p.setBrush(color)
    p.drawRoundedRect(1, 1, size - 2, size - 2, 2, 2)
    p.end()
    return QIcon(pix)


class QuickBufferAreaDialog(QtWidgets.QDialog, FORM_CLASS):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setupUi(self)
        self.advancedUsed = False
        self._outline_color = QColor("#e53935")
        self._fill_color = QColor("#1e88e5")
        self._plugin_dir = os.path.dirname(__file__)

        # Generate arrow PNGs for spinbox/combo styling
        self._arrow_up, self._arrow_dn, self._arrow_combo = _ensure_arrow_images(self._plugin_dir)

        # Configure combo: popup drops BELOW the field, limited height with scrollbar
        self.layerCombo.setMaxVisibleItems(8)
        self.layerCombo.setStyleSheet("QComboBox { combobox-popup: 0; }")

        # Set window icon
        icon_path = os.path.join(self._plugin_dir, 'icon.png')
        if os.path.exists(icon_path):
            self.setWindowIcon(QIcon(icon_path))

        # Add icons to labels for a modern look
        self._add_label_icons()

        self._build_advanced_section()
        self._apply_stylesheet()
        
        # Set fixed minimum width so it doesn't resize horizontally
        self.setMinimumWidth(400)

    def _add_label_icons(self):
        """Add small icons next to form labels using rich text."""
        icon_size = 14
        d = os.path.join(self._plugin_dir, "icons")
        if not os.path.exists(d):
            os.makedirs(d)

        # --- Generate layer icon PNG ---
        layer_path = os.path.join(d, "icon_layer.png")
        if not os.path.exists(layer_path):
            pix = QPixmap(icon_size, icon_size)
            pix.fill(QColor(0, 0, 0, 0))
            p = QPainter(pix)
            p.setRenderHint(QPainter.Antialiasing)
            p.setPen(QColor("#888"))
            p.setBrush(QColor("#c0c0c0"))
            p.drawRect(4, 1, 8, 7)
            p.setPen(QColor("#3a7bd5"))
            p.setBrush(QColor("#6db3f2"))
            p.drawRect(1, 5, 8, 7)
            p.end()
            pix.save(layer_path)

        # --- Generate ruler icon PNG ---
        ruler_path = os.path.join(d, "icon_ruler.png")
        if not os.path.exists(ruler_path):
            pix = QPixmap(icon_size, icon_size)
            pix.fill(QColor(0, 0, 0, 0))
            p = QPainter(pix)
            p.setRenderHint(QPainter.Antialiasing)
            p.setPen(QColor("#c0792a"))
            p.setBrush(QColor("#e8a33a"))
            p.drawRect(0, 3, 13, 7)
            p.setPen(QColor("#fff"))
            for x in [3, 6, 9, 12]:
                p.drawLine(x, 4, x, 7)
            p.end()
            pix.save(ruler_path)

        # Use forward slashes for Qt HTML img src
        lp = layer_path.replace("\\", "/")
        rp = ruler_path.replace("\\", "/")

        # Set rich text on existing labels (no layout manipulation)
        from qgis.PyQt.QtCore import Qt
        self.layerLabel.setTextFormat(Qt.RichText)
        self.layerLabel.setText(
            f'<img src="{lp}" width="{icon_size}" height="{icon_size}"> Camada')

        self.distanceLabel.setTextFormat(Qt.RichText)
        self.distanceLabel.setText(
            f'<img src="{rp}" width="{icon_size}" height="{icon_size}"> Distância (m)')

    # --- Color swatch helpers ---
    def _make_color_btn(self, text, color, parent):
        btn = QPushButton(parent)
        btn.setText(text)
        btn.setIcon(_color_icon(color))
        btn.setIconSize(QSize(14, 14))
        btn.setCursor(Qt.PointingHandCursor)
        return btn

    def update_outline_color_btn(self, color):
        self.outlineColorBtn.setIcon(_color_icon(color))

    def update_fill_color_btn(self, color):
        self.fillColorBtn.setIcon(_color_icon(color))

    # --- Build advanced section ---
    def _build_advanced_section(self):
        # Toggle button
        self.advancedToggle = QToolButton(self)
        self.advancedToggle.setToolButtonStyle(Qt.ToolButtonTextBesideIcon)
        self.advancedToggle.setArrowType(Qt.RightArrow)
        self.advancedToggle.setText(" Avançado")
        self.advancedToggle.setCheckable(True)
        self.advancedToggle.setChecked(False)
        self.advancedToggle.setAutoRaise(True)
        self.advancedToggle.setCursor(Qt.PointingHandCursor)
        self.advancedToggle.setSizePolicy(QSizePolicy.Minimum, QSizePolicy.Fixed)

        # Content (hidden)
        self.advancedContent = QWidget(self)
        self.advancedContent.setVisible(False)
        self.advancedContent.setObjectName("advancedContent")

        cl = QVBoxLayout(self.advancedContent)
        cl.setContentsMargins(2, 4, 2, 2)
        cl.setSpacing(4)

        # --- CONTORNO ---
        self.outlineEnabled = QCheckBox("Mostrar contorno", self.advancedContent)
        self.outlineEnabled.setChecked(True)
        self.outlineEnabled.setToolTip("Linha de contorno do buffer")
        cl.addWidget(self.outlineEnabled)

        self.outlineCard = QFrame(self.advancedContent)
        self.outlineCard.setObjectName("ctrlCard")
        orow = QHBoxLayout(self.outlineCard)
        orow.setContentsMargins(6, 4, 6, 4)
        orow.setSpacing(8)

        self.outlineColorBtn = self._make_color_btn("Cor", self._outline_color, self.outlineCard)
        self.outlineColorBtn.setToolTip("Cor do contorno")
        orow.addWidget(self.outlineColorBtn)
        orow.addStretch()
        orow.addWidget(QLabel("Espessura", self.outlineCard))

        self.outlineWidthSpin = QDoubleSpinBox(self.outlineCard)
        self.outlineWidthSpin.setRange(0.1, 10.0)
        self.outlineWidthSpin.setDecimals(1)
        self.outlineWidthSpin.setSingleStep(0.5)
        self.outlineWidthSpin.setValue(1.0)
        self.outlineWidthSpin.setSuffix(" px")
        self.outlineWidthSpin.setFixedWidth(80)
        orow.addWidget(self.outlineWidthSpin)
        cl.addWidget(self.outlineCard)

        # Separator
        sep = QFrame(self.advancedContent)
        sep.setFrameShape(QFrame.HLine)
        sep.setFrameShadow(QFrame.Sunken)
        sep.setFixedHeight(1)
        cl.addSpacing(2)
        cl.addWidget(sep)
        cl.addSpacing(2)

        # --- PREENCHIMENTO ---
        self.fillEnabled = QCheckBox("Preencher área", self.advancedContent)
        self.fillEnabled.setChecked(False)
        self.fillEnabled.setToolTip("Preenchimento da área do buffer")
        cl.addWidget(self.fillEnabled)

        self.fillCard = QFrame(self.advancedContent)
        self.fillCard.setObjectName("ctrlCard")
        frow = QHBoxLayout(self.fillCard)
        frow.setContentsMargins(6, 4, 6, 4)
        frow.setSpacing(8)

        self.fillColorBtn = self._make_color_btn("Cor", self._fill_color, self.fillCard)
        self.fillColorBtn.setToolTip("Cor do preenchimento")
        frow.addWidget(self.fillColorBtn)
        frow.addStretch()
        frow.addWidget(QLabel("Opacidade", self.fillCard))

        self.fillOpacitySpin = QSpinBox(self.fillCard)
        self.fillOpacitySpin.setRange(0, 100)
        self.fillOpacitySpin.setSingleStep(5)
        self.fillOpacitySpin.setValue(40)
        self.fillOpacitySpin.setSuffix(" %")
        self.fillOpacitySpin.setFixedWidth(80)
        frow.addWidget(self.fillOpacitySpin)
        cl.addWidget(self.fillCard)

        # Insert into main layout at index 1 (after form, before spacer)
        main = self.layout()
        main.insertWidget(1, self.advancedToggle)
        main.insertWidget(2, self.advancedContent)

        # Signals
        self.advancedToggle.toggled.connect(self._on_advanced_toggled)
        self.outlineEnabled.toggled.connect(self._on_outline_toggled)
        self.fillEnabled.toggled.connect(self._on_fill_toggled)
        self._on_outline_toggled(self.outlineEnabled.isChecked())
        self._on_fill_toggled(self.fillEnabled.isChecked())

    def _on_advanced_toggled(self, checked):
        self.advancedContent.setVisible(checked)
        self.advancedToggle.setArrowType(Qt.DownArrow if checked else Qt.RightArrow)
        if checked:
            self.advancedUsed = True
        # Only adjust height, width stays fixed
        self.setFixedWidth(self.width())
        self.adjustSize()
        self.setMinimumWidth(400)
        self.setMaximumWidth(16777215)  # reset max width

    def _on_outline_toggled(self, checked):
        self.outlineCard.setEnabled(checked)

    def _on_fill_toggled(self, checked):
        self.fillCard.setEnabled(checked)

    # --- Stylesheet ---
    def _apply_stylesheet(self):
        # Use forward slashes in paths for Qt stylesheet (works on all OS)
        arrow_up = self._arrow_up.replace("\\", "/")
        arrow_dn = self._arrow_dn.replace("\\", "/")
        arrow_combo = self._arrow_combo.replace("\\", "/")

        self.setStyleSheet(f"""
            QDialog {{
                font-family: "Segoe UI", sans-serif;
                font-size: 11px;
            }}
            QLabel {{ color: #333; }}

            /* Inputs (spinbox only, combobox uses native style) */
            QDoubleSpinBox, QSpinBox {{
                padding: 1px 4px;
                padding-right: 18px;
                border: 1px solid #c0c0c0;
                border-radius: 3px;
                background: #fff;
                color: #222;
                min-height: 18px;
            }}
            QDoubleSpinBox:hover, QSpinBox:hover {{
                border-color: #999;
            }}
            QDoubleSpinBox:focus, QSpinBox:focus {{
                border-color: #4a90d9;
            }}


            /* Spinbox buttons */
            QDoubleSpinBox::up-button, QSpinBox::up-button {{
                subcontrol-origin: border;
                subcontrol-position: top right;
                width: 20px;
                border-top: 1px solid #c0c0c0;
                border-right: 1px solid #c0c0c0;
                border-left: 1px solid #ccc;
                border-bottom: 1px solid #ddd;
                border-top-right-radius: 3px;
                background: transparent;
            }}
            QDoubleSpinBox::down-button, QSpinBox::down-button {{
                subcontrol-origin: border;
                subcontrol-position: bottom right;
                width: 20px;
                border-bottom: 1px solid #c0c0c0;
                border-right: 1px solid #c0c0c0;
                border-left: 1px solid #ccc;
                border-bottom-right-radius: 3px;
                background: transparent;
            }}
            QDoubleSpinBox::up-button:hover, QSpinBox::up-button:hover,
            QDoubleSpinBox::down-button:hover, QSpinBox::down-button:hover {{
                background: #eee;
            }}

            /* Arrow images */
            QDoubleSpinBox::up-arrow, QSpinBox::up-arrow {{
                image: url({arrow_up});
                width: 8px;
                height: 8px;
            }}
            QDoubleSpinBox::down-arrow, QSpinBox::down-arrow {{
                image: url({arrow_dn});
                width: 8px;
                height: 8px;
            }}

            /* Checkboxes */
            QCheckBox {{ spacing: 5px; color: #333; }}
            QCheckBox::indicator {{ width: 14px; height: 14px; }}

            /* Toggle button */
            QToolButton {{
                border: none;
                padding: 3px 6px;
                font-weight: 600;
                font-size: 11px;
                color: #555;
                border-radius: 3px;
            }}
            QToolButton:hover {{ background: #e4e4e4; color: #333; }}
            QToolButton:checked {{ background: #dde8f5; color: #2c6fbb; }}

            /* Control cards */
            #ctrlCard {{
                background: #f8f8f8;
                border: 1px solid #e0e0e0;
                border-radius: 4px;
            }}
            #ctrlCard:disabled {{ background: #f0f0f0; }}

            /* Buttons */
            QPushButton {{
                padding: 4px 14px;
                border: 1px solid #c0c0c0;
                border-radius: 4px;
                background: qlineargradient(x1: 0, y1: 0, x2: 0, y2: 1,
                                            stop: 0 #fff, stop: 1 #f0f0f0);
                color: #333;
                font-size: 11px;
                min-height: 20px;
            }}
            QPushButton:hover {{
                background: qlineargradient(x1: 0, y1: 0, x2: 0, y2: 1,
                                            stop: 0 #f5f5f5, stop: 1 #e8e8e8);
                border-color: #aaa;
            }}
            QPushButton:pressed {{
                background: #ddd;
                border-color: #999;
            }}

            /* OK / Cancel in dialog */
            QDialogButtonBox QPushButton {{
                min-width: 50px;
                padding: 2px 8px;
                font-weight: 600;
                font-size: 11px;
            }}

            /* OK button – accent blue */
            QDialogButtonBox QPushButton:first-child {{
                background: qlineargradient(x1: 0, y1: 0, x2: 0, y2: 1,
                                            stop: 0 #1a8fe6, stop: 1 #0078d7);
                border: 1px solid #005fa3;
                color: #fff;
            }}
            QDialogButtonBox QPushButton:first-child:hover {{
                background: qlineargradient(x1: 0, y1: 0, x2: 0, y2: 1,
                                            stop: 0 #2098ee, stop: 1 #0084e8);
                border-color: #006bb5;
            }}
            QDialogButtonBox QPushButton:first-child:pressed {{
                background: #005fa3;
                border-color: #004d85;
            }}
        """)
