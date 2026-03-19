from fastapi_mail import FastMail, MessageSchema, ConnectionConfig
import os
from dotenv import load_dotenv

load_dotenv()

def str_to_bool(value: str) -> bool:
    return value.lower() == "true"

conf = ConnectionConfig(
    MAIL_USERNAME=os.getenv("MAIL_USERNAME"),
    MAIL_PASSWORD=os.getenv("MAIL_PASSWORD"),
    MAIL_FROM=os.getenv("MAIL_FROM"),
    MAIL_PORT=int(os.getenv("MAIL_PORT")),
    MAIL_SERVER=os.getenv("MAIL_SERVER"),
    MAIL_STARTTLS=str_to_bool(os.getenv("MAIL_STARTTLS", "True")),
    MAIL_SSL_TLS=str_to_bool(os.getenv("MAIL_SSL_TLS", "False")),
    USE_CREDENTIALS=True
)

async def send_email(email: str, content: str):
    message = MessageSchema(
        subject="Xác nhận yêu cầu đăng bài",
        recipients=[email],
        body=content,
        subtype="html"
    )

    fm = FastMail(conf)
    await fm.send_message(message)