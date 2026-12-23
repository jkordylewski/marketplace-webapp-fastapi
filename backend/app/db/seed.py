from app.db.session import SessionLocal
from app.models.category import Category

CATEGORIES = [
    ("Electronics", "electronics"),
    ("Furniture", "furniture"),
    ("Vehicles", "vehicles"),
    ("Clothing & Accessories", "clothing-accessories"),
    ("Home & Garden", "home-garden"),
    ("Free Stuff", "free-stuff"),
    ("Sporting Goods", "sporting-goods"),
    ("Toys & Games", "toys-games"),
]


def seed_categories() -> None:
    db = SessionLocal()
    try:
        existing_slugs = {c.slug for c in db.query(Category).all()}
        for name, slug in CATEGORIES:
            if slug not in existing_slugs:
                db.add(Category(name=name, slug=slug))
        db.commit()
    finally:
        db.close()


if __name__ == "__main__":
    seed_categories()
    print("Categories seeded.")
