import re
import sys
import time
from pathlib import Path
from typing import Any, Callable

from openpyxl import Workbook
import requests
from bs4 import BeautifulSoup
from PyQt6.QtCore import Qt, QThread, pyqtSignal
from PyQt6.QtWidgets import (
    QAbstractItemView,
    QApplication,
    QFileDialog,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QMainWindow,
    QMessageBox,
    QProgressBar,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)


# The supplied desktop market page is JavaScript-rendered; this is its KOSPI list API.
STOCK_LIST_API_URL = "https://m.stock.naver.com/api/stocks/marketValue/KOSPI"
STOCK_DETAIL_URL = "https://m.stock.naver.com/domestic/stock/{code}/total"
STOCK_COUNT = 200
PAGE_SIZE = 20
REQUEST_DELAY_SECONDS = 0.1
if getattr(sys, "frozen", False):
    APP_DIRECTORY = Path(sys.executable).resolve().parent
else:
    APP_DIRECTORY = Path(__file__).resolve().parent
OUTPUT_FILE = APP_DIRECTORY / "naver_result.xlsx"
STOCK_FIELDS = (
    "종목코드",
    "종목명",
    "현재가",
    "전일대비",
    "등락률(%)",
    "기준가",
    "시가",
    "고가",
    "저가",
    "거래량",
    "거래대금",
    "시가총액",
    "외인소진율",
    "PER",
    "EPS",
    "52주 최저",
    "52주 최고",
    "기준시각",
)


def fetch_top_kospi_stocks(session: requests.Session) -> list[dict[str, Any]]:
    """Fetch the 200 KOSPI stocks with the largest market capitalization."""
    stocks: list[dict[str, Any]] = []
    page_count = (STOCK_COUNT + PAGE_SIZE - 1) // PAGE_SIZE

    for page in range(1, page_count + 1):
        response = session.get(
            STOCK_LIST_API_URL,
            params={"page": page, "pageSize": PAGE_SIZE},
            timeout=15,
        )
        response.raise_for_status()
        payload = response.json()
        page_stocks = payload.get("stocks")
        if not isinstance(page_stocks, list):
            raise ValueError("네이버 응답에서 주식 목록을 찾을 수 없습니다.")

        stocks.extend(page_stocks)
        if len(page_stocks) < PAGE_SIZE:
            break
        time.sleep(REQUEST_DELAY_SECONDS)

    stocks = stocks[:STOCK_COUNT]
    if len(stocks) != STOCK_COUNT:
        raise RuntimeError(
            f"KOSPI 종목 {STOCK_COUNT}개를 요청했지만 {len(stocks)}개만 받았습니다."
        )
    return stocks


def parse_stock_details(html: bytes) -> dict[str, str]:
    """Parse quote details from a Naver stock page with BeautifulSoup."""
    soup = BeautifulSoup(html, "html.parser")
    details: dict[str, str] = {}

    for item in soup.select("li[class*='TotalInfoView_item']"):
        label = item.select_one("strong[class*='TotalInfoView_key']")
        value = item.select_one("span[class*='TotalInfoView_value']")
        if label is None or value is None:
            continue

        label_text = re.sub(
            r"\s*도움말\s*보기\s*", "", label.get_text(" ", strip=True)
        ).strip()
        details[label_text] = value.get_text(" ", strip=True)

    if not details:
        raise ValueError("종목 상세 페이지에서 시세 항목을 찾을 수 없습니다.")

    for key, selector in (
        ("52주 최저", "[class*='TotalInfoView_lowest']"),
        ("52주 최고", "[class*='TotalInfoView_highest']"),
    ):
        element = soup.select_one(selector)
        value = element.select_one("b") if element else None
        if value is not None:
            details[key] = value.get_text(" ", strip=True)

    return details


def scrape_kospi200(
    progress_callback: Callable[[int, int, str], None] | None = None,
) -> list[dict[str, str]]:
    session = requests.Session()
    session.headers.update({"User-Agent": "Mozilla/5.0"})
    stocks = fetch_top_kospi_stocks(session)
    results: list[dict[str, str]] = []

    for index, stock in enumerate(stocks, start=1):
        code = str(stock["itemCode"])
        response = session.get(
            STOCK_DETAIL_URL.format(code=code),
            timeout=15,
        )
        response.raise_for_status()
        details = parse_stock_details(response.content)

        results.append(
            {
                "종목코드": code,
                "종목명": str(stock["stockName"]),
                "현재가": str(stock.get("closePrice", "")),
                "전일대비": str(stock.get("compareToPreviousClosePrice", "")),
                "등락률(%)": str(stock.get("fluctuationsRatio", "")),
                "기준가": details.get("기준가", ""),
                "시가": details.get("시가", ""),
                "고가": details.get("고가", ""),
                "저가": details.get("저가", ""),
                "거래량": details.get("거래량", ""),
                "거래대금": details.get("거래대금", ""),
                "시가총액": details.get("시총", ""),
                "외인소진율": details.get("외인소진율", ""),
                "PER": details.get("PER", ""),
                "EPS": details.get("EPS", ""),
                "52주 최저": details.get("52주 최저", ""),
                "52주 최고": details.get("52주 최고", ""),
                "기준시각": str(stock.get("localTradedAt", "")),
            }
        )

        if progress_callback is not None:
            progress_callback(index, STOCK_COUNT, str(stock["stockName"]))
        elif index % PAGE_SIZE == 0:
            print(f"{index}/{STOCK_COUNT}개 종목 수집 완료")
        time.sleep(REQUEST_DELAY_SECONDS)

    return results


def save_to_excel(
    stocks: list[dict[str, str]], output_file: Path = OUTPUT_FILE
) -> None:
    if not stocks:
        raise ValueError("저장할 주식 데이터가 없습니다.")

    workbook = Workbook()
    worksheet = workbook.active
    worksheet.title = "KOSPI 200"
    worksheet.append(STOCK_FIELDS)
    for stock in stocks:
        worksheet.append([stock.get(field, "") for field in STOCK_FIELDS])
    worksheet.freeze_panes = "A2"
    worksheet.auto_filter.ref = worksheet.dimensions
    worksheet.column_dimensions["A"].width = 14
    workbook.save(output_file)


class ScrapeWorker(QThread):
    progress = pyqtSignal(int, int, str)
    completed = pyqtSignal(list)
    failed = pyqtSignal(str)

    def run(self) -> None:
        try:
            results = scrape_kospi200(self.progress.emit)
        except Exception as error:
            self.failed.emit(str(error))
            return
        self.completed.emit(results)


class Kospi200Window(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("KOSPI 200 종목 정보 수집")
        self.resize(1100, 720)
        self.setMinimumSize(800, 500)
        self.results: list[dict[str, str]] = []
        self.worker: ScrapeWorker | None = None

        central_widget = QWidget(self)
        layout = QVBoxLayout(central_widget)
        self.setCentralWidget(central_widget)

        heading = QLabel("KOSPI 200 종목 정보 수집")
        heading.setStyleSheet("font-size: 22px; font-weight: 700;")
        layout.addWidget(heading)

        controls = QHBoxLayout()
        self.start_button = QPushButton("크롤링 시작")
        self.save_button = QPushButton("Excel 다른 이름으로 저장")
        self.save_button.setEnabled(False)
        controls.addWidget(self.start_button)
        controls.addWidget(self.save_button)
        controls.addStretch()
        layout.addLayout(controls)

        self.status_label = QLabel(
            "크롤링을 시작하면 결과가 naver_result.xlsx 파일로 자동 저장됩니다."
        )
        layout.addWidget(self.status_label)

        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, STOCK_COUNT)
        self.progress_bar.setValue(0)
        layout.addWidget(self.progress_bar)

        self.table = QTableWidget(0, len(STOCK_FIELDS))
        self.table.setHorizontalHeaderLabels(STOCK_FIELDS)
        self.table.setEditTriggers(
            QAbstractItemView.EditTrigger.NoEditTriggers
        )
        self.table.setSelectionBehavior(
            QAbstractItemView.SelectionBehavior.SelectRows
        )
        self.table.setAlternatingRowColors(True)
        self.table.verticalHeader().setVisible(False)
        self.table.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.ResizeToContents
        )
        self.table.horizontalHeader().setSectionResizeMode(
            0, QHeaderView.ResizeMode.Interactive
        )
        self.table.setColumnWidth(0, 140)
        self.table.horizontalHeader().setStretchLastSection(True)
        layout.addWidget(self.table)

        self.start_button.clicked.connect(self.start_scraping)
        self.save_button.clicked.connect(self.save_excel_as)

    def start_scraping(self) -> None:
        if self.worker is not None:
            return

        self.start_button.setEnabled(False)
        self.save_button.setEnabled(False)
        self.progress_bar.setValue(0)
        self.table.setRowCount(0)
        self.results = []
        self.status_label.setText("종목 목록을 가져오는 중입니다...")

        self.worker = ScrapeWorker()
        self.worker.progress.connect(self.update_progress)
        self.worker.completed.connect(self.scraping_completed)
        self.worker.failed.connect(self.scraping_failed)
        self.worker.finished.connect(self.scraping_finished)
        self.worker.start()

    def update_progress(self, current: int, total: int, name: str) -> None:
        self.progress_bar.setMaximum(total)
        self.progress_bar.setValue(current)
        self.status_label.setText(f"{current}/{total}개 종목 수집 중: {name}")

    def scraping_completed(self, results: list[dict[str, str]]) -> None:
        self.results = results
        self.table.setRowCount(len(self.results))
        for row, stock in enumerate(self.results):
            for column, field in enumerate(STOCK_FIELDS):
                item = QTableWidgetItem(stock.get(field, ""))
                if column == 0:
                    item.setTextAlignment(
                        Qt.AlignmentFlag.AlignCenter
                        | Qt.AlignmentFlag.AlignVCenter
                    )
                self.table.setItem(row, column, item)

        try:
            save_to_excel(self.results)
        except OSError as error:
            self.save_button.setEnabled(True)
            self.status_label.setText("크롤링 완료, Excel 자동 저장에 실패했습니다.")
            QMessageBox.critical(
                self,
                "Excel 저장 오류",
                f"기본 Excel 파일을 저장하지 못했습니다.\n{error}",
            )
            return

        self.save_button.setEnabled(True)
        self.status_label.setText(
            f"{len(self.results)}개 종목 수집 및 저장 완료: {OUTPUT_FILE}"
        )

    def scraping_failed(self, message: str) -> None:
        self.status_label.setText("크롤링 중 오류가 발생했습니다.")
        QMessageBox.critical(self, "크롤링 오류", message)

    def scraping_finished(self) -> None:
        self.start_button.setEnabled(True)
        self.worker = None

    def save_excel_as(self) -> None:
        if not self.results:
            return

        file_name, _ = QFileDialog.getSaveFileName(
            self,
            "Excel 파일 저장",
            str(OUTPUT_FILE),
            "Excel 통합 문서 (*.xlsx)",
        )
        if not file_name:
            return

        output_file = Path(file_name)
        if output_file.suffix.lower() != ".xlsx":
            output_file = output_file.with_suffix(".xlsx")
        try:
            save_to_excel(self.results, output_file)
        except OSError as error:
            QMessageBox.critical(
                self,
                "Excel 저장 오류",
                f"파일을 저장하지 못했습니다.\n{error}",
            )
            return

        self.status_label.setText(f"Excel 파일 저장 완료: {output_file}")


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = Kospi200Window()
    window.show()
    sys.exit(app.exec())
