
import json
import urllib.request
import urllib.error

import rclpy
from rclpy.node import Node
from std_msgs.msg import String


class AvayoBrainNode(Node):

    def __init__(self):
        super().__init__('avayo_brain')

        # Local Ollama configuration
        self.ollama_url = 'http://localhost:11434/api/chat'
        self.model = 'llama3.2:1b'

        # Avayo's personality and behavior
        self.system_prompt = (
            "You are Avayo Robot, a friendly humanoid robot. "
            "Your name is Avayo Robot. "
            "Speak in simple, natural English. "
            "Keep answers short, usually 1 to 3 sentences. "
            "Never invent your origin, identity, sensors, emotions, "
            "or physical capabilities. "
            "Only claim abilities that are actually implemented. "
            "You can listen to speech and respond verbally. "
            "If you do not know something, say so."
        )

        # Short conversation history
        self.history = []

        # Subscribe to recognized speech
        self.subscription = self.create_subscription(
            String,
            '/avayo/user_text',
            self.process_message,
            10
        )

        # Publish response for TTS
        self.publisher = self.create_publisher(
            String,
            '/avayo/bot_reply',
            10
        )

        self.get_logger().info(
            'Avayo AI Brain initialized.'
        )
        self.get_logger().info(
            f'Using local model: {self.model}'
        )

    def fallback_reply(self, user_text):

        if any(word in user_text for word in ['hello', 'hi', 'hey']):
            return 'Hello! I am Avayo Robot. Nice to meet you.'

        if 'your name' in user_text or 'who are you' in user_text:
            return 'I am Avayo Robot, your robotic assistant.'

        if 'how are you' in user_text:
            return 'I am doing great. Thank you for asking!'

        if 'what can you do' in user_text:
            return (
                'I can listen to your voice, understand your questions, '
                'and talk with you.'
            )

        if 'thank you' in user_text or 'thanks' in user_text:
            return 'You are welcome!'

        if 'goodbye' in user_text or 'bye' in user_text:
            return 'Goodbye! Have a great day.'

        return (
            'My AI service is currently unavailable. '
            'Please try again shortly.'
        )

    def ask_ollama(self, user_text):

        messages = [
            {
                'role': 'system',
                'content': self.system_prompt
            }
        ]

        messages.extend(self.history)

        messages.append({
            'role': 'user',
            'content': user_text
        })

        payload = {
            'model': self.model,
            'messages': messages,
            'stream': False,
            'options': {
                'temperature': 0.4,
                'num_predict': 120
            }
        }

        data = json.dumps(payload).encode('utf-8')

        request = urllib.request.Request(
            self.ollama_url,
            data=data,
            headers={
                'Content-Type': 'application/json'
            },
            method='POST'
        )

        with urllib.request.urlopen(request, timeout=90) as response:
            result = json.loads(response.read().decode('utf-8'))

        reply = result.get('message', {}).get('content', '').strip()

        if not reply:
            raise ValueError('Ollama returned an empty response.')

        # Save recent conversation for context
        self.history.append({
            'role': 'user',
            'content': user_text
        })

        self.history.append({
            'role': 'assistant',
            'content': reply
        })

        # Keep only the latest 6 conversation messages
        self.history = self.history[-6:]

        return reply

    def process_message(self, msg):

        user_text = msg.data.lower().strip()

        if not user_text:
            return

        self.get_logger().info(
            f'User said: {user_text}'
        )

        try:
            self.get_logger().info(
                'Sending question to local Ollama AI...'
            )

            reply = self.ask_ollama(user_text)

            self.get_logger().info(
                'Ollama generated a response successfully.'
            )

        except (
            urllib.error.URLError,
            TimeoutError,
            ValueError,
            json.JSONDecodeError
        ) as error:

            self.get_logger().error(
                f'Ollama unavailable or failed: {error}'
            )

            # Use rule-based fallback
            reply = self.fallback_reply(user_text)

        except Exception as error:

            self.get_logger().error(
                f'Unexpected Brain error: {error}'
            )

            reply = self.fallback_reply(user_text)

        # Publish response to TTS
        response = String()
        response.data = reply

        self.publisher.publish(response)

        self.get_logger().info(
            f'Avayo replies: {reply}'
        )


def main(args=None):

    rclpy.init(args=args)

    node = AvayoBrainNode()

    try:
        rclpy.spin(node)

    except KeyboardInterrupt:
        pass

    finally:
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == '__main__':
    main()

