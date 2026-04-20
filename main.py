from fastapi import Depends, FastAPI, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy import text
from sqlalchemy.orm import Session


from database import get_db


# fastapi 객체 생성
app = FastAPI()
# jinja2 템플릿 객체 생성 (templates 파일들이 어디에 있는지 알려야 한다.)
templates = Jinja2Templates(directory="templates")


@app.get("/", response_class=HTMLResponse)
def index(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="index.html",
        # 응답에 필요한 data 를 context 로 전달 할수 있다.
        context={
            "fortuneToday":"동쪽으로 가면 귀인을 만나요"
        }
    )


# get 방식 /post 요청 처리
@app.get("/post", response_class=HTMLResponse)
def getPosts(request: Request, db:Session = Depends(get_db)):
    # DB 에서 글목록을 가져오기 위한 sql 문 준비
    query = text("""
        SELECT num, writer, title, content, created_at
        FROM post
        ORDER BY num DESC
    """)
    # 글 목록을 얻어와서
    result = db.execute(query)
    posts = result.fetchall()
    # 응답하기
    return templates.TemplateResponse(
        request=request,
        name="post/list.html", # templates/post/list.html jinja2 를 해석한 결과를 응답
        context={
            "posts":posts
        }
    )

@app.get("/post/new", response_class=HTMLResponse)
def getNewPostForm(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="post/new-form.html",
        context={}
    )

@app.post("/post/new")
async def createNewPost(request: Request, db:Session = Depends(get_db)):
    form = await request.form()
    writer = form.get("writer")
    title = form.get("title")
    content = form.get("content")
    db.execute(text("INSERT INTO post (writer, title, content) VALUES (:writer, :title, :content)"), {"writer": writer, "title": title, "content": content})
    db.commit()
    # 저장후 목록 페이지로 리다이렉트
    return RedirectResponse(url="/post", status_code=303)


# post 방식 /post/delete/{num} 요청 처리 (글 삭제)
@app.post("/post/delete/{num}")
def deletePost(num: int, db: Session = Depends(get_db)):
    # 해당 글번호(num) 의 글을 삭제
    db.execute(text("DELETE FROM post WHERE num = :num"), {"num": num})
    db.commit()
    # 삭제후 목록 페이지로 리다이렉트
    return RedirectResponse(url="/post", status_code=303)