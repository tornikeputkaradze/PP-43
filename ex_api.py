from fastapi import FastAPI, HTTPException

app = FastAPI()


@app.get("/")
def home():
    return {"message": "ჩემი პირველი API მუშაობს!"}


@app.get("/about-me")
def about_me():
    return {
        "name": "თორნიკე",
        "city": "ბათუმი",
        "hobbies": ["პროგრამირება", "კითხვა", "ჭადრაკი"],
    }


# /square/abc-ის შედეგი: 422; loc = ["path", "number"];
# msg = "Input should be a valid integer, unable to parse string as an integer"
@app.get("/square/{number}")
def square(number: int):
    return {"number": number, "square": number * number}


@app.get("/is-even/{number}")
def is_even(number: int):
    return {"number": number, "is_even": number % 2 == 0}


GREETINGS = {"ka": "გამარჯობა", "en": "Hello", "de": "Hallo"}


@app.get("/greet")
def greet(name: str, lang: str = "ka"):
    if lang not in GREETINGS:
        raise HTTPException(
            status_code=400,
            detail=f"ენა '{lang}' არ არის მხარდაჭერილი",
        )
    return {"greeting": f"{GREETINGS[lang]}, {name}!"}
