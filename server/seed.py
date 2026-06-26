from faker import Faker

from config import app, db
from models import User, Note

fake = Faker()

with app.app_context():
    print("Clearing database...")

    Note.query.delete()
    User.query.delete()

    print("Creating users...")

    user1 = User(username="alex")
    user1.password_hash = "password123"

    user2 = User(username="jordan")
    user2.password_hash = "password123"

    user3 = User(username="casey")
    user3.password_hash = "password123"

    db.session.add_all([user1, user2, user3])
    db.session.commit()

    print("Creating notes...")

    categories = ["work", "personal", "school", "ideas", "goals"]

    notes = []

    for user in [user1, user2, user3]:
        for _ in range(8):
            note = Note(
                title=fake.sentence(nb_words=4),
                content=fake.paragraph(nb_sentences=3),
                category=fake.random_element(elements=categories),
                user_id=user.id
            )
            notes.append(note)

    db.session.add_all(notes)
    db.session.commit()

    print("Database seeded successfully!")