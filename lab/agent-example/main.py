from dotenv import load_dotenv
load_dotenv()
from fastapi import FastAPI
from pydantic import BaseModel
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types

from agents.weather_team.agent import root_agent


app = FastAPI(title="Weather AI API")

APP_NAME = "weather_team"

session_service = InMemorySessionService()

runner = Runner(
    app_name=APP_NAME,
    agent=root_agent,
    session_service=session_service,
)


class ChatRequest(BaseModel):
    message: str
    user_id: str = "default-user"
    session_id: str = "default-session"


@app.post("/ai")
async def chat(request: ChatRequest):
    session = await session_service.get_session(
        app_name=APP_NAME,
        user_id=request.user_id,
        session_id=request.session_id,
    )

    if session is None:
        await session_service.create_session(
            app_name=APP_NAME,
            user_id=request.user_id,
            session_id=request.session_id,
        )

    message = types.Content(
        role="user",
        parts=[
            types.Part(text=request.message)
        ],
    )

    response_text = ""

    async for event in runner.run_async(
        user_id=request.user_id,
        session_id=request.session_id,
        new_message=message,
    ):
        if event.is_final_response():
            if event.content and event.content.parts:
                response_text = event.content.parts[0].text

    return {
        "response": response_text,
        "user_id": request.user_id,
        "session_id": request.session_id,
    }