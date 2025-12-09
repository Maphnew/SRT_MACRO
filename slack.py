import slack_sdk
from dotenv import load_dotenv
import os

# .env 파일 로드
load_dotenv()

# 환경 변수에서 설정 읽기
slack_token = os.getenv('SLACK_TOKEN')
user_id = os.getenv('SLACK_USER_ID')
channel = os.getenv('SLACK_CHANNEL', 'bot-test')

if not slack_token or not user_id:
    print("에러: .env 파일에 SLACK_TOKEN과 SLACK_USER_ID를 설정해주세요.")
    exit(1)

client = slack_sdk.WebClient(token=slack_token)

slack_msg = f'<@{user_id}> 파이썬 슬랙 메시지 전송 테스트'

response = client.chat_postMessage(
    channel=channel,
    text=slack_msg
)

print(f"메시지 전송 완료! (채널: {channel})")