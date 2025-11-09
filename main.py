from machine import UART, Pin, PWM
import time
import random
import network
import socket
import select

SSID = "PingPongAP"
PASSWORD = "12P1ngP0ng21"
STATIC_IP = "192.168.4.1"
SUBNET_MASK = "255.255.255.0"
GATEWAY = "192.168.4.1"
ap = network.WLAN(network.AP_IF)
ap.config(essid=SSID, password=PASSWORD)
ap.ifconfig((STATIC_IP, SUBNET_MASK, GATEWAY, GATEWAY))
ap.active(True)
udp_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
udp_socket.bind((STATIC_IP, 1234))
SDI = Pin(14, Pin.OUT)   
SCLK = Pin(15, Pin.OUT)
LOAD = Pin(13, Pin.OUT)
red_led = Pin(28, Pin.OUT)
yellow_led = Pin(5, Pin.OUT)
red_button = Pin(26, Pin.IN, Pin.PULL_UP)
yellow_button = Pin(7, Pin.IN, Pin.PULL_UP)
pwm = PWM(Pin(9))

digits = [
    0b11000000, # 0
    0b11111001, # 1
    0b10100100, # 2
    0b10110000, # 3
    0b10011001, # 4
    0b10010010, # 5
    0b10000010, # 6
    0b11111000, # 7
    0b10000000, # 8
    0b10010000  # 9
]

score_red = 0
score_yellow = 0
serving_team = random.choice(['red', 'yellow'])
game_over = False
deuce = False

cooldown_active = False
cooldown_time = 1000

def play_tone(frequency, duration):
    if frequency == 0:
        pwm.duty_u16(0)
    else:
        pwm.freq(frequency)
        pwm.duty_u16(200)
    time.sleep(duration)
    pwm.duty_u16(0) 

def play_melody():
    melody = [
        (262, 0.25),  # C4
        (392, 0.25),  # G4
    ]
    
    for note, duration in melody:
        play_tone(note, duration)
    
def play_melody_backwards():
    melody = [
        (392, 0.25),  # G4
        (262, 0.25),  # C4
    ]

    for note, duration in melody:
        play_tone(note, duration)
        
def send_byte(data):
    for i in range(8):
        SCLK.off()
        SDI.value((data >> (7 - i)) & 1)
        SCLK.on()

def display_number(score_red, score_yellow):
    red_str = f"{score_red:02d}"
    yellow_str = f"{score_yellow:02d}"
    score_str = red_str + yellow_str
    LOAD.off()
    send_byte(digits[int(score_str[3])])
    time.sleep(0.01)
    send_byte(digits[int(score_str[2])]) 
    time.sleep(0.01)
    send_byte(digits[int(score_str[1])])
    time.sleep(0.01)
    send_byte(digits[int(score_str[0])])
    time.sleep(0.01)
    LOAD.on() 


def increase_score(team):
    global score_red, score_yellow, deuce, serving_team
    if team == "red":
        score_red += 1
        print("Signal 'R' received: Adding 1 point to Red Team")
        play_melody()
    elif team == "yellow":
        score_yellow += 1
        print("Signal 'Y' received: Adding 1 point to Yellow Team")
        play_melody()

    # Handle serving team switch logic based on score and deuce state
    if not deuce and (score_red + score_yellow) % 2 == 0:
        switch_serving_team()
    elif deuce:
        switch_serving_team()

    update_deuce()

def decrease_score(team):
    global score_red, score_yellow, deuce, serving_team
    if team == "red" and score_red > 0:
        score_red -= 1
        print("Signal 'RB' received: Subtracting 1 point from Red Team")
        play_melody_backwards()
    elif team == "yellow" and score_yellow > 0:
        score_yellow -= 1
        print("Signal 'YB' received: Subtracting 1 point from Yellow Team")
        play_melody_backwards()

    if not deuce and (score_red + score_yellow) % 2 != 0:
        switch_serving_team()
    elif deuce:
        switch_serving_team()

    update_deuce()
    
    
def switch_serving_led():
    if serving_team == 'red':
        red_led.on()
        yellow_led.off()
        print("Serving team: RED")
    else:
        yellow_led.on()
        red_led.off()
        print("Serving team: YELLOW")
    
def check_button_press():
    global score_red, score_yellow, serving_team, deuce, game_over, cooldown_active, last_cooldown_time
    long_press_processed = False

    if cooldown_active and time.ticks_diff(time.ticks_ms(), last_cooldown_time) < cooldown_time:
        return 

    if cooldown_active and time.ticks_diff(time.ticks_ms(), last_cooldown_time) >= cooldown_time:
        cooldown_active = False
        print("Cooldown period ended.")

    if not red_button.value():
        press_time = time.ticks_ms()
        while not red_button.value():
            if time.ticks_diff(time.ticks_ms(), press_time) > 2000:
                if score_red > 0:
                    decrease_score('red')
                long_press_processed = True
                cooldown_active = True
                last_cooldown_time = time.ticks_ms() 
                time.sleep(0.5)
                return
            
        if not long_press_processed:
            increase_score('red')

    if not yellow_button.value():
        press_time = time.ticks_ms() 
        while not yellow_button.value():
            if time.ticks_diff(time.ticks_ms(), press_time) > 2000:
                decrease_score('yellow')
                long_press_processed = True
                cooldown_active = True
                last_cooldown_time = time.ticks_ms()
                time.sleep(0.5)
                return

        if not long_press_processed:
            increase_score('yellow')

    check_win()


def switch_serving_team():
    global serving_team
    serving_team = 'yellow' if serving_team == 'red' else 'red'
    switch_serving_led()
    print("Switched serving team to:", serving_team)

def update_deuce():
    global deuce
    if score_red >= 10 and score_yellow >= 10:
        deuce = True
        print("Deuce! Both teams have 10 points. Serving changes every 1 point.")
    else:
        deuce = False

def check_win():
    global game_over
    if deuce:
        if abs(score_red - score_yellow) >= 2:
            game_over = True
    elif score_red >= 11 or score_yellow >= 11:
        game_over = True

def display_winner():
    if score_red > score_yellow:
        print("Game Over! Red Team Wins!")
        red_led.on()
        yellow_led.off()
        display_text("RED ")
    else:
        print("Game Over! Yellow Team Wins!")
        red_led.off()
        yellow_led.on()
        display_text("YEL ")

def display_text(text):
    patterns = {
        'R': 0b10001000,
        'E': 0b10000110,
        'D': 0b11000000,
        'Y': 0b10011001,
        'L': 0b11000111,
        ' ': 0b11111111
    }

    LOAD.off()
    send_byte(patterns.get(text[3], patterns[' '] ))
    send_byte(patterns.get(text[2], patterns[' '] ))
    send_byte(patterns.get(text[1], patterns[' '] ))
    send_byte(patterns.get(text[0], patterns[' '] ))
    LOAD.on()

print("Game Starting - Initial Score: 00 00")
display_number(score_red, score_yellow)
switch_serving_led()

while True:
    try:
        rlist, _, _ = select.select([udp_socket], [], [], 0)
        if rlist:
            data, addr = udp_socket.recvfrom(2)
            signal = data.decode("utf-8").strip()
            signal = signal.upper()
            if signal == "Y":
                increase_score('yellow')
            elif signal == "R":
                increase_score('red')
            elif signal == "YB":
                decrease_score('yellow')
            elif signal == "RB":
                decrease_score('red')
            else:
                print("Unrecognized signal received.")
        
        check_button_press()

        display_number(score_red, score_yellow)
        check_win()

        if game_over:
            display_winner()
            time.sleep(5) 
            print("Resetting Game...")
            score_red = 0
            score_yellow = 0
            deuce = False
            game_over = False
            serving_team = random.choice(['red', 'yellow'])
            display_number(score_red, score_yellow)
            switch_serving_led()

    except Exception as e:
        print(f"Error: {e}")
        time.sleep(0.1)


