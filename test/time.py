from datetime import datetime
import time

now = datetime.now().timestamp()

time.sleep(3) 

now1 = datetime.now().timestamp()
print(now1 - now)