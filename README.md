# Avayo Robot --- Offline Talk-and-Listen System

Avayo is a ROS 2 voice-interaction package designed to let a user speak
to a robot and receive a spoken response.

The package is organized into three ROS 2 nodes:

1.  **Speech-to-Text** --- captures microphone audio and recognizes
    speech using the included Vosk English model.
2.  **Brain** --- processes recognized text and produces a response. The
    current rule-based responses work offline; Ollama is an optional
    local-AI extension.
3.  **Text-to-Speech** --- converts the response to spoken audio using
    eSpeak NG.

## System architecture

``` text
Microphone
    |
    v
Speech-to-Text (Vosk)
    |
    v
Brain (rule-based responses / optional Ollama)
    |
    v
Text-to-Speech (eSpeak NG)
    |
    v
Speaker
```

## Package structure

``` text
avayo_voice/
├── avayo_voice/
│   ├── __init__.py
│   ├── speech_to_text.py
│   ├── brain.py
│   └── text_to_speech.py
├── launch/
│   └── avayo_voice.launch.py
├── models/
│   └── vosk-model-small-en-us-0.15/
├── resource/
│   └── avayo_voice
├── test/
├── package.xml
├── setup.cfg
├── setup.py
└── LICENSE
```

## Requirements

-   Ubuntu with **ROS 2 Jazzy**
-   Python 3
-   The Python packages required by the nodes, including `vosk`
-   **eSpeak NG** for speech output
-   A working microphone and speaker/audio input-output configuration

The Vosk English model is included in this repository. Ollama is
optional and is not required for the basic rule-based voice interaction.

## Install system dependencies

``` bash
sudo apt update
sudo apt install espeak-ng
```

Make sure ROS 2 Jazzy is installed and its environment is sourced:

``` bash
source /opt/ros/jazzy/setup.bash
```

## Build the package

From your ROS 2 workspace:

``` bash
cd ~/ros2_control_ws
source /opt/ros/jazzy/setup.bash
colcon build --packages-select avayo_voice
source install/setup.bash
```

If the Python dependencies are not already installed in the Python
environment used by ROS 2, install the dependencies required by the
package. For example:

``` bash
python3 -m pip install vosk
```

Use the same Python environment for dependency installation and for
running the ROS 2 nodes.

## Run Avayo

``` bash
source /opt/ros/jazzy/setup.bash
source ~/ros2_control_ws/install/setup.bash
ros2 launch avayo_voice avayo_voice.launch.py
```

Speak to the robot and wait for its spoken response. The robot
introduces itself as **Avayo Robot**.

## ROS 2 topics

The nodes communicate through ROS 2 topics. In the current
implementation, the main conversation topics are:

-   `/avayo/user_text` --- recognized user speech as text
-   `/avayo/bot_reply` --- the brain's response text

You can inspect active topics while the system is running:

``` bash
ros2 topic list
```

## Offline operation

The basic voice-interaction pipeline is designed to run locally:

-   Vosk performs speech recognition locally using the included model.
-   The rule-based brain generates responses locally.
-   eSpeak NG generates speech locally.

Internet access is not needed for normal operation after ROS 2,
dependencies, and model files have been installed. Optional Ollama
functionality requires a local Ollama installation and a downloaded
model.

## Troubleshooting

### ROS 2 cannot find the package

Source the ROS 2 and workspace setup files, then check package
discovery:

``` bash
source /opt/ros/jazzy/setup.bash
source ~/ros2_control_ws/install/setup.bash
ros2 pkg prefix avayo_voice
```

### No microphone input

Check that the operating system and WSL audio environment can access a
microphone. Confirm the selected audio input device before launching the
speech-to-text node.

### No spoken output

Check that eSpeak NG is installed:

``` bash
which espeak-ng
espeak-ng "Avayo audio test"
```

Also check that the speaker or audio output device is working.

### Vosk model not found

Confirm that the model directory exists inside the package:

``` text
avayo_voice/models/vosk-model-small-en-us-0.15/
```

## Project status

-   [x] Speech-to-Text node created
-   [x] Rule-based Brain node created
-   [x] Text-to-Speech node created
-   [x] ROS 2 launch file created
-   [x] Vosk English model included
-   [x] Offline voice interaction tested

## Notes

This repository contains the ROS 2 package source and Vosk model. It
does not include a complete ROS 2 installation, Python virtual
environment, system audio configuration, or an Ollama model. These must
be installed or configured separately where needed.

## License

See the [`LICENSE`](LICENSE) file for the project's license and
applicable third-party model terms.
