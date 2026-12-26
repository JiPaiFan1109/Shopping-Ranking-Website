"""One row per product. Text comments must never inflate the number of votes."""

from sqlalchemy import case, func, select

from .models import Rating, UploadProduct

PRIOR_VOTES = 5


def ranked_products(sort="rank"):
    votes = (
        select(
            Rating.product_id,
            func.count().label("n"),
            func.sum(Rating.stars).label("total"),
            func.avg(Rating.stars).label("average"),
        )
        .group_by(Rating.product_id)
        .subquery()
    )
    # Keep the prior global even when the catalogue is filtered by shop or keyword.
    global_average = select(func.avg(Rating.stars)).scalar_subquery()
    score = (votes.c.total + PRIOR_VOTES * global_average) / (votes.c.n + PRIOR_VOTES)
    count = func.coalesce(votes.c.n, 0)
    unrated = case((votes.c.n.is_(None), 1), else_=0)
    orders = {
        "rank": (unrated, score.desc(), count.desc()),
        "average": (unrated, votes.c.average.desc(), count.desc()),
        "new": (UploadProduct.id.desc(),),
        "price": (UploadProduct.price.asc(),),
    }
    return (
        select(
            UploadProduct, votes.c.average, count.label("votes"), score.label("score")
        )
        .outerjoin(votes, votes.c.product_id == UploadProduct.id)
        .order_by(*orders.get(sort, orders["rank"]), UploadProduct.id.asc())
    )
