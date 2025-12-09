# edit date : 2024-04-26
# version : 1.9.0

from random import randint
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.select import Select
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from modules.selenium import *
from dotenv import load_dotenv
import os
import slack_sdk

import time
import webbrowser

# .env 파일 로드
load_dotenv()

chrome_path = 'C:/Program Files (x86)/Google/Chrome/Application/chrome.exe %s'

############# 자동 예매 원하는 설정 (.env 파일에서 로드) ##############

member_number = os.getenv('MEMBER_NUMBER') # 회원번호
password = os.getenv('PASSWORD') # 비밀번호
arrival = os.getenv('ARRIVAL') # 출발지
departure = os.getenv('DEPARTURE') # 도착지
standard_date = os.getenv('STANDARD_DATE') # 기준날짜 ex) 20221101
standard_time = os.getenv('STANDARD_TIME') # 기준 시간 ex) 00 - 22 // 2의 배수로 입력

"""
현재 페이지에 나타난 기차 몇번째 줄부터 몇번째 줄의 기차까지 조회할지 선택
"""
from_train_number = int(os.getenv('FROM_TRAIN_NUMBER', '1')) # 몇번째 기차부터 조회할지  min = 1, max = 10
to_train_number = int(os.getenv('TO_TRAIN_NUMBER', '10')) # 몇번째 기차까지 조회할지 min = from_train_number, max = 10

# Slack 설정
slack_token = os.getenv('SLACK_TOKEN')
slack_user_id = os.getenv('SLACK_USER_ID')
slack_channel = os.getenv('SLACK_CHANNEL', 'bot-test')

#################################################################

# Slack 메시지 전송 함수
def send_slack_notification(message):
    """Slack으로 알림 메시지 전송"""
    if not slack_token or not slack_user_id:
        print("Slack 설정이 없어 알림을 전송하지 않습니다.")
        return

    try:
        client = slack_sdk.WebClient(token=slack_token)
        slack_msg = f'<@{slack_user_id}> {message}'

        response = client.chat_postMessage(
            channel=slack_channel,
            text=slack_msg
        )
        print("Slack 알림 전송 완료")
    except Exception as e:
        print(f"Slack 알림 전송 실패: {e}")

reserved = False

print("--------------- Start SRT Macro ---------------")

# webdriver 파일의 경로 입력
# 같은 디렉토리에 있기 때문에 chromedriver.exe파일 이름만 써줌
print("selenium version : ", get_selenium_version())

# selenium 버전에 따른 webdriver 분기
v1, v2, v3 = get_selenium_version().split(".")
driver = webdriver.Chrome("chromedriver") if int(v1) < 4 else webdriver.Chrome()

# 이동을 원하는 페이지 주소 입력
driver.get('https://etk.srail.co.kr/cmc/01/selectLoginForm.do')
driver.implicitly_wait(15)
time.sleep(3)  # 페이지 로딩 대기

# 회원번호 매핑
driver.find_element(By.ID, 'srchDvNm01').send_keys(member_number)

# 비밀번호 매핑
driver.find_element(By.ID, 'hmpgPwdCphd01').send_keys(password)

time.sleep(1)  # 입력 후 대기

# 확인 버튼 클릭
driver.find_element(By.CLASS_NAME, "loginSubmit").click()

time.sleep(2)  # 로그인 처리 대기

driver.get('https://etk.srail.kr/hpg/hra/01/selectScheduleList.do')
driver.implicitly_wait(5)


# 출발지 입력
dep_stn = driver.find_element(By.ID, 'dptRsStnCdNm')
dep_stn.clear()
dep_stn.send_keys(arrival)

# 도착지 입력
arr_stn = driver.find_element(By.ID, 'arvRsStnCdNm')
arr_stn.clear()
arr_stn.send_keys(departure)

# 날짜 드롭다운 리스트 보이게
# elm_dptDt = driver.find_element(By.ID, "dptDt")
# driver.execute_script("arguments[0].setAttribute('style','display: True;)", elm_dptDt)

Select(driver.find_element(By.ID,"dptDt")).select_by_value(standard_date)

# 출발 시간
# eml_dptTm = driver.find_element(By.ID, "dptTm")
# driver.execute_script("arguments[0].setAttribbute('style','display:True;')", eml_dptTm)

Select(driver.find_element(By.ID, "dptTm")).select_by_visible_text(standard_time)

# 조회하기 버튼
driver.find_element(By.XPATH, "//input[@value='조회하기']").click()


train_list = driver.find_elements(By.CSS_SELECTOR, "#result-form > fieldset > \
div.tbl_wrap.th_thead > table > tbody > tr")

print(train_list)


while True: 
    try:
        for i in range(from_train_number, to_train_number + 1):
            standard_seat = driver.find_element(By.CSS_SELECTOR, f"#result-form > fieldset > div.tbl_wrap.th_thead > table > tbody > tr:nth-child({i}) > td:nth-child(7)").text

            if "예약하기" in standard_seat:
                print("예약 가능 클릭")
                driver.find_element(By.XPATH, f"/html/body/div[1]/div[4]/div/div[3]/div[1]/\
                form/fieldset/div[6]/table/tbody/tr[{i}]/td[7]/a/span").click()
                driver.implicitly_wait(3)

                if driver.find_elements(By.ID, 'isFalseGotoMain'):
                    reserved = True
                    print('예약 성공')
                    # Slack 알림 전송
                    success_msg = f'🎉 SRT 예약 성공!\n출발지: {arrival}\n도착지: {departure}\n날짜: {standard_date}\n시간: {standard_time}시'
                    send_slack_notification(success_msg)
                    webbrowser.get(chrome_path).open("https://etk.srail.kr/hpg/hra/02/selectReservationList.do?pageId=TK0102010000")
                    break

                else:
                    print("잔여석 없음. 다시 검색")
                    driver.back() #뒤로가기
                    driver.implicitly_wait(5)

            else :
                try:
                    standby_seat = driver.find_element(By.CSS_SELECTOR, f"#result-form > fieldset > div.tbl_wrap.th_thead > table > tbody > tr:nth-child({i}) > td:nth-child(8)").text

                    if "신청하기" in standby_seat:
                        print("예약 대기 신청")
                        driver.find_element(By.XPATH, f"/html/body/div[1]/div[4]/div/div[3]/div[1]/\
                        form/fieldset/div[6]/table/tbody/tr[{i}]/td[8]/a/span").click()
                        driver.implicitly_wait(3)

                        if driver.find_elements(By.ID, 'isFalseGotoMain'):
                            reserved = True
                            print('예약 대기 신청 성공')
                            # Slack 알림 전송
                            success_msg = f'✅ SRT 예약 대기 신청 성공!\n출발지: {arrival}\n도착지: {departure}\n날짜: {standard_date}\n시간: {standard_time}시'
                            send_slack_notification(success_msg)
                            webbrowser.get(chrome_path).open("https://etk.srail.kr/hpg/hra/02/selectReservationList.do?pageId=TK0102010000")
                            break

                        else:
                            print("예약 대기 신청 실패. 다시 검색")
                            driver.back() #뒤로가기
                            driver.implicitly_wait(5)

                except:
                    print("예약 대기 신청 불가")
                    pass


    except: 
        print('잔여석 조회 불가')
        pass
    
    if not reserved:
        try:
        # 다시 조회하기
            submit = driver.find_element(By.XPATH, "/html/body/div/div[4]/div/div[2]/form/fieldset/div[2]/input")
            driver.execute_script("arguments[0].click();", submit)
            print("새로고침")

        except: 
            print("잔여석 없음 #2. 초기화")
            driver.back() #뒤로가기
            driver.implicitly_wait(5)

            driver.refresh() #새로고침
            driver.implicitly_wait(5)
            pass

        # 2초 대기
        driver.implicitly_wait(10)
        time.sleep(2)

    else:
        time.sleep(1000)
        break







    

