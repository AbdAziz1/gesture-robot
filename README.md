# Gesture-Controlled Robotic Arm Simulation

A real-time robotic arm simulation controlled through **hand gestures**, using computer vision, MediaPipe, Python, and MuJoCo.

The project combines hand tracking, gesture recognition, motion mapping, and robotic joint control to create an intuitive, contact-free human-robot interaction system.

<p align="center">
  <strong>Computer Vision · Robotics · MuJoCo · MediaPipe · Python</strong>
</p>

---
## Demo

https://github.com/user-attachments/assets/3c5043fd-5e76-4825-8657-a0e807a2abb6





## Project Overview

This project implements a vision-based robotic arm controller that translates human hand movements into robotic joint commands.

A webcam captures hand movements, MediaPipe detects hand landmarks, and a gesture recognition system identifies the intended control command. The system then maps fingertip movement to joint-angle changes in a MuJoCo robotic arm simulation.

The goal is to explore intuitive human-robot interaction by combining real-time computer vision with robotic simulation.

## Features

- Real-time hand tracking using MediaPipe.
- Webcam input and image processing using OpenCV.
- Gesture-based selection of individual robotic joints.
- Fingertip movement-based directional control.
- Left-hand pinch gesture for gripper operation.
- Joint-angle limits for safer simulated motion.
- Motion smoothing and gesture stabilization.
- MuJoCo physics-based robotic arm simulation.

## Gesture Control System

The system uses the right hand to control the robotic arm and the left hand to operate the gripper.

### Right Hand — Arm Control

| Hand Gesture | Movement | Robot Action |
|---|---|---|
| Index finger extended | Move fingertip right | Increase base angle |
| Index finger extended | Move fingertip left | Decrease base angle |
| Index + middle fingers extended | Move fingertip right | Increase shoulder angle |
| Index + middle fingers extended | Move fingertip left | Decrease shoulder angle |
| Index + middle + ring fingers extended | Move fingertip right | Increase elbow angle |
| Index + middle + ring fingers extended | Move fingertip left | Decrease elbow angle |

Only the selected joint receives movement commands.

### Left Hand — Gripper Control

| Gesture | Robot Action |
|---|---|
| Thumb and index finger pinch | Close gripper |
| Release pinch | Open gripper |

## System Architecture

The project follows a modular architecture that separates computer vision, gesture interpretation, motion mapping, robot control, and simulation.

<img width="900" height="800" alt="Gemini_Generated_Image_9kg23g9kg23g9kg2" src="https://github.com/user-attachments/assets/afec8cf9-b478-473d-87b3-2316d5236802" />


## Project Structure

```text
gesture_robot/
│
├── config/
│   └── settings.py
│
├── control/
│   ├── __init__.py
│   ├── gesture_mapper.py
│   ├── motion_mapper.py
│   └── smoothing.py
│
├── robot/
│   ├── __init__.py
│   ├── model.py
│   ├── controller.py
│   └── joint_manager.py
│
├── vision/
│   ├── __init__.py
│   ├── camera.py
│   ├── hand_tracker.py
│   └── gesture_detector.py
│
├── simulation/
│   ├── __init__.py
│   └── viewer.py
│
├── tests/
│   └── test_gestures.py
│
├── main.py
├── requirements.txt
├── README.md
└── .gitignore
```

## Technologies Used

| Technology | Purpose |
|---|---|
| Python | Main programming language |
| MuJoCo | Physics-based robotic simulation |
| MediaPipe | Real-time hand landmark detection |
| OpenCV | Webcam access and image processing |
| NumPy | Numerical operations |
| Pytest | Unit testing |

## Installation

### 1. Clone the repository

```bash
git clone https://github.com/YOUR_USERNAME/gesture-robot.git
cd gesture-robot
```

### 2. Create a virtual environment

Windows:

```cmd
python -m venv venv
venv\Scripts\activate
```

### 3. Install dependencies

```cmd
pip install -r requirements.txt
```

### 4. Run the project

```cmd
python main.py
```

Make sure your webcam is connected and accessible.

## How It Works

### 1. Hand Detection

OpenCV captures frames from the webcam and MediaPipe identifies hand landmarks.

Each detected hand provides normalized landmark coordinates, including the index fingertip.

### 2. Gesture Recognition

The gesture detector analyzes finger extension states to determine which robotic joint should be controlled.

### 3. Fingertip Motion Mapping

The motion mapper compares the current index fingertip horizontal coordinate with its previous frame coordinate.

\[
\Delta x = x_t - x_{t-1}
\]

- Positive displacement: increase joint angle.
- Negative displacement: decrease joint angle.
- Small displacement: ignore movement using a deadzone.

### 4. Joint Control

The robot controller updates the selected joint target while respecting configured joint limits.

### 5. Physics Simulation

MuJoCo advances the robotic arm simulation and updates the viewer in real time.

## Configuration

Control parameters can be adjusted in `config/settings.py`.

Examples include:

| Parameter | Description |
|---|---|
| `HAND_DEADZONE` | Minimum fingertip movement required |
| `GESTURE_JOINT_STEP` | Joint-angle increment per command |
| `GESTURE_REPEAT_INTERVAL` | Time interval between movement commands |
| `WRIST_SMOOTHING_ALPHA` | Smoothing factor for fingertip tracking |
| `MAX_WRIST_JUMP` | Maximum accepted coordinate jump |
| `JOINT_LIMITS` | Permitted joint-angle ranges |




