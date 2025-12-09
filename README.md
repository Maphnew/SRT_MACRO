## SRT 자동예매 매크로

사용자가 원하는 시간, 출발지, 목적지 등을 입력해 자동으로 SRT 표를 예매해주는 프로그램입니다.<br/><br/><br/>

## 설치 및 설정

### 1. 필수 라이브러리 설치

Terminal에 다음 명령어를 입력하여 필요한 모듈을 설치합니다.

```bash
pip install selenium python-dotenv slack_sdk
```

> **참고**: `slack_sdk`는 Slack 알림 기능을 사용할 경우에만 필요합니다. Slack 알림을 사용하지 않는다면 설치하지 않아도 됩니다.

### 2. 환경 변수 설정

개인정보 보호를 위해 `.env` 파일을 사용합니다.

1. `.env.example` 파일을 복사하여 `.env` 파일 생성
   ```bash
   cp .env.example .env
   ```

2. `.env` 파일을 열고 본인의 정보로 수정
   ```
   MEMBER_NUMBER=0000000000
   PASSWORD=your_password
   ARRIVAL=수서
   DEPARTURE=동대구
   STANDARD_DATE=20230217
   STANDARD_TIME=16
   FROM_TRAIN_NUMBER=1
   TO_TRAIN_NUMBER=10

   # Slack 알림 (선택사항)
   SLACK_TOKEN=xoxb-your-slack-bot-token
   SLACK_USER_ID=U0XXXXXXXXX
   SLACK_CHANNEL=bot-test
   ```

### 3. 변수 설명

#### 필수 설정
- `MEMBER_NUMBER`: SRT 회원번호
- `PASSWORD`: 비밀번호
- `ARRIVAL`: 출발지
- `DEPARTURE`: 도착지
- `STANDARD_DATE`: 기준날짜 (예: 20230217)
- `STANDARD_TIME`: 기준 시간 (00 - 22, 2의 배수로 입력)
- `FROM_TRAIN_NUMBER`: 몇번째 기차부터 조회할지 (min = 1, max = 10)
- `TO_TRAIN_NUMBER`: 몇번째 기차까지 조회할지 (min = FROM_TRAIN_NUMBER, max = 10)

#### 선택 설정 (Slack 알림)
- `SLACK_TOKEN`: Slack Bot Token (xoxb-로 시작)
- `SLACK_USER_ID`: 알림을 받을 Slack 사용자 ID
- `SLACK_CHANNEL`: 메시지를 보낼 Slack 채널명

### 4. 프로그램 실행

```bash
python3 main.py
```

이후 자동으로 SRT 예매가 시작됩니다.

## 주의사항

- 같은 IP로 수많은 요청을 보냈을 때 SRT의 자체 보안툴에서 해당 IP를 차단하는 케이스가 감지되었습니다. 이러한 현상을 방지하기 위해 VPN 사용 환경을 권장합니다.
- Selenium 4.x 이상 버전에서는 ChromeDriver가 자동으로 관리됩니다. 별도로 chromedriver 파일을 다운받을 필요가 없습니다.
- Selenium 3.x 이하 버전을 사용할 경우, 반드시 본인이 사용하는 크롬 버전에 맞는 chromedriver.exe 파일을 다운받아 프로젝트 폴더에 넣어야 합니다.

## Slack 알림 설정 (선택사항)

예약 성공 시 Slack으로 알림을 받을 수 있습니다.

### Slack Bot 설정 방법

1. [Slack API](https://api.slack.com/apps)에서 새 앱 생성
2. **OAuth & Permissions**에서 다음 권한 추가:
   - `chat:write`
   - `channels:read`
3. **Install App**에서 워크스페이스에 앱 설치
4. **Bot User OAuth Token** 복사 (xoxb-로 시작)
5. `.env` 파일에 토큰과 사용자 ID, 채널명 입력

### 알림 메시지 예시
- 예약 성공: 🎉 SRT 예약 성공! (출발지, 도착지, 날짜, 시간 포함)
- 예약 대기 신청 성공: ✅ SRT 예약 대기 신청 성공!

Slack 설정이 없어도 프로그램은 정상적으로 작동하며, 알림만 전송되지 않습니다.

## 보안

- `.env` 파일은 개인정보가 포함되어 있으므로 **절대 Git에 커밋하지 마세요**.
- `.gitignore` 파일에 `.env`가 이미 추가되어 있어 실수로 커밋되는 것을 방지합니다.
- GitHub에 업로드할 때는 `.env.example` 파일만 포함되며, 실제 개인정보는 포함되지 않습니다.
- Slack Token도 민감한 정보이므로 절대 공개하지 마세요.