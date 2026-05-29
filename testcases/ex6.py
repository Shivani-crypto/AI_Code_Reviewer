import smtplib

server = smtplib.SMTP("smtp.gmail.com", 587)
server.starttls()
server.login("shivanichittam666@gmail.com", "qfifnugkvgsukrhi")
server.sendmail("shivanichittam666@gmail.com", "truprojects13@gmail.com", "Hello")
server.quit()
print("sent mail")
