# -*- coding: utf-8 -*-
import customtkinter as ctk
import cv2
import face_recognition
import os
import threading
from PIL import Image, ImageTk
import database 

# --- НАСТРОЙКИ ---
APP_NAME = "EduGuard ID: Biometric Core"
PHOTOS_DIR = "photos"
TOLERANCE = 0.6  

class App(ctk.CTk):
    def __init__(self):
        super().__init__()

     
        self.title(APP_NAME)
        self.geometry("1000x600")
        ctk.set_appearance_mode("Dark")
        
        
        self.known_face_encodings = []
        self.known_face_names = []
        self.video_capture = None
        self.is_running = False
        
        self.grid_columnconfigure(0, weight=3)  
        self.grid_columnconfigure(1, weight=1)   

        self.video_frame = ctk.CTkLabel(self, text="Camera Offline", fg_color="gray10", corner_radius=10)
        self.video_frame.grid(row=0, column=0, padx=20, pady=20, sticky="nsew")

        self.sidebar = ctk.CTkFrame(self, width=200, corner_radius=10)
        self.sidebar.grid(row=0, column=1, padx=20, pady=20, sticky="nsew")

        self.label_status = ctk.CTkLabel(self.sidebar, text="STATUS: IDLE", font=("Consolas", 16, "bold"), text_color="yellow")
        self.label_status.pack(pady=20)

        self.btn_start = ctk.CTkButton(self.sidebar, text="START MONITORING", fg_color="green", command=self.start_camera)
        self.btn_start.pack(pady=10, fill="x", padx=10)

        self.btn_stop = ctk.CTkButton(self.sidebar, text="STOP", fg_color="red", command=self.stop_camera, state="disabled")
        self.btn_stop.pack(pady=10, fill="x", padx=10)

        self.log_box = ctk.CTkTextbox(self.sidebar, height=300, font=("Consolas", 12))
        self.log_box.pack(pady=20, fill="both", padx=10, expand=True)
        
        # --- ЗАГРУЗКА ДАННЫХ ---
        self.log("System initialized ready.")
        self.load_faces()

    def log(self, message):
        """Пишет сообщение в текстовое поле"""
        from datetime import datetime
        time_str = datetime.now().strftime("%H:%M:%S")
        self.log_box.insert("end", f"[{time_str}] {message}\n")
        self.log_box.see("end") 

    def load_faces(self):
        """Загружает фото из папки и учит нейросеть узнавать их"""
        self.log("Loading biometric database...")
        
        if not os.path.exists(PHOTOS_DIR):
            os.makedirs(PHOTOS_DIR)
            self.log(f"WARNING: Folder '{PHOTOS_DIR}' created. Add photos!")
            return

        files = os.listdir(PHOTOS_DIR)
        for filename in files:
            if filename.endswith(".jpg") or filename.endswith(".png"):
                path = os.path.join(PHOTOS_DIR, filename)
                name = os.path.splitext(filename)[0] 
                
                try:
                    image = face_recognition.load_image_file(path)
                    encoding = face_recognition.face_encodings(image)[0]
                    
                    self.known_face_encodings.append(encoding)
                    self.known_face_names.append(name)
                    
                    database.add_student(name, path)
                    self.log(f"Loaded profile: {name}")
                except Exception as e:
                    self.log(f"Error loading {filename}: {e}")
        
        self.log(f"Database loaded: {len(self.known_face_names)} profiles.")

    def start_camera(self):
        """Запуск камеры в отдельном потоке"""
        if self.is_running: return
        
        self.video_capture = cv2.VideoCapture(0) 
        
        if not self.video_capture.isOpened():
            self.log("ERROR: Camera not found!")
            return

        self.is_running = True
        self.btn_start.configure(state="disabled")
        self.btn_stop.configure(state="normal")
        self.label_status.configure(text="STATUS: ACTIVE", text_color="#00FF00")
        self.log("Monitoring started...")

        self.update_frame()

    def stop_camera(self):
        """Остановка камеры"""
        self.is_running = False
        if self.video_capture:
            self.video_capture.release()
        
        self.video_frame.configure(image=None, text="Camera Offline")
        self.btn_start.configure(state="normal")
        self.btn_stop.configure(state="disabled")
        self.label_status.configure(text="STATUS: STOPPED", text_color="red")
        self.log("Monitoring stopped.")

    def update_frame(self):
        """Главный цикл: читает кадр, ищет лица, обновляет экран"""
        if not self.is_running: return

        ret, frame = self.video_capture.read()
        if not ret: return

        small_frame = cv2.resize(frame, (0, 0), fx=0.25, fy=0.25)
        rgb_small_frame = cv2.cvtColor(small_frame, cv2.COLOR_BGR2RGB)

        face_locations = face_recognition.face_locations(rgb_small_frame)
        face_encodings = face_recognition.face_encodings(rgb_small_frame, face_locations)

        face_names = []
        
        for face_encoding in face_encodings:
            matches = face_recognition.compare_faces(self.known_face_encodings, face_encoding, tolerance=TOLERANCE)
            name = "Unknown"

            if True in matches:
                first_match_index = matches.index(True)
                name = self.known_face_names[first_match_index]
                
            face_names.append(name)

        for (top, right, bottom, left), name in zip(face_locations, face_names):
            top *= 4
            right *= 4
            bottom *= 4
            left *= 4

            color = (0, 255, 0) if name != "Unknown" else (0, 0, 255)
            
            cv2.rectangle(frame, (left, top), (right, bottom), color, 2)
            cv2.rectangle(frame, (left, bottom - 35), (right, bottom), color, cv2.FILLED)
            font = cv2.FONT_HERSHEY_DUPLEX
            cv2.putText(frame, name, (left + 6, bottom - 6), font, 0.8, (255, 255, 255), 1)

        img = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        img = Image.fromarray(img)
        img_tk = ctk.CTkImage(img, size=(640, 480))
        
        self.video_frame.configure(image=img_tk, text="")
        
        self.after(10, self.update_frame)

if __name__ == "__main__":
    app = App()
    app.mainloop()