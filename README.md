# SimpleQuad - 8-DoF Quadruped Robot

A fully functional quadruped robot simulation built from scratch in ROS 2 Humble with programmatic gait control.

![SimpleQuad Robot](docs/images/robot_standing.png)
<!-- Add screenshot after creating it -->

## 🤖 Features

- ✅ **8 Degrees of Freedom** (2 per leg: shoulder + knee)
- ✅ **Trot Gait Implementation** - Diagonal pair coordination
- ✅ **Keyboard Teleoperation** - Real-time speed and direction control
- ✅ **Multiple Gaits** - Standing, waving, walking
- ✅ **RViz Visualization** - Real-time joint state visualization
- ✅ **Gazebo Physics** - Full physics simulation support
- ✅ **Pure Python Control** - Easy to understand and modify

## 📋 Table of Contents

- [Specifications](#specifications)
- [Prerequisites](#prerequisites)
- [Installation](#installation)
- [Usage](#usage)
- [Robot Architecture](#robot-architecture)
- [Control Scripts](#control-scripts)
- [How It Works](#how-it-works)
- [Future Improvements](#future-improvements)
- [Author](#author)

---

## 📊 Specifications

### Physical Properties

| Parameter | Value |
|-----------|-------|
| **Body Dimensions** | 30cm × 20cm × 10cm |
| **Leg Segments** | 2 per leg (15cm each) |
| **Total Leg Length** | 30cm |
| **Total Mass** | ~3.0 kg |
| **Number of Legs** | 4 |
| **DoF per Leg** | 2 (shoulder + knee) |
| **Total DoF** | 8 |

### Joint Specifications

| Joint | Type | Range | Axis |
|-------|------|-------|------|
| **Shoulder** | Revolute | ±90° (-1.57 to 1.57 rad) | Y |
| **Knee** | Revolute | 0° to 160° (0 to 2.8 rad) | Y |

### Performance

- **Gait Type:** Trot (diagonal pair coordination)
- **Gait Period:** 2.0 seconds (adjustable)
- **Step Height:** 30cm (adjustable)
- **Stride Length:** 20cm (adjustable)
- **Control Frequency:** 50 Hz

---

## 🔧 Prerequisites

- **OS:** Ubuntu 22.04
- **ROS 2:** Humble Hawksbill
- **Python:** 3.10+
- **Gazebo:** 11.x (optional, for physics simulation)

---

## 🚀 Installation

### 1. Install ROS 2 Humble

Follow the [official ROS 2 Humble installation guide](https://docs.ros.org/en/humble/Installation.html).

### 2. Install Dependencies
```bash
sudo apt update
sudo apt install ros-humble-joint-state-publisher-gui
sudo apt install ros-humble-xacro
sudo apt install python3-pip
pip3 install numpy
```

### 3. Clone and Build
```bash
# Create workspace
mkdir -p ~/ros2_ws/src
cd ~/ros2_ws/src

# Clone repository
git clone https://github.com/YOUR_USERNAME/simplequad.git

# Build
cd ~/ros2_ws
colcon build --packages-select simplequad

# Source
source install/setup.bash
```

---

## 🎮 Usage

### Basic Visualization (RViz)

Launch the robot in RViz with manual joint control:
```bash
ros2 launch simplequad view.launch.py
```

This opens:
- **RViz** - 3D visualization of the robot
- **Joint State Publisher GUI** - Manual control sliders for all 8 joints

### Standing Pose

Make the robot stand up:
```bash
# Terminal 1: Launch visualization
ros2 launch simplequad view.launch.py use_gui:=false

# Terminal 2: Run standing pose
ros2 run simplequad stand_pose.py
```

### Wave Motion

Make the front left leg wave:
```bash
# Terminal 1: Launch visualization
ros2 launch simplequad view.launch.py use_gui:=false

# Terminal 2: Run wave motion
ros2 run simplequad wave_leg.py
```

### Automatic Walking (Trot Gait)

Make the robot walk automatically:
```bash
# Terminal 1: Launch visualization
ros2 launch simplequad view.launch.py use_gui:=false

# Terminal 2: Run walking gait
ros2 run simplequad walk_trot.py
```

### Keyboard Teleoperation (Recommended!)

Control the robot with your keyboard:
```bash
# Terminal 1: Launch visualization
ros2 launch simplequad view.launch.py use_gui:=false

# Terminal 2: Run teleop
ros2 run simplequad teleop_walk.py
```

**Controls:**
- `W` - Walk forward
- `S` - Walk backward
- `A` - Turn left
- `D` - Turn right
- `SPACE` - Stop
- `+` - Increase speed
- `-` - Decrease speed
- `Q` - Quit

### Gazebo Simulation (Physics)

Launch the robot in Gazebo with physics:
```bash
ros2 launch simplequad gazebo.launch.py
```

---

## 🏗️ Robot Architecture

### URDF Structure
```
base_footprint (reference frame)
  └── body (main chassis)
       ├── front_left_leg
       │    ├── shoulder (revolute joint)
       │    ├── upper_leg (link)
       │    ├── knee (revolute joint)
       │    ├── lower_leg (link)
       │    └── foot (sphere)
       ├── front_right_leg (same structure)
       ├── back_left_leg (same structure)
       └── back_right_leg (same structure)
```

### Package Structure
```
simplequad/
├── CMakeLists.txt
├── package.xml
├── README.md
├── urdf/
│   ├── robot.urdf                  # Basic URDF (RViz)
│   └── robot_gazebo_simple.urdf    # Gazebo URDF (with physics)
├── launch/
│   ├── view.launch.py              # RViz visualization
│   └── gazebo.launch.py            # Gazebo simulation
├── scripts/
│   ├── stand_pose.py               # Standing pose controller
│   ├── wave_leg.py                 # Wave motion demo
│   ├── walk_trot.py                # Automatic trot gait
│   ├── teleop_walk.py              # Keyboard control
│   ├── walk_gazebo.py              # Gazebo walking (experimental)
│   └── stand_first.py              # Gazebo standing helper
└── config/
    └── controllers.yaml            # Joint controllers config
```

---

## 🎛️ Control Scripts

### 1. `stand_pose.py`

Sets all joints to a stable standing configuration.

**Algorithm:**
- Front legs: Shoulder forward (0.3 rad), knees bent (1.2 rad)
- Back legs: Shoulder backward (-0.3 rad), knees bent (1.2 rad)
- Publishes at 10 Hz for smooth transition

### 2. `wave_leg.py`

Demonstrates single-leg sine wave motion.

**Algorithm:**
```python
shoulder_angle = 0.5 * sin(time)
knee_angle = 1.2 + 0.5 * sin(time)
```

### 3. `walk_trot.py`

Implements coordinated trot gait with diagonal pair synchronization.

**Algorithm:**
- **Phase Calculation:** `phase = (time % period) / period`
- **Swing Phase (0.0-0.5):** Leg lifts and swings forward
- **Stance Phase (0.5-1.0):** Leg on ground, pushes backward
- **Diagonal Pairs:** 
  - Pair 1: Front-left + Back-right (phase)
  - Pair 2: Front-right + Back-left (phase + 0.5)

### 4. `teleop_walk.py`

Real-time keyboard control with speed and turning.

**Features:**
- Variable speed control
- Differential turning
- Smooth acceleration/deceleration
- Non-blocking keyboard input

---

## 🧠 How It Works

### Trot Gait Explained

The trot gait is one of the most efficient quadruped gaits:
```
Phase 0.0-0.5 (Swing):          Phase 0.5-1.0 (Stance):
  FL: Lift & forward              FL: On ground, push back
  BR: Lift & forward              BR: On ground, push back
  FR: On ground, push back        FR: Lift & forward
  BL: On ground, push back        BL: Lift & forward
```

**Key Points:**
- 2 feet always on ground = Stable
- Diagonal pairs move together = Balanced
- Smooth transitions = Natural motion

### Leg Trajectory Calculation
```python
def get_leg_angles(phase):
    if phase < 0.5:  # Swing phase
        swing = phase / 0.5  # Normalize to 0-1
        shoulder = stand_pos + stride * (swing - 0.5)
        lift = 4 * swing * (1 - swing) * step_height  # Parabola
        knee = stand_knee + lift
    else:  # Stance phase
        stance = (phase - 0.5) / 0.5
        shoulder = stand_pos + stride * (0.5 - stance)
        knee = stand_knee  # Straight leg on ground
    
    return shoulder, knee
```

**Parabolic Trajectory:**
- Maximum lift at swing = 0.5 (middle of swing)
- Smooth touchdown at swing = 0.0 and swing = 1.0
- Formula: `height = 4 * x * (1-x) * max_height`

---

## 🎯 Key Design Decisions

### Why 2-DoF Instead of 3-DoF?

**Advantages:**
- ✅ Simpler kinematics (easier to understand)
- ✅ Faster implementation
- ✅ Still demonstrates all key concepts
- ✅ Easier to debug and tune
- ✅ Less computational overhead

**Trade-offs:**
- ❌ No sideways leg movement (hip abduction)
- ❌ Less flexibility in foot placement
- ✅ But still can walk, turn, and balance!

### Why Trot Gait?

- **Most efficient** for medium-speed locomotion
- **Stable** - always 2 feet on ground
- **Symmetric** - easy to implement
- **Natural** - used by many animals

---

## 📈 Future Improvements

### Short Term
- [ ] Add IMU sensor for balance feedback
- [ ] Implement gallop gait (faster)
- [ ] Add terrain adaptation
- [ ] Improve Gazebo joint controllers

### Medium Term
- [ ] Add 3rd DoF (hip abduction) for full mobility
- [ ] Implement inverse kinematics solver
- [ ] Add autonomous navigation
- [ ] Path planning integration

### Long Term
- [ ] SLAM integration for mapping
- [ ] Obstacle avoidance
- [ ] Learning-based gait optimization
- [ ] Hardware implementation (3D printed)

---

## 🎓 Learning Resources

This project demonstrates:
- Multi-DoF robot design
- URDF/robot description
- Gait planning algorithms
- ROS 2 node architecture
- Real-time control systems
- Physics simulation

**Great for learning:**
- Robotics fundamentals
- Legged locomotion
- ROS 2 development
- Python robotics programming

---

## 🤝 Contributing

Contributions are welcome! Please feel free to:
- Report bugs
- Suggest features
- Submit pull requests
- Share improvements

---

## 📄 License

MIT License - feel free to use for learning and projects!

---

## 👤 Author

**Your Name**
- GitHub: [@YOUR_USERNAME](https://github.com/YOUR_USERNAME)
- Email: your.email@example.com
- LinkedIn: [Your Profile](https://linkedin.com/in/yourprofile)

---

## 🙏 Acknowledgments

- ROS 2 community and documentation
- Inspired by Boston Dynamics Spot
- Built with guidance on legged robotics principles

---

## 📸 Gallery

### Walking Gait
![Trot Gait](docs/images/robot_walking.png)

### Keyboard Control
![Teleop Control](docs/images/teleop_terminal.png)


---

## 🐛 Troubleshooting

### Robot doesn't appear in RViz
- Make sure to add "RobotModel" display
- Set Fixed Frame to "body" or "base_footprint"
- Check `/robot_description` topic is publishing

### Joints don't move
- Verify scripts are running (`ros2 node list`)
- Check `/joint_states` topic (`ros2 topic echo /joint_states`)
- Make sure GUI is disabled when running scripts

### Gazebo crashes
- Ensure Gazebo 11 is properly installed
- Kill existing processes: `killall -9 gzserver gzclient`
- Check system resources (Gazebo needs 2GB+ RAM)

---

**Built with ❤️ and ROS 2**

🤖 SimpleQuad - Making Legged Robotics Accessible
