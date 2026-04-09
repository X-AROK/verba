from pathlib import Path

from openpyxl import Workbook
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.table import Table, TableStyleInfo

from models import ProductWithDetail

HEADERS = [
    "Ссылка на товар",
    "Артикул",
    "Название",
    "Размеры и Цены",
    "Описание",
    "Ссылки на изображения",
    "Характеристики",
    "Название селлера",
    "Ссылка на селлера",
    "Размеры товара",
    "Остатки по товару",
    "Рейтинг",
    "Количество отзывов",
]


class ExcelDocument:
    def __init__(self, data: list[ProductWithDetail]):
        self.data = data

    def __enter__(self):
        self.__wb = Workbook()
        self.__ws = self.__wb.active

        return self

    def __exit__(self, exc_type, exc, tb):
        self.__wb.close()

    def generate(self):
        self.__ws.append(HEADERS)

        for product in self.data:
            row = self.__make_row(product)
            self.__ws.append(row)

        rows = len(self.data) + 1  # + header
        columns = len(HEADERS)
        self.__add_table(rows, columns)

    def save(self, fname: str | Path):
        self.__wb.save(fname)

    def __make_row(self, product: ProductWithDetail):
        link = f"https://www.wildberries.ru/catalog/{product.id}/detail.aspx"
        articul = str(product.id)
        name = product.name
        price = self.__get_price(product)
        desc = product.detail.description if product.detail.description else ""
        pics = self.__get_pics(product)
        options = self.__get_options(product)
        seller_name = product.supplier
        seller_url = f"https://www.wildberries.ru/seller/{product.supplierId}"
        sizes = self.__get_sizes(product)
        quantity = product.totalQuantity
        rating = product.nmReviewRating
        feedbacks = product.nmFeedbacks

        row = [
            link,
            articul,
            name,
            price,
            desc,
            pics,
            options,
            seller_name,
            seller_url,
            sizes,
            quantity,
            rating,
            feedbacks,
        ]

        return row

    def __get_price(self, product: ProductWithDetail):
        price = product.sizes[0].price.product / 100

        return f"{price:.2f}руб."

    def __get_sizes(self, product: ProductWithDetail):
        sizes = []

        for size in product.sizes:
            sizes.append(size.name)

        return ", ".join(sizes)

    def __get_pics(self, product: ProductWithDetail):
        busket = product.detail.busket
        vol = product.id // 100_000
        part = product.id // 1_000


        pic_urls: list[str] = []

        for i in range(1, product.pics + 1):
            url = f"https://basket-{busket:02}.wbbasket.ru/vol{vol}/part{part}/{product.id}/images/big/{i}.webp"
            pic_urls.append(url)

        return ", ".join(pic_urls)

    def __get_grouped_options(self, product: ProductWithDetail):
        options_str = ""

        for group in product.detail.grouped_options:
            options_str += f"{group.group_name}\n"

            for option in group.options:
                options_str += f"{option.name}: {option.value}\n"

        return options_str

    def __get_options(self, product: ProductWithDetail):
        if product.detail.grouped_options is not None:
            return self.__get_grouped_options(product)

        options_str = ""

        for option in product.detail.options:
            options_str += f"{option.name}: {option.value}\n"

        return options_str

    def __add_table(self, rows: int, columns: int):
        table = Table(
            displayName="WbParsing",
            ref=f"A1:{get_column_letter(columns)}{rows + 1}",
        )

        style = TableStyleInfo(
            name="TableStyleMedium9",
            showFirstColumn=False,
            showLastColumn=False,
            showRowStripes=True,
            showColumnStripes=False,
        )
        table.tableStyleInfo = style

        self.__ws.add_table(table)
