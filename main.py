import os
import cv2
import mediapipe as mp
from adxl345 import ADXL345
# Initialize ADXL345 sensor
adxl345 = ADXL345()

import pyttsx3
import pygame
# Initialize pygame mixer
pygame.mixer.init()

# Initialize the text-to-speech engine
engine = pyttsx3.init(driverName='espeak')

# Set properties to make sure the speech is clear and not too fast or slow
engine.setProperty('rate', 150)  # Speed of speech
engine.setProperty('volume', 1)  # Volume level (0.0 to 1.0)

# Example function to speak a message
def speak_message(message):
    print(f"Speaking: {message}")
    engine.say(message)  # Speak the message
    engine.runAndWait()  # Wait for the speech to finish

# Initialize Mediapipe Hands
mp_hands = mp.solutions.hands
hands = mp_hands.Hands(max_num_hands=1, min_detection_confidence=0.7)
mp_draw = mp.solutions.drawing_utils

# Initialize Video Capture
cap = cv2.VideoCapture(0)
tip = [4, 8, 12, 16, 20]  # Finger tips indices

# New message mapping based on finger states
messages = {
    (1, 1, 0, 0, 0): "email",           
    (0, 1, 0, 0, 0): "song 1",     
    (0, 1, 1, 0, 0): "song 2",     
    (1, 1, 1, 1, 1): "stop",
    (1, 0, 0, 0, 0): "forward",
    (0, 0, 1, 1, 0): "back",
    (1, 1, 1, 1, 0): "right",
    (0, 1, 1, 1, 0): "left",
    (1, 1, 1, 0, 0): "",
}

# Function to determine the message based on finger states
def determine_message(finger_states):
    return messages.get(tuple(finger_states))

# Function to get the finger states based on landmarks
def get_finger_states(landmarks):
    finger_states = []
    for i in range(5):
        if i == 0:  # Thumb check (reverse logic)
            finger_states.append(1 if landmarks[4][1] > landmarks[3][1] else 0)
        else:
            finger_states.append(1 if landmarks[tip[i]][2] < landmarks[tip[i] - 2][2] else 0)
    return finger_states

# Function to get hand landmarks
def find_landmarks(frame):
    results = hands.process(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
    landmarks = []
    if results.multi_hand_landmarks:
        for hand_landmarks in results.multi_hand_landmarks:
            mp_draw.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)
            for id, pt in enumerate(hand_landmarks.landmark):
                x, y = int(pt.x * 640), int(pt.y * 480)
                landmarks.append([id, x, y])
    return landmarks


# Function to play a song from the 'songs' folder
def play_song(song_name):
    try:
        song_path = f"songs/{song_name}.mp3"  # Assuming your song files are named as the messages
        pygame.mixer.music.load(song_path)
        pygame.mixer.music.play()
        print(f"Playing: {song_name}")
    except Exception as e:
        print(f"Error playing {song_name}: {e}")

        
import smtplib
import time
import warnings
import numpy as np
import requests  # To send the photo to Telegram
from datetime import datetime
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.image import MIMEImage

# Email credentials
sender_email = "YOUR_EMAIL@example.com"
receiver_emails = ["RECEIVER_EMAIL@example.com"]
sender_password = "YOUR_EMAIL_APP_PASSWORD"
smtp_server = "smtp.gmail.com"
smtp_port = 587

# Telegram bot credentials 
telegram_token = "YOUR_TELEGRAM_BOT_TOKEN"  # Your Telegram bot token
chat_id = "YOUR_TELEGRAM_CHAT_ID"  # Your chat ID (for individual)
group_chat_id = "YOUR_TELEGRAM_GROUP_CHAT_ID"  # Your group chat ID

def capture_photo(frame): 
    print("Capturing image from the current frame...") 
 
    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S") 
    filename = f"photo_{timestamp}.jpg" 
    cv2.imwrite(filename, frame)  # Save the current frame as the image 
    print(f"Photo saved as {filename}") 
     
    return filename

# Function to send email with the person's name in the subject and body
def send_mail(person_name, attachment=None):
    print(f"Sending mail for {person_name}")
    time.sleep(2)

    msg = MIMEMultipart()
    msg['From'] = sender_email
    msg['To'] = ", ".join(receiver_emails)
    msg['Subject'] = f"{person_name} detected"

    body_text = f"{person_name} detected at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}.\n\nPlease find the attached photo."
    msg.attach(MIMEText(body_text, 'plain'))

    if attachment:
        with open(attachment, 'rb') as fp:
            img_data = MIMEImage(fp.read())
            msg.attach(img_data)

    with smtplib.SMTP(smtp_server, smtp_port) as server:
        server.starttls()
        server.login(sender_email, sender_password)
        server.sendmail(sender_email, receiver_emails, msg.as_string())

    print("Mail sent")
    time.sleep(2)

# Function to send a message to Telegram with the person's name and timestamp
def send_to_telegram(photo_path, person_name):
    timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    caption = f"{person_name} detected at {timestamp}."
    
    url = f"https://api.telegram.org/bot{telegram_token}/sendPhoto"
    with open(photo_path, 'rb') as photo:
        files = {'photo': photo}
        data = {'chat_id': chat_id, 'caption': caption}
        response = requests.post(url, files=files, data=data)
        if response.status_code == 200:
            print("Photo sent to Telegram successfully")
        else:
            print(f"Failed to send photo to Telegram. Status code: {response.status_code}")

# Function to send a message to the Telegram group with the person's name and timestamp
def send_photo_to_group(photo_path, person_name):
    timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    caption = f"{person_name} detected at {timestamp}."
    
    url = f"https://api.telegram.org/bot{telegram_token}/sendPhoto"
    with open(photo_path, 'rb') as photo:
        files = {'photo': photo}
        data = {'chat_id': group_chat_id, 'caption': caption}
        response = requests.post(url, files=files, data=data)
        if response.status_code == 200:
            print("Photo sent to Telegram group successfully")
        else:
            print(f"Failed to send photo to Telegram group. Status code: {response.status_code}")

import RPi.GPIO as GPIO

# Set up GPIO
GPIO.setmode(GPIO.BCM)
GPIO.setwarnings(False)

# Pin Definitions
m1 = 17
m2 = 27
m3 = 22
m4 = 23

# Setup
GPIO.setup(m1, GPIO.OUT)
GPIO.setup(m2, GPIO.OUT)
GPIO.setup(m3, GPIO.OUT)
GPIO.setup(m4, GPIO.OUT)

# Initialize all motor pins to LOW
GPIO.output(m1, GPIO.LOW)
GPIO.output(m2, GPIO.LOW)
GPIO.output(m3, GPIO.LOW)
GPIO.output(m4, GPIO.LOW)

def back():
    GPIO.output(m1, GPIO.HIGH)
    GPIO.output(m2, GPIO.LOW)
    GPIO.output(m3, GPIO.LOW)
    GPIO.output(m4, GPIO.HIGH)

def go():
    GPIO.output(m1, GPIO.LOW)
    GPIO.output(m2, GPIO.HIGH)
    GPIO.output(m3, GPIO.HIGH)
    GPIO.output(m4, GPIO.LOW)

def right():
    GPIO.output(m1, GPIO.HIGH)
    GPIO.output(m2, GPIO.LOW)
    GPIO.output(m3, GPIO.HIGH)
    GPIO.output(m4, GPIO.LOW)

def left():
    GPIO.output(m1, GPIO.LOW)
    GPIO.output(m2, GPIO.HIGH)
    GPIO.output(m3, GPIO.LOW)
    GPIO.output(m4, GPIO.HIGH)

def stop():
    GPIO.output(m1, GPIO.LOW)
    GPIO.output(m2, GPIO.LOW)
    GPIO.output(m3, GPIO.LOW)
    GPIO.output(m4, GPIO.LOW)

# Main loop to capture video and detect gestures
last_message = ""

print("Started")
count = 0

while True:
    ret, frame = cap.read()
    if not ret:
        print("camera error")
        break

    frame = cv2.resize(frame, (640, 480))
    landmarks = find_landmarks(frame)
    
    axes = adxl345.get_axes()
    x_value = int(axes['x'])
    y_value = int(axes['y'])
    z_value = int(axes['z'])

    if x_value > 1 or y_value > 1:
        count = count + 1
        if count > 2:
            count = 0
            stop()
            photo_filename = capture_photo(frame)  # Capture photo
            if photo_filename:
                print(f"X: {x_value:.2f}, Y: {y_value:.2f}, Z: {z_value:.2f}")
                person_name = "accident alert"
                speak_message(person_name)
                send_mail(person_name, photo_filename)
                send_to_telegram(photo_filename, person_name)  # Send the photo to individual Telegram chat
                send_photo_to_group(photo_filename, person_name)  # Send the photo to Telegram group                  
    else:
        count = 0
    #print(f"{count}")
        
    if landmarks:
        finger_states = get_finger_states(landmarks)
        message = determine_message(finger_states)

        # Display the message if it's different from the last one
        if message != last_message and message is not None:
            pygame.mixer.music.stop()
            print(message)
            last_message = message
            speak_message(message)
            play_song(message)
            
            if(message == "stop"):
                stop()
            if(message == "back"):
                back()
            if(message == "left"):
                left()
            if(message == "right"):
                right()
            if(message == "forward"):
                go()
            if (message == "email"):
                photo_filename = capture_photo(frame)  # Capture photo
                if photo_filename:
                    person_name = "emergency alert"
                    send_mail(person_name, photo_filename)
                    send_to_telegram(photo_filename, person_name)  # Send the photo to individual Telegram chat
                    send_photo_to_group(photo_filename, person_name)  # Send the photo to Telegram group            
            
            
        # Convert finger states to a binary string (optional)
        finger_binary = ''.join(str(state) for state in finger_states)

        # Display finger numbers on the frame
        for i in range(5):
            x, y = landmarks[tip[i]][1], landmarks[tip[i]][2]
            cv2.putText(frame, str(i+1), (x, y), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2, cv2.LINE_AA)

        # Display the binary sequence on the frame
        cv2.putText(frame, "Binary: " + finger_binary, (20, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2, cv2.LINE_AA)

    # Show the frame
    cv2.imshow("Frame", frame)

    # Exit the loop if 's' is pressed
    if cv2.waitKey(1) & 0xFF == ord('s'):
        break

# Release resources
cap.release()
cv2.destroyAllWindows()