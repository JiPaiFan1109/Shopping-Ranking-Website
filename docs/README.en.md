# GoodBuy · Product rankings

[中文](../README.md) · [Ranking query](../app/ranking.py) · [Tests](../tests/test_goodbuy.py)

Should a shirt with one five-star rating outrank a backpack with eight ratings averaging 4.875? GoodBuy lets shoppers switch between a raw average and a score that accounts for how many people voted.

![GoodBuy's sample catalogue, sorted by weighted score](images/ranking.png)

The sample contains 109 stars across 24 ratings. Each rated product starts with the equivalent of five votes at the site-wide average. The backpack scores **4.75**, ahead of the shirt at **4.62**. Sorting by raw average reverses that order.

```text
score = (sum of stars + 5 × global average) / (number of ratings + 5)
```

The [SQLAlchemy query](../app/ranking.py) aggregates ratings before joining products. Shop and search filters do not change the global average. Ties use voter count followed by product ID. Unrated items appear last. Five is a configurable design choice.

## From catalogue to review

- Merchants upload product photos, prices and descriptions. Pillow decodes the actual image and writes a resized WebP under a generated filename.
- A customer can update one rating per product and add several comments. Separate tables keep comments from affecting the score.
- Customers and merchants can stay signed in together in a single browser. Each route checks its own role. A guest can browse without an account.

![Product detail with score distribution and review form](images/review.png)

## Try it locally

Use Python 3.11 with an active virtual environment in the repository root.

```sh
python -m pip install -r requirements-dev.txt
python manage.py --demo
```

Open [localhost](http://127.0.0.1:5000). The UI is in Chinese. Switch from **口碑优先** (weighted) to **均分最高** (average). Select a product and choose **顾客登录** to use a sample shopper. **商家中心** opens the merchant area. Demo accounts and sample data are available only in demo mode.

Run `python manage.py` for a separate empty store or `python -m pytest -q` for isolated tests. This is a discovery and review project. Orders, payments and proof of purchase are outside its scope. See [engineering notes](engineering.md) for storage, dependencies and limitations.
