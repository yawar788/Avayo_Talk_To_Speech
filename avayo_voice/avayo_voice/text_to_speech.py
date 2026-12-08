
import subprocess
import time

import rclpy
from rclpy.node import Node
from std_msgs.msg import String, Bool


class TextToSpeech(Node):

    def __init__(self):
        super().__init__('avayo_text_to_speech')

        self.subscription = self.create_subscription(
            String,
            '/avayo/bot_reply',
            self.speak_callback,
            10
        )

        self.speaking_publisher = self.create_publisher(
            Bool,
            '/avayo/is_speaking',
            10
        )

        self.get_logger().info(
            'Avayo Text-to-Speech is ready!'
        )

    def speak_callback(self, msg):

        text = msg.data.strip()

        if not text:
            return

        status = Bool()
        status.data = True
        self.speaking_publisher.publish(status)

        # Allow the microphone node to receive the pause signal.
        time.sleep(0.2)

        self.get_logger().info(
            f'Avayo is speaking: {text}'
        )

        try:
            subprocess.run(
                ['espeak-ng', '-v', 'en-us', text],
                check=True
            )

        except FileNotFoundError:
            self.get_logger().error(
                'eSpeak NG is not installed!'
            )

        except subprocess.CalledProcessError as error:
            self.get_logger().error(
                f'Speech playback failed: {error}'
            )

        finally:
            status.data = False
            self.speaking_publisher.publish(status)

            self.get_logger().info(
                'Avayo finished speaking.'
            )


def main(args=None):

    rclpy.init(args=args)
    node = TextToSpeech()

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

