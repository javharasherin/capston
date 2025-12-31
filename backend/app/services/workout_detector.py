import cv2
import mediapipe as mp
import numpy as np
from typing import Dict, List, Tuple
import math

class WorkoutDetector:
    def __init__(self):
        self.mp_pose = mp.solutions.pose
        self.mp_drawing = mp.solutions.drawing_utils
        self.pose = self.mp_pose.Pose(
            min_detection_confidence=0.5,
            min_tracking_confidence=0.5
        )
        
        # Counter variables
        self.counter = 0
        self.stage = None
        
    def calculate_angle(self, a: List, b: List, c: List) -> float:
        """Calculate angle between three points"""
        a = np.array(a)
        b = np.array(b)
        c = np.array(c)
        
        radians = np.arctan2(c[1] - b[1], c[0] - b[0]) - \
                  np.arctan2(a[1] - b[1], a[0] - b[0])
        angle = np.abs(radians * 180.0 / np.pi)
        
        if angle > 180.0:
            angle = 360 - angle
            
        return angle
    
    def detect_pushup(self, landmarks) -> Dict:
        """Detect push-up exercise and count reps"""
        try:
            # Get coordinates
            shoulder = [landmarks[self.mp_pose.PoseLandmark.LEFT_SHOULDER.value].x,
                       landmarks[self.mp_pose.PoseLandmark.LEFT_SHOULDER.value].y]
            elbow = [landmarks[self.mp_pose.PoseLandmark.LEFT_ELBOW.value].x,
                    landmarks[self.mp_pose.PoseLandmark.LEFT_ELBOW.value].y]
            wrist = [landmarks[self.mp_pose.PoseLandmark.LEFT_WRIST.value].x,
                    landmarks[self.mp_pose.PoseLandmark.LEFT_WRIST.value].y]
            
            # Calculate angle
            angle = self.calculate_angle(shoulder, elbow, wrist)
            
            # Push-up counter logic
            if angle > 160:
                self.stage = "up"
            if angle < 90 and self.stage == 'up':
                self.stage = "down"
                self.counter += 1
            
            # Form feedback
            feedback = []
            if angle < 70:
                feedback.append("Go deeper!")
            elif angle > 170:
                feedback.append("Good form!")
            
            # Calculate form score
            form_score = self._calculate_form_score(angle, 90, 160)
            
            return {
                "exercise": "push-up",
                "reps": self.counter,
                "stage": self.stage,
                "angle": round(angle, 2),
                "form_score": form_score,
                "feedback": feedback
            }
            
        except Exception as e:
            return {"error": str(e)}
    
    def detect_squat(self, landmarks) -> Dict:
        """Detect squat exercise and count reps"""
        try:
            # Get coordinates
            hip = [landmarks[self.mp_pose.PoseLandmark.LEFT_HIP.value].x,
                  landmarks[self.mp_pose.PoseLandmark.LEFT_HIP.value].y]
            knee = [landmarks[self.mp_pose.PoseLandmark.LEFT_KNEE.value].x,
                   landmarks[self.mp_pose.PoseLandmark.LEFT_KNEE.value].y]
            ankle = [landmarks[self.mp_pose.PoseLandmark.LEFT_ANKLE.value].x,
                    landmarks[self.mp_pose.PoseLandmark.LEFT_ANKLE.value].y]
            
            # Calculate angle
            angle = self.calculate_angle(hip, knee, ankle)
            
            # Squat counter logic
            if angle > 160:
                self.stage = "up"
            if angle < 100 and self.stage == 'up':
                self.stage = "down"
                self.counter += 1
            
            # Form feedback
            feedback = []
            if angle < 80:
                feedback.append("Excellent depth!")
            elif angle < 100:
                feedback.append("Good squat!")
            else:
                feedback.append("Go lower!")
            
            # Calculate form score
            form_score = self._calculate_form_score(angle, 90, 160)
            
            return {
                "exercise": "squat",
                "reps": self.counter,
                "stage": self.stage,
                "angle": round(angle, 2),
                "form_score": form_score,
                "feedback": feedback
            }
            
        except Exception as e:
            return {"error": str(e)}
    
    def detect_bicep_curl(self, landmarks) -> Dict:
        """Detect bicep curl exercise and count reps"""
        try:
            # Get coordinates
            shoulder = [landmarks[self.mp_pose.PoseLandmark.LEFT_SHOULDER.value].x,
                       landmarks[self.mp_pose.PoseLandmark.LEFT_SHOULDER.value].y]
            elbow = [landmarks[self.mp_pose.PoseLandmark.LEFT_ELBOW.value].x,
                    landmarks[self.mp_pose.PoseLandmark.LEFT_ELBOW.value].y]
            wrist = [landmarks[self.mp_pose.PoseLandmark.LEFT_WRIST.value].x,
                    landmarks[self.mp_pose.PoseLandmark.LEFT_WRIST.value].y]
            
            # Calculate angle
            angle = self.calculate_angle(shoulder, elbow, wrist)
            
            # Bicep curl counter logic
            if angle > 160:
                self.stage = "down"
            if angle < 40 and self.stage == 'down':
                self.stage = "up"
                self.counter += 1
            
            # Form feedback
            feedback = []
            if angle < 30:
                feedback.append("Perfect curl!")
            elif angle < 50:
                feedback.append("Good form!")
            else:
                feedback.append("Curl higher!")
            
            # Calculate form score
            form_score = self._calculate_form_score(angle, 30, 160)
            
            return {
                "exercise": "bicep-curl",
                "reps": self.counter,
                "stage": self.stage,
                "angle": round(angle, 2),
                "form_score": form_score,
                "feedback": feedback
            }
            
        except Exception as e:
            return {"error": str(e)}
    
    def _calculate_form_score(self, angle: float, ideal_min: float, ideal_max: float) -> float:
        """Calculate form score based on angle (0-100)"""
        if angle >= ideal_min and angle <= ideal_max:
            return 100.0
        elif angle < ideal_min:
            deviation = ideal_min - angle
        else:
            deviation = angle - ideal_max
        
        score = max(0, 100 - (deviation / 2))
        return round(score, 2)
    
    def process_frame(self, frame, exercise_type: str) -> Tuple:
        """Process a single frame and return results"""
        image = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        image.flags.writeable = False
        results = self.pose.process(image)
        image.flags.writeable = True
        image = cv2.cvtColor(image, cv2.COLOR_RGB2BGR)
        
        workout_data = {}
        
        if results.pose_landmarks:
            landmarks = results.pose_landmarks.landmark
            
            # Detect based on exercise type
            if exercise_type == "push-up":
                workout_data = self.detect_pushup(landmarks)
            elif exercise_type == "squat":
                workout_data = self.detect_squat(landmarks)
            elif exercise_type == "bicep-curl":
                workout_data = self.detect_bicep_curl(landmarks)
            
            # Draw pose landmarks
            self.mp_drawing.draw_landmarks(
                image,
                results.pose_landmarks,
                self.mp_pose.POSE_CONNECTIONS,
                self.mp_drawing.DrawingSpec(color=(245,117,66), thickness=2, circle_radius=2),
                self.mp_drawing.DrawingSpec(color=(245,66,230), thickness=2, circle_radius=2)
            )
        
        return image, workout_data
    
    def reset_counter(self):
        """Reset rep counter"""
        self.counter = 0
        self.stage = None
    
    def __del__(self):
        self.pose.close()