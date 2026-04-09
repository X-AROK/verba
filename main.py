from parser import WildberriesParser

from excel import ExcelDocument

def main():
    try:
        print("Парсинг WB")
        with WildberriesParser(
            "пальто из натуральной шерсти", 10000, 4.5, 15000203 # 15000203 - Изготовитель Россия
        ) as parser:
            data = parser.search()

        print("Генерация excel")
        with ExcelDocument(data) as doc:
            doc.generate()
            doc.save("parsing.xlsx")
    except Exception as e:
        print(e)


if __name__ == "__main__":
    main()
