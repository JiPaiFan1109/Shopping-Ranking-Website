"""An opt-in catalogue for the separate local demo database."""

from datetime import timedelta

from sqlalchemy import select

from . import db
from .models import Comment, Customer, Merchant, Rating, UploadProduct, User, utcnow

DEMO_MERCHANT = "山间行旅"
DEMO_CUSTOMER = "林晓"

SAMPLES = [
    (
        "远行轻量双肩包",
        269,
        0,
        "钴蓝色防泼水面料，前袋收纳钥匙和耳机。主仓可放下 14 英寸笔记本电脑。",
        [5, 5, 5, 4, 5, 5, 5, 5],
    ),
    (
        "复古麂皮慢跑鞋",
        399,
        1,
        "米杏色鞋面拼接透气网布，内侧加厚衬垫，适合日常步行。",
        [5, 4, 5, 5, 4, 5],
    ),
    (
        "原色帆布托特包",
        159,
        2,
        "厚帆布搭配棕色提手，平底设计让书本和杂志能竖直摆放。",
        [5, 4, 4, 5],
    ),
    ("苔绿工装衬衫", 329, 1, "落肩版型，双侧翻盖口袋，适合春秋季叠穿。", [5]),
    (
        "深海棉质棒球帽",
        99,
        2,
        "水洗斜纹棉布，背面配有可调节的金属搭扣。",
        [4, 4, 4, 3, 4],
    ),
    (
        "山野随行保温瓶",
        119,
        0,
        "橘色哑光瓶身，带便携提环和可拆洗的旋盖，容量 500 毫升。",
        [],
    ),
]

REVIEWS = [
    "装进电脑和水杯之后还有空间，前袋刚好能收下充电线。通勤一周，肩带没有勒肩。",
    "鞋底比想象中软，穿去逛了一整天展。浅色鞋面需要经常打理。",
    "可以平放一本 A4 大小的画册，包底也很稳。",
    "颜色接近照片，里面加一件薄卫衣刚刚好。",
    "帽檐弧度合适，调节扣有点紧。",
]


def seed_demo():
    if db.session.scalar(select(User.id).limit(1)) is not None:
        return
    shops = [
        User(username=name, password_hash="!", is_customer=False)
        for name in (DEMO_MERCHANT, "岸线制衣", "日常研究所")
    ]
    customers = [
        User(username=name, password_hash="!", is_customer=True)
        for name in (
            "于舟",
            "陈果",
            "夏青",
            "后海",
            "木木",
            "阿黎",
            "唐雪",
            "光年",
            DEMO_CUSTOMER,
        )
    ]
    db.session.add_all(shops + customers)
    db.session.flush()
    db.session.add_all(Merchant(merchantId=str(u.id)) for u in shops)
    db.session.add_all(Customer(customerId=str(u.id)) for u in customers)
    for i, (name, price, shop, description, ratings) in enumerate(SAMPLES):
        item = UploadProduct(
            productPhoto=f"sample:{i}",
            productName=name,
            price=price,
            merchantId=shops[shop].id,
            description=description,
        )
        db.session.add(item)
        db.session.flush()
        for index, stars in enumerate(ratings):
            db.session.add(
                Rating(user_id=customers[index].id, product_id=item.id, stars=stars)
            )
        if i < len(REVIEWS):
            db.session.add(
                Comment(
                    user_id=customers[0].id,
                    product_id=item.id,
                    body=REVIEWS[i],
                    timestamp=utcnow() - timedelta(hours=i + 2),
                )
            )
        if i == 0:
            for j, body in enumerate(
                ("背板有支撑，空包也能立住。", "小雨里走了十分钟，里面的书是干的。")
            ):
                db.session.add(
                    Comment(
                        user_id=customers[j + 1].id,
                        product_id=item.id,
                        body=body,
                        timestamp=utcnow() - timedelta(days=j + 1),
                    )
                )
    db.session.commit()
