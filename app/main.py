from fastapi import FastAPI, HTTPException, Depends
from sqlalchemy.orm import Session
from app.models import PostCreate, PostUpdate
from app.database import PostModel, get_db
from datetime import datetime
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
load_dotenv()

app = FastAPI()


# CORS Middleware to allow frontend (port 5173) to communicate with backend (port 8000)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.post("/api/posts/")
def create_post(post: PostCreate, db: Session = Depends(get_db)):
    db_post = PostModel(
        title=post.title,
        content=post.content,
        status=post.status,
    )
    db.add(db_post)
    db.commit()
    db.refresh(db_post)
    return db_post


@app.post("/api/posts/{id}/publish")
def publish_post(id:str, db: Session = Depends(get_db)):
    db_post= db.query(PostModel).filter(PostModel.id == id ).first()
    if not db_post:
        raise HTTPException(status_code=404, detail="post not found")
    db_post.status = "published"
    db_post.updated_at = datetime.utcnow()
    db.commit()
    db.refresh(db_post)
    return db_post

@app.post("/api/ai/generate")
async def ai_generate(request: dict):
    try:
        import os
        import httpx

        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            raise HTTPException(status_code=500, detail="GEMINI_API_KEY not set in .env")

        text = request.get("text", "")
        action = request.get("action", "summary")

        if action == "summary":
            prompt = f"""You are an expert editor. Summarize the following content clearly and concisely.

Rules:
- Preserve key ideas.
- Do not add new information.
- Do not explain what you are doing.
- Output only the summary.
- The summary must be at least 500 words.
- Expand on key points with detailed explanations.

Content:

{text}"""
        else:
            prompt = f"""You are a professional copy editor.

Correct grammar, spelling, and sentence clarity in the following text.

Rules:
- Do not change the meaning.
- Do not add new information.
- Keep original formatting and paragraph structure.
- If the text is already correct, return it unchanged.
- Output only the corrected text.

Content:

{text}"""

        url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={api_key}"

        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(url, json={
                "contents": [{"parts": [{"text": prompt}]}]
            })

        data = response.json()
        result_text = data["candidates"][0]["content"]["parts"][0]["text"]
        return {"result": result_text}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"AI generation failed: {str(e)}")


@app.patch("/api/posts/{id}")
def update_post(id: str, post: PostUpdate, db: Session = Depends(get_db)):
    db_post = db.query(PostModel).filter(PostModel.id == id).first()
    if not db_post:
        raise HTTPException(status_code=404, detail="Post not found")
    
    update_data = post.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_post, key, value)
    
    db_post.updated_at = datetime.utcnow()
    db.commit()
    db.refresh(db_post)
    return db_post
@app.get("/api/posts/{id}")
def get_post(id: str, db: Session = Depends(get_db)):
    db_post = db.query(PostModel).filter(PostModel.id == id).first()
    if not db_post:
        raise HTTPException(status_code=404, detail="Post not found")
    return db_post
@app.get("/api/posts/")
def list_posts(db: Session = Depends(get_db)):
    return db.query(PostModel).all()

@app.delete("/api/posts/{id}")
def delete_post(id: str, db: Session = Depends(get_db)):
    db_post = db.query(PostModel).filter(PostModel.id == id).first()
    if not db_post:
        raise HTTPException(status_code=404, detail="Post not found")
    db.delete(db_post)
    db.commit()
    return {"detail": "Post deleted"}