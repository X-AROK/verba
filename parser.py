import json
from pathlib import Path

from curl_cffi import requests

from constants import COOKIES, HEADERS
from models import DictOfDetailedProducts, ProductWithDetail, SearchData


class BusketError(Exception): ...


class WildberriesParser:
    __busket_cache_file: Path = Path("busket_cache.json")
    __products_cache_file: Path = Path("products_cache.json")

    def __init__(self, query: str, max_price: int, min_rating: float, country_id: int):
        self.query = query
        self.max_price = max_price
        self.min_rating = min_rating
        self.country_id = country_id

    def __enter__(self):
        self.session = requests.Session()
        self.__check_cookies()
        self.__load_busket_cache()
        self.__load_product_cache()

        return self

    def __exit__(self, exc_type, exc, tb):
        self.session.close()
        self.__save_busket_cache()
        self.__save_product_cache()

    def __check_cookies(self):
        res = self.session.get(
            "https://www.wildberries.ru", cookies=COOKIES, headers=HEADERS
        )
        if res.status_code != 200:
            raise Exception("Auth is expired. Change COOKIES in constants.py")
        
    def __load_busket_cache(self):
        if not self.__busket_cache_file.exists():
            self.__busket_cache: dict[str, int] = {}
            return

        with self.__busket_cache_file.open("r") as f:
            self.__busket_cache: dict[str, int] = json.load(f)

    def __load_product_cache(self):
        if not self.__products_cache_file.exists():
            self.__product_cache: dict[str, ProductWithDetail] = {}
            return

        with self.__products_cache_file.open("rb") as f:
            self.__product_cache: dict[str, ProductWithDetail] = (
                DictOfDetailedProducts.validate_json(f.read())
            )

    def __save_busket_cache(self):
        with self.__busket_cache_file.open("w+") as f:
            json.dump(self.__busket_cache, f)

    def __save_product_cache(self):
        with self.__products_cache_file.open("wb+") as f:
            f.write(DictOfDetailedProducts.dump_json(self.__product_cache))

    def search(self):
        per_page = 100
        page = 1
        total = 101

        params = {
            "ab_daily_autotest": "test_group3",
            "appType": "1",
            "curr": "rub",
            "dest": "1259570991",
            "f14177451": self.country_id,
            "hide_vflags": "4294967296",
            "inheritFilters": "false",
            "lang": "ru",
            "meta_charcs": "false",
            "page": page,
            "priceU": f"0;{self.max_price * 100}",
            "query": self.query,
            "resultset": "catalog",
            "sort": "rate",
            "spp": 30,
            "suppressSpellcheck": "false",
        }

        min_rating_reached = False
        products: list[ProductWithDetail] = []

        try:
            while page * per_page < total and not min_rating_reached:
                params["page"] = page
                print(f"Страница: {page} | Всего товаров: {total}")
                res = self.session.get(
                    "https://www.wildberries.ru/__internal/u-search/exactmatch/ru/common/v18/search",
                    params=params,
                    headers=HEADERS,
                    cookies=COOKIES,
                )
                data = SearchData.model_validate(res.json())

                for product in data.products:
                    if product.nmReviewRating < self.min_rating:
                        min_rating_reached = True
                        break

                    if str(product.id) in self.__product_cache:
                        products.append(self.__product_cache[str(product.id)])
                        continue

                    detail, busket = self.get_detail_force(product.id)
                    detailed_product = ProductWithDetail(
                        **product.model_dump(), detail=detail
                    )
                    detailed_product.detail.busket = busket
                    products.append(detailed_product)
                    self.__product_cache[str(product.id)] = detailed_product

                total = data.total
                page += 1
        except Exception as e:
            print(e)

        return products

    def get_detail_force(self, id: int):
        vol = str(id // 100_000)
        if vol in self.__busket_cache:
            return self.get_detail(self.__busket_cache[vol], id)

        for busket in range(1, 50):
            try:
                detail = self.get_detail(busket, id)
                self.__busket_cache[vol] = busket
                return detail
            except BusketError:
                continue

        raise Exception(f"Busket for id {id} not found")

    def get_detail(self, busket: int, id: int):
        vol = str(id // 100_000)
        part = id // 1_000
        url = f"https://basket-{busket:02}.wbbasket.ru/vol{vol}/part{part}/{id}/info/ru/card.json"

        res = self.session.get(
            url,
            headers=HEADERS,
        )
        if res.status_code != 200:
            raise BusketError()

        return res.json(), busket
