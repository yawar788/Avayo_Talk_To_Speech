
import json
import subprocess
import threading
import queue

import rclpy
from rclpy.node import Node
from std_msgs.msg import String, Bool

from vosk import Model, KaldiRecognizer


class SpeechToTextNode(Node):

    def __init__(self):
        super().__init__('avayo_speech_to_text')

        self.publisher = self.create_publisher(
            String, '/avayo/user_text', 10
        )

        self.speaking_subscription = self.create_subscription(
            Bool,
            '/avayo/is_speaking',
            self.speaking_callback,
            10
        )

        self.is_speaking = False

        model_path = (
            '/home/yawar/ros2_control_ws/src/avayo_voice/'
            'models/vosk-model-small-en-us-0.15'
        )

        self.get_logger().info('Loading English speech model...')

        self.model = Model(model_path)
        self.recognizer = KaldiRecognizer(self.model, 16000)

        self.audio_queue = queue.Queue()

        self.process = subprocess.Popen(
            [
                'parecord',
                '--device=RDPSource',
                '--raw',
                '--format=s16le',
                '--rate=16000',
                '--channels=1'
            ],
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            bufsize=0
        )

        self.audio_thread = threading.Thread(
            target=self.capture_audio,
            daemon=True
        )
        self.audio_thread.start()

        self.timer = self.create_timer(0.1, self.process_audio)

        self.get_logger().info('Avayo is listening. Speak in English!')

    def speaking_callback(self, msg):
        self.is_speaking = msg.data

        if self.is_speaking:
            self.get_logger().info(
                'Avayo is speaking. Microphone recognition paused.'
            )
        else:
            self.get_logger().info(
                'Avayo finished speaking. Listening resumed.'
            )

        self.clear_audio_queue()
        self.recognizer.Reset()

    def clear_audio_queue(self):
        while not self.audio_queue.empty():
            try:
                self.audio_queue.get_nowait()
            except queue.Empty:
                break

    def capture_audio(self):
        while rclpy.ok() and self.process.poll() is None:

            audio_data = self.process.stdout.read(4000)

            if audio_data and not self.is_speaking:
                self.audio_queue.put(audio_data)

    def process_audio(self):

        if self.is_speaking:
            self.clear_audio_queue()
            return

        while not self.audio_queue.empty():

            if self.is_speaking:
                self.clear_audio_queue()
                self.recognizer.Reset()
                return

            try:
                audio_data = self.audio_queue.get_nowait()
            except queue.Empty:
                break

            if self.recognizer.AcceptWaveform(audio_data):

                result = json.loads(self.recognizer.Result())
                recognized_text = result.get('text', '').strip()

                if recognized_text and not self.is_speaking:

                    message = String()
                    message.data = recognized_text

                    self.publisher.publish(message)

                    self.get_logger().info(
                        f'You said: {recognized_text}'
                    )

    def destroy_node(self):

        if hasattr(self, 'process') and self.process.poll() is None:
            self.process.terminate()

            try:
                self.process.wait(timeout=3)
            except subprocess.TimeoutExpired:
                self.process.kill()
                self.process.wait()

        super().destroy_node()


def main(args=None):

    rclpy.init(args=args)
    node = SpeechToTextNode()

    try:
        rclpy.spin(node)

    except KeyboardInterrupt:
        pass

    finally:
    	node.destroy_node()
    	if rclpy.ok():
        	rclpy.shutdown()


if __name__ == '__main__':
    main()

