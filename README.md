# Hand Gesture Calculator

A virtual calculator controlled by hand gestures using OpenCV and MediaPipe Hands.
You can hover over buttons with your index finger and "click" them by pinching your index and thumb together.

## Features

- Virtual calculator UI rendered with OpenCV
- Hand tracking and gesture recognition using MediaPipe
- Pinch gesture to "press" calculator buttons
- Supports basic arithmetic operations (+, -, *, /)
- Clear (`C`), backspace (`<-`), and equals (`=`) functions

## Usage

1. **Install dependencies:**
   ```sh
   pip install opencv-python mediapipe numpy
   ```

2. **Run the app:**
   ```sh
   python app.py
   ```

3. **Controls:**
   - Use your hand in front of the webcam.
   - Hover your index fingertip over a button to highlight.
   - Pinch your thumb and index finger together to "press" a button.
   - Press `ESC` to exit.

## File Structure

- [`app.py`](app.py): Main calculator application using hand gestures.

## Requirements

- Python 3.7+
- Webcam
