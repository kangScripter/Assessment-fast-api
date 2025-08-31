from fastapi import FastAPI, HTTPException, Depends
from sqlmodel import Session, select
from typing import List
from models import User, UserCreate, UserRead
from config import get_engine
import redis
import json
from fastapi import Query

from models import Post, PostCreate, PostRead
from datetime import datetime
from fastapi import Query



redis_client = redis.Redis(host='localhost', port=6379, db=0, decode_responses=True)


app = FastAPI()


from sqlmodel import SQLModel

@app.on_event("startup")
def on_startup():
    engine = get_engine()
    SQLModel.metadata.create_all(engine)

def get_session():
    engine = get_engine()
    with Session(engine) as session:
        yield session





@app.post("/users", response_model=UserRead)
def create_user(user: UserCreate, session: Session = Depends(get_session)):
  
    existing_user = session.exec(select(User).where(User.email == user.email)).first()
    if existing_user:
        raise HTTPException(status_code=400, detail="Email already exists")
    db_user = User.from_orm(user)
    session.add(db_user)
    session.commit()
    session.refresh(db_user)
    redis_client.delete("users:all") 
    return db_user





@app.get("/users", response_model=List[UserRead])
def read_users(
    limit: int = Query(10, ge=1, le=100),
    offset: int = Query(0, ge=0),
    session: Session = Depends(get_session)
):
    cache_key = f"users:all:{limit}:{offset}"
    cached_users = redis_client.get(cache_key)
    if cached_users:
        users = [UserRead(**user) for user in json.loads(cached_users)]
        return users
    users = session.exec(select(User).offset(offset).limit(limit)).all()
    
    def serialize_user(user):
        data = user.dict()
        if isinstance(data.get("created_at"), datetime):
            data["created_at"] = data["created_at"].isoformat()
        return data
    users_serialized = [serialize_user(user) for user in users]
    redis_client.setex(cache_key, 60, json.dumps(users_serialized))  # Cache for 60 seconds
    return users



@app.get("/users/search", response_model=List[UserRead])
def search_users(
    name: str = Query(None),
    created_after: datetime = Query(None),
    session: Session = Depends(get_session)
):
    query = select(User)
    if name:
        query = query.where(User.name.ilike(f"%{name}%"))
    if created_after:
        query = query.where(User.created_at > created_after)
    users = session.exec(query).all()
    return users



@app.get("/users/stats")
def user_stats(session: Session = Depends(get_session)):
    users = session.exec(select(User)).all()
    total_users = len(users)
    now = datetime.utcnow()
    last_7_days = [u for u in users if (now - u.created_at).days < 7]
    num_last_7_days = len(last_7_days)

    domain_counts = {}
    for u in users:
        domain = u.email.split('@')[-1] if '@' in u.email else None
        if domain:
            domain_counts[domain] = domain_counts.get(domain, 0) + 1
    return {
        "total_users": total_users,
        "users_last_7_days": num_last_7_days,
        "users_by_domain": domain_counts
    }


@app.get("/users/{id}", response_model=UserRead)
def read_user(id: int, session: Session = Depends(get_session)):
    user = session.get(User, id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user




@app.put("/users/{id}", response_model=UserRead)
def update_user(id: int, user: UserRead, session: Session = Depends(get_session)):
    db_user = session.get(User, id)
    if not db_user:
        raise HTTPException(status_code=404, detail="User not found")
    user_data = user.dict(exclude_unset=True)
    for key, value in user_data.items():
        setattr(db_user, key, value)
    session.add(db_user)
    session.commit()
    session.refresh(db_user)
    redis_client.delete("users:all")  
    return db_user




@app.delete("/users/{id}")
def delete_user(id: int, session: Session = Depends(get_session)):
    user = session.get(User, id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    session.delete(user)
    session.commit()
    redis_client.delete("users:all") 
    return {"ok": True}



@app.get("/users/search", response_model=List[UserRead])
def search_users(
    name: str = Query(None),
    
    session: Session = Depends(get_session)
):
    query = select(User)
    if name:
        query = query.where(User.name.ilike(f"%{name}%"))
  
    users = session.exec(query).all()
    return users

@app.get("/users/stats")
def user_stats(session: Session = Depends(get_session)):
    users = session.exec(select(User)).all()
    total_users = len(users)
    now = datetime.utcnow()
    last_7_days = [u for u in users if (now - u.created_at).days < 7]
    num_last_7_days = len(last_7_days)
    # Group by domain
    domain_counts = {}
    for u in users:
        domain = u.email.split('@')[-1] if '@' in u.email else None
        if domain:
            domain_counts[domain] = domain_counts.get(domain, 0) + 1
    return {
        "total_users": total_users,
        "users_last_7_days": num_last_7_days,
        "users_by_domain": domain_counts
    }


@app.post("/posts", response_model=PostRead)
def create_post(post: PostCreate, session: Session = Depends(get_session)):
   
    user = session.get(User, post.user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    db_post = Post.from_orm(post)
    session.add(db_post)
    session.commit()
    session.refresh(db_post)
    return db_post


@app.get("/posts", response_model=List[PostRead])
def get_posts(user_id: int = Query(None), session: Session = Depends(get_session)):
    query = select(Post)
    if user_id:
        query = query.where(Post.user_id == user_id)
    posts = session.exec(query).all()
    return posts


@app.get("/posts/stats")
def posts_stats(session: Session = Depends(get_session)):
    posts = session.exec(select(Post)).all()
    user_post_counts = {}
    for post in posts:
        user_post_counts[post.user_id] = user_post_counts.get(post.user_id, 0) + 1
    return {"posts_per_user": user_post_counts}

