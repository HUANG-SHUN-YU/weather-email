import requests as req
import time
import schedule
import smtplib
import email.message

def send_mail():
    content = get_weather()
    my_email = "your email"
    password = "your application password"
    to_email = "your email"
    
    msg = email.message.EmailMessage()
    msg["Subject"] = "氣象預報"
    msg["From"] = my_email
    msg["To"] = to_email
    msg.set_content(content)
    
    with smtplib.SMTP("smtp.gmail.com", 587) as smtp:
        smtp.ehlo()
        smtp.starttls()
        smtp.login(my_email, password)
        smtp.send_message(msg)
    print("已發送天氣預報")

def get_weather():
    params = {
        "Authorization":"CWA-23E11734-CAAC-4DFE-82FB-705DDC87A3B1",
        "locationName":"彰化縣",
        }
    
    res = req.get("https://opendata.cwa.gov.tw/api/v1/rest/datastore/F-C0032-001",params)
    
    wether = {}
    for i in range(0,5):
        name = res.json()["records"]["location"][0]["weatherElement"][i]["elementName"]
        value = res.json()["records"]["location"][0]["weatherElement"][i]["time"][0]["parameter"]["parameterName"]
        if name == "Wx":
            name = "Wx(天氣現象)"
        elif name == "MinT":
            name = "MinT(最低溫度)"
        elif name == "MaxT":
            name = "MaxT(最高溫度)"
        elif name == "CI":
            name = "CI(舒適度)"
        else:
            name = "PoP(降雨機率)"
        wether[name] = value
        
    wether["PoP(降雨機率)"] = int(wether["PoP(降雨機率)"])
    wether["MinT(最低溫度)"] = int(wether["MinT(最低溫度)"])
    
    if wether["PoP(降雨機率)"] > 80:
        vehicle = "高機率下雨，建議開車出門"
    elif wether["PoP(降雨機率)"] > 0:
        vehicle = "可能下雨，記得雨衣雨傘"
    else:
        vehicle = "不會下雨，騎車出門就行"
        
    if wether["MinT(最低溫度)"] < 15:
        cloth = "很冷，記得帶厚外套"
    elif wether["MinT(最低溫度)"] < 23:
        cloth = "小冷，記得帶薄外套"
    else:
        cloth = "天氣不錯，短袖就好"
        
    text = f"降雨機率:{wether['PoP(降雨機率)']}%\n最低溫度:{wether['MinT(最低溫度)']}度\n{vehicle} {cloth}"
    return text

schedule.every().day.at("17:16:00").do(send_mail)

while True:
    schedule.run_pending()
    time.sleep(1)
    