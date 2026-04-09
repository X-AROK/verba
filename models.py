from pydantic import BaseModel, ConfigDict, TypeAdapter


class SearchData(BaseModel):
    model_config = ConfigDict(extra="ignore")

    products: list["Product"]
    total: int


class Product(BaseModel):
    model_config = ConfigDict(extra="ignore")

    supplier: str
    supplierId: int
    id: int
    name: str
    pics: int
    nmFeedbacks: int
    nmReviewRating: float
    sizes: list["Size"]
    totalQuantity: int


class ProductWithDetail(Product):
    detail: "Detail"


DictOfDetailedProducts = TypeAdapter(dict[str, ProductWithDetail])


class Size(BaseModel):
    model_config = ConfigDict(extra="ignore")

    name: str
    price: "Price"


class Price(BaseModel):
    model_config = ConfigDict(extra="ignore")

    product: int


class Detail(BaseModel):
    model_config = ConfigDict(extra="ignore")

    busket: int = -1

    description: str | None = None
    grouped_options: list["GroupedOption"] | None = None
    options: list["KeyValue"]


class GroupedOption(BaseModel):
    model_config = ConfigDict(extra="ignore")

    group_name: str
    options: list["KeyValue"]
    sizes_table: "SizesTable | None" = None


class KeyValue(BaseModel):
    model_config = ConfigDict(extra="ignore")

    name: str
    value: str


class SizesTable(BaseModel):
    model_config = ConfigDict(extra="ignore")

    details_props: list[str]
    values: list["SizeValues"]


class SizeValues(BaseModel):
    tech_size: str
    details: list[str]
