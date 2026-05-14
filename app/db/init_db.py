from app.db.database import Base, engine

# import ALL models here (VERY IMPORTANT)
from app.models.users import User
from app.models.post import Post
from app.models.comment import Comment  # لو موجود

def init_db():
    Base.metadata.create_all(bind=engine)#KANET MAWGODA FL MAIN HATHA HENA A7SN KA ACCESSES