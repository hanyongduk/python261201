import sqlite3
import sys
from contextlib import closing
from pathlib import Path

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QAbstractItemView,
    QApplication,
    QFormLayout,
    QFrame,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)


if getattr(sys, "frozen", False):
    APP_DIRECTORY = Path(sys.executable).resolve().parent
else:
    APP_DIRECTORY = Path(__file__).resolve().parent
DATABASE_PATH = APP_DIRECTORY / "BicycleProducts.db"


class BicycleProductManager(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("자전거 용품 관리")
        self.resize(880, 700)
        self.setMinimumSize(720, 600)

        central_widget = QWidget(self)
        central_widget.setObjectName("centralWidget")
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout(central_widget)
        main_layout.setContentsMargins(28, 24, 28, 22)
        main_layout.setSpacing(16)

        hero_card = QFrame()
        hero_card.setObjectName("heroCard")
        hero_layout = QVBoxLayout(hero_card)
        hero_layout.setContentsMargins(22, 16, 22, 17)
        hero_layout.setSpacing(3)
        hero_subtitle = QLabel("RIDE GEAR  /  INVENTORY")
        hero_subtitle.setObjectName("heroSubtitle")
        hero_title = QLabel("자전거 용품 관리")
        hero_title.setObjectName("heroTitle")
        hero_layout.addWidget(hero_subtitle)
        hero_layout.addWidget(hero_title)
        main_layout.addWidget(hero_card)

        form_card = QFrame()
        form_card.setObjectName("formCard")
        form_card_layout = QVBoxLayout(form_card)
        form_card_layout.setContentsMargins(20, 17, 20, 18)
        form_card_layout.setSpacing(13)
        form_title = QLabel("용품 등록 / 편집")
        form_title.setObjectName("sectionTitle")
        form_card_layout.addWidget(form_title)

        form_layout = QFormLayout()
        form_layout.setHorizontalSpacing(18)
        form_layout.setVerticalSpacing(11)
        self.id_input = QLineEdit()
        self.id_input.setReadOnly(True)
        self.id_input.setPlaceholderText("목록에서 선택")
        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("예: 자전거 헬멧")
        self.price_input = QLineEdit()
        self.price_input.setPlaceholderText("원 단위 정수")
        form_layout.addRow("용품 ID:", self.id_input)
        form_layout.addRow("용품명:", self.name_input)
        form_layout.addRow("가격:", self.price_input)
        form_card_layout.addLayout(form_layout)

        button_layout = QHBoxLayout()
        button_layout.setSpacing(10)
        self.add_button = QPushButton("입력")
        self.add_button.setObjectName("primaryButton")
        self.update_button = QPushButton("수정")
        self.update_button.setObjectName("secondaryButton")
        self.delete_button = QPushButton("삭제")
        self.delete_button.setObjectName("dangerButton")
        self.search_button = QPushButton("검색")
        self.search_button.setObjectName("searchButton")
        for button in (
            self.add_button,
            self.update_button,
            self.delete_button,
            self.search_button,
        ):
            button_layout.addWidget(button)
        form_card_layout.addLayout(button_layout)
        main_layout.addWidget(form_card)

        table_card = QFrame()
        table_card.setObjectName("tableCard")
        table_card_layout = QVBoxLayout(table_card)
        table_card_layout.setContentsMargins(20, 17, 20, 17)
        table_card_layout.setSpacing(10)
        table_heading = QHBoxLayout()
        table_title = QLabel("용품 목록")
        table_title.setObjectName("sectionTitle")
        table_hint = QLabel("목록에서 항목을 선택하면 수정하거나 삭제할 수 있어요")
        table_hint.setObjectName("helperText")
        table_heading.addWidget(table_title)
        table_heading.addStretch()
        table_heading.addWidget(table_hint)
        table_card_layout.addLayout(table_heading)

        self.product_table = QTableWidget(0, 3)
        self.product_table.setHorizontalHeaderLabels(["ID", "용품명", "가격"])
        self.product_table.setSelectionBehavior(
            QAbstractItemView.SelectionBehavior.SelectRows
        )
        self.product_table.setSelectionMode(
            QAbstractItemView.SelectionMode.SingleSelection
        )
        self.product_table.setEditTriggers(
            QAbstractItemView.EditTrigger.NoEditTriggers
        )
        self.product_table.setAlternatingRowColors(True)
        self.product_table.setShowGrid(False)
        self.product_table.verticalHeader().setVisible(False)
        self.product_table.verticalHeader().setDefaultSectionSize(42)
        self.product_table.horizontalHeader().setFixedHeight(42)
        self.product_table.horizontalHeader().setSectionResizeMode(
            1, QHeaderView.ResizeMode.Stretch
        )
        self.product_table.horizontalHeader().setSectionResizeMode(
            0, QHeaderView.ResizeMode.ResizeToContents
        )
        self.product_table.horizontalHeader().setSectionResizeMode(
            2, QHeaderView.ResizeMode.ResizeToContents
        )
        table_card_layout.addWidget(self.product_table)
        main_layout.addWidget(table_card, stretch=1)

        self.setStyleSheet(
            """
            QMainWindow {
                background-color: #EDF4F3;
            }
            QWidget#centralWidget {
                background-color: #EDF4F3;
            }
            QFrame#heroCard {
                background-color: #123645;
                border: 1px solid #1A4B5B;
                border-radius: 16px;
            }
            QLabel#heroSubtitle {
                color: #82DEC0;
                font-size: 10px;
                font-weight: 700;
            }
            QLabel#heroTitle {
                color: #FFFFFF;
                font-size: 25px;
                font-weight: 700;
            }
            QFrame#formCard, QFrame#tableCard {
                background-color: #FFFFFF;
                border: 1px solid #DCE8E5;
                border-radius: 15px;
            }
            QLabel {
                color: #42616A;
                font-size: 13px;
            }
            QLabel#sectionTitle {
                color: #173D49;
                font-size: 16px;
                font-weight: 700;
            }
            QLabel#helperText {
                color: #82969B;
                font-size: 11px;
            }
            QLineEdit {
                background-color: #F7FAF9;
                border: 1px solid #D5E2DF;
                border-radius: 9px;
                color: #183B46;
                min-height: 20px;
                padding: 8px 11px;
                selection-background-color: #159B7D;
            }
            QLineEdit:focus {
                background-color: #FFFFFF;
                border: 1px solid #159B7D;
            }
            QLineEdit:read-only {
                background-color: #EEF3F3;
                color: #71858B;
            }
            QPushButton {
                border: none;
                border-radius: 9px;
                font-weight: 700;
                min-height: 20px;
                padding: 10px 12px;
            }
            QPushButton#primaryButton {
                background-color: #159B7D;
                color: #FFFFFF;
            }
            QPushButton#primaryButton:hover {
                background-color: #0F856B;
            }
            QPushButton#primaryButton:pressed {
                background-color: #0A6E59;
            }
            QPushButton#secondaryButton {
                background-color: #EAF2F1;
                color: #1B6159;
            }
            QPushButton#secondaryButton:hover {
                background-color: #DCEBE8;
            }
            QPushButton#dangerButton {
                background-color: #FFF0EE;
                color: #B6473E;
            }
            QPushButton#dangerButton:hover {
                background-color: #FCE1DD;
            }
            QPushButton#searchButton {
                background-color: #F2CB52;
                color: #263D3E;
            }
            QPushButton#searchButton:hover {
                background-color: #E7BA35;
            }
            QTableWidget {
                background-color: #FFFFFF;
                alternate-background-color: #F6FAF9;
                border: none;
                border-radius: 8px;
                color: #25434A;
                gridline-color: #EDF2F0;
                outline: none;
                selection-background-color: #D7F2EB;
                selection-color: #123B38;
            }
            QTableWidget::item {
                border-bottom: 1px solid #EEF2F1;
                padding: 8px;
            }
            QTableWidget::item:selected {
                background-color: #D7F2EB;
                color: #123B38;
            }
            QHeaderView::section {
                background-color: #EAF3F2;
                border: none;
                border-bottom: 2px solid #D9E7E4;
                color: #42616A;
                font-weight: 700;
                padding: 9px;
            }
            QStatusBar {
                background-color: #E6EFEE;
                color: #42616A;
            }
            QStatusBar::item {
                border: none;
            }
            """
        )

        self.add_button.clicked.connect(self.add_product)
        self.update_button.clicked.connect(self.update_product)
        self.delete_button.clicked.connect(self.delete_product)
        self.search_button.clicked.connect(self.search_products)
        self.product_table.cellClicked.connect(self.select_product)

        self._create_table()
        self.refresh_products()

    def _create_table(self) -> None:
        with closing(sqlite3.connect(DATABASE_PATH)) as connection:
            with connection:
                connection.execute(
                    """
                    CREATE TABLE IF NOT EXISTS MyProduct (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        name TEXT NOT NULL,
                        price INTEGER NOT NULL CHECK (price >= 0)
                    )
                    """
                )

    def _form_values(
        self, require_id: bool = False
    ) -> tuple[int | None, str, int] | None:
        product_id: int | None = None
        id_text = self.id_input.text().strip()
        if require_id:
            try:
                product_id = int(id_text)
            except ValueError:
                QMessageBox.warning(self, "입력 확인", "목록에서 수정할 용품을 선택해 주세요.")
                return None

        name = self.name_input.text().strip()
        if not name:
            QMessageBox.warning(self, "입력 확인", "용품명을 입력해 주세요.")
            return None

        try:
            price = int(self.price_input.text().strip())
        except ValueError:
            QMessageBox.warning(self, "입력 확인", "가격은 정수로 입력해 주세요.")
            return None

        if price < 0:
            QMessageBox.warning(self, "입력 확인", "가격은 0 이상이어야 합니다.")
            return None
        return product_id, name, price

    def add_product(self) -> None:
        values = self._form_values()
        if values is None:
            return
        _, name, price = values

        try:
            with closing(sqlite3.connect(DATABASE_PATH)) as connection:
                with connection:
                    connection.execute(
                        "INSERT INTO MyProduct (name, price) VALUES (?, ?)",
                        (name, price),
                    )
        except sqlite3.Error as error:
            QMessageBox.critical(self, "데이터베이스 오류", str(error))
            return

        self._clear_form()
        self.refresh_products()
        self.statusBar().showMessage("용품을 입력했습니다.", 3000)

    def update_product(self) -> None:
        values = self._form_values(require_id=True)
        if values is None:
            return
        product_id, name, price = values

        try:
            with closing(sqlite3.connect(DATABASE_PATH)) as connection:
                with connection:
                    cursor = connection.execute(
                        "UPDATE MyProduct SET name = ?, price = ? WHERE id = ?",
                        (name, price, product_id),
                    )
        except sqlite3.Error as error:
            QMessageBox.critical(self, "데이터베이스 오류", str(error))
            return

        if cursor.rowcount == 0:
            QMessageBox.information(self, "검색 결과", "해당 ID의 용품이 없습니다.")
            return
        self._clear_form()
        self.refresh_products()
        self.statusBar().showMessage("용품을 수정했습니다.", 3000)

    def delete_product(self) -> None:
        try:
            product_id = int(self.id_input.text().strip())
        except ValueError:
            QMessageBox.warning(self, "입력 확인", "목록에서 삭제할 용품을 선택해 주세요.")
            return

        try:
            with closing(sqlite3.connect(DATABASE_PATH)) as connection:
                with connection:
                    cursor = connection.execute(
                        "DELETE FROM MyProduct WHERE id = ?", (product_id,)
                    )
        except sqlite3.Error as error:
            QMessageBox.critical(self, "데이터베이스 오류", str(error))
            return

        self._clear_form()
        self.refresh_products()
        if cursor.rowcount == 0:
            QMessageBox.information(self, "검색 결과", "해당 ID의 용품이 없습니다.")
        else:
            self.statusBar().showMessage("용품을 삭제했습니다.", 3000)

    def search_products(self) -> None:
        name = self.name_input.text().strip()
        if name:
            query = (
                "SELECT id, name, price FROM MyProduct "
                "WHERE name LIKE ? ORDER BY id"
            )
            parameters = (f"%{name}%",)
        else:
            query = "SELECT id, name, price FROM MyProduct ORDER BY id"
            parameters = ()

        self.refresh_products(query, parameters)

    def refresh_products(
        self,
        query: str = "SELECT id, name, price FROM MyProduct ORDER BY id",
        parameters: tuple[int | str, ...] = (),
    ) -> None:
        try:
            with closing(sqlite3.connect(DATABASE_PATH)) as connection:
                rows = connection.execute(query, parameters).fetchall()
        except sqlite3.Error as error:
            QMessageBox.critical(self, "데이터베이스 오류", str(error))
            return

        self.product_table.setRowCount(len(rows))
        for row_index, (product_id, name, price) in enumerate(rows):
            id_item = QTableWidgetItem(str(product_id))
            id_item.setTextAlignment(
                Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter
            )
            price_item = QTableWidgetItem(f"{price:,}")
            price_item.setTextAlignment(
                Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter
            )
            self.product_table.setItem(row_index, 0, id_item)
            self.product_table.setItem(row_index, 1, QTableWidgetItem(name))
            self.product_table.setItem(row_index, 2, price_item)

    def select_product(self, row: int, column: int) -> None:
        if self.product_table.item(row, column) is None:
            return
        id_item = self.product_table.item(row, 0)
        name_item = self.product_table.item(row, 1)
        price_item = self.product_table.item(row, 2)
        if id_item is None or name_item is None or price_item is None:
            return

        self.id_input.setText(id_item.text())
        self.name_input.setText(name_item.text())
        self.price_input.setText(price_item.text().replace(",", ""))

    def _clear_form(self) -> None:
        self.id_input.clear()
        self.name_input.clear()
        self.price_input.clear()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = BicycleProductManager()
    window.show()
    sys.exit(app.exec())
