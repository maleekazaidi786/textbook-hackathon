---
sidebar_position: 5
---

# Chapter 5: ROS 2 Fundamentals for Robotics

## Learning Objectives

By the end of this chapter, you will be able to:

- Explain the architecture and purpose of ROS 2 in modern robotics systems
- Understand the differences between ROS 1 and ROS 2
- Create and manage ROS 2 nodes using Python
- Implement publisher-subscriber communication patterns
- Work with topics, messages, and services
- Build a simple multi-node robotic application
- Debug common ROS 2 issues using command-line tools

---

## Introduction

The Robot Operating System (ROS) has become the de facto standard middleware for robotics development worldwide. Despite its name, ROS is not an operating system but rather a flexible framework providing libraries, tools, and conventions that simplify the task of creating complex robot behavior across diverse robotic platforms.

**ROS 2**, the second generation of ROS, represents a complete architectural redesign built from the ground up to address the limitations of ROS 1, particularly for production robotics, real-time systems, and multi-robot applications. Released in 2017, ROS 2 has rapidly gained adoption in academic research, industrial automation, and commercial robotics.

### Why ROS 2 Matters for Physical AI

In the context of Physical AI and humanoid robotics, ROS 2 provides:

1. **Modularity**: Break complex robot systems into manageable, reusable components
2. **Standardization**: Common interfaces and message formats across different hardware
3. **Real-time Performance**: Deterministic communication suitable for safety-critical applications
4. **Scalability**: Support for multi-robot systems and distributed computation
5. **Community**: Vast ecosystem of packages, tools, and community support

Consider a humanoid robot like Boston Dynamics' Atlas or Tesla's Optimus. These systems integrate:
- Vision systems processing camera feeds
- IMU sensors tracking orientation and acceleration
- Joint controllers managing dozens of actuators
- Planning systems computing motion trajectories
- Safety monitors preventing dangerous behaviors

ROS 2 provides the communication infrastructure that allows these subsystems to work together seamlessly, even when running on different processors or computers.

---

## 5.1 ROS 2 Architecture Overview

### The Core Concept: Computational Graphs

ROS 2 organizes robot software as a **computational graph** where:

- **Nodes** are individual processes performing specific computations
- **Topics** are named channels for asynchronous data streaming
- **Services** enable synchronous request-response interactions
- **Actions** support long-running, preemptible tasks with feedback

**Analogy**: Think of a ROS 2 system like a city's infrastructure:
- Nodes are buildings (homes, offices, factories) with specific purposes
- Topics are radio stations broadcasting information continuously
- Services are phone calls requiring immediate responses
- Actions are delivery services with tracking and cancellation

### Key Components

#### 1. Nodes

A **node** is an independent executable that performs a specific task. Nodes can:
- Publish data to topics
- Subscribe to topics to receive data
- Provide services
- Call services
- Trigger actions

**Real-World Intuition**: In a self-driving car, you might have separate nodes for:
- Camera processing
- LIDAR interpretation
- Path planning
- Motor control

Each node focuses on one responsibility, making the system easier to develop, test, and debug.

#### 2. Topics and Messages

**Topics** are named buses for streaming data. Multiple nodes can publish to or subscribe from the same topic.

**Messages** are strictly typed data structures. ROS 2 includes standard message types:
- `std_msgs/String`: Simple text
- `geometry_msgs/Twist`: Velocity commands (linear and angular)
- `sensor_msgs/Image`: Camera images
- `nav_msgs/Odometry`: Position and velocity estimates

**Technical Details**:
- Topics use **publish-subscribe** pattern
- Communication is **asynchronous** (publishers don't wait for subscribers)
- Quality of Service (QoS) policies control reliability and performance
- Data Distribution Service (DDS) middleware handles actual network transport

#### 3. The DDS Middleware

Unlike ROS 1 (which used a custom TCP-based protocol), ROS 2 uses **DDS (Data Distribution Service)**, an industry-standard middleware for real-time systems.

**Benefits of DDS**:
- True peer-to-peer communication (no master node required)
- Built-in discovery (nodes automatically find each other)
- Quality of Service configurations (reliable vs. best-effort delivery)
- Security features (encryption, authentication)
- Multi-language support

---

## 5.2 Your First ROS 2 Node

Let's create a simple publisher node to understand the fundamental pattern.

### Installation Check

Before writing code, verify ROS 2 is installed:
```bash
# Check ROS 2 installation
ros2 --version

# Expected output: ros2 cli version: 2.X.X
```

If not installed, follow the [official ROS 2 installation guide](https://docs.ros.org/en/humble/Installation.html) for your platform.

### Creating a Simple Publisher

**Scenario**: We'll create a node that publishes a counter value every second, simulating a simple sensor.

**File**: `simple_publisher.py`
```python
#!/usr/bin/env python3
"""
Simple ROS 2 Publisher Example
Publishes an incrementing counter to demonstrate basic ROS 2 concepts.
"""

import rclpy
from rclpy.node import Node
from std_msgs.msg import Int32


class CounterPublisher(Node):
    """
    A basic ROS 2 publisher node.
    
    This node demonstrates the fundamental pattern for publishing
    data in ROS 2 using the rclpy Python library.
    """
    
    def __init__(self):
        # Initialize the node with a unique name
        # Node names must be unique within a ROS 2 network
        super().__init__('counter_publisher')
        
        # Create a publisher
        # Arguments: message_type, topic_name, queue_size
        self.publisher_ = self.create_publisher(
            Int32,           # Message type: 32-bit integer
            'counter',       # Topic name
            10               # Queue size: max messages to buffer
        )
        
        # Create a timer that calls our callback every 1.0 seconds
        # This drives the periodic publishing
        timer_period = 1.0  # seconds
        self.timer = self.create_timer(timer_period, self.timer_callback)
        
        # Initialize counter
        self.counter_value = 0
        
        # Log initialization (shows up in terminal)
        self.get_logger().info('Counter publisher node initialized')
    
    def timer_callback(self):
        """
        Called automatically every timer_period seconds.
        
        This is where the actual publishing happens.
        """
        # Create a message instance
        msg = Int32()
        msg.data = self.counter_value
        
        # Publish the message to the topic
        self.publisher_.publish(msg)
        
        # Log for debugging (optional but helpful)
        self.get_logger().info(f'Publishing: {self.counter_value}')
        
        # Increment for next iteration
        self.counter_value += 1


def main(args=None):
    """
    Main function: initializes ROS 2, creates node, runs it.
    """
    # Initialize the ROS 2 Python client library
    # This must be called before any ROS 2 operations
    rclpy.init(args=args)
    
    # Create an instance of our node
    node = CounterPublisher()
    
    try:
        # spin() blocks and processes callbacks (timer, subscriptions, etc.)
        # The node will run until interrupted (Ctrl+C)
        rclpy.spin(node)
    except KeyboardInterrupt:
        # Graceful shutdown on Ctrl+C
        node.get_logger().info('Shutting down counter publisher')
    finally:
        # Cleanup
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
```

### Running the Publisher
```bash
# Make the script executable
chmod +x simple_publisher.py

# Run the node
python3 simple_publisher.py
```

**Expected Output**:
```
[INFO] [counter_publisher]: Counter publisher node initialized
[INFO] [counter_publisher]: Publishing: 0
[INFO] [counter_publisher]: Publishing: 1
[INFO] [counter_publisher]: Publishing: 2
...
```

### Understanding the Code

**Key Concepts Illustrated**:

1. **Node Initialization**: `super().__init__('counter_publisher')` creates a named node
2. **Publisher Creation**: `create_publisher(type, topic, qos)` sets up a data stream
3. **Timer-based Execution**: `create_timer()` enables periodic callbacks
4. **Message Publishing**: `publisher_.publish(msg)` sends data
5. **Logging**: `get_logger().info()` provides runtime feedback
6. **Lifecycle Management**: `rclpy.init()`, `spin()`, `shutdown()` manage node lifecycle

---

## 5.3 Creating a Subscriber

Now let's create a subscriber to receive the published counter values.

**File**: `simple_subscriber.py`
```python
#!/usr/bin/env python3
"""
Simple ROS 2 Subscriber Example
Subscribes to counter topic to demonstrate message reception.
"""

import rclpy
from rclpy.node import Node
from std_msgs.msg import Int32


class CounterSubscriber(Node):
    """
    A basic ROS 2 subscriber node.
    
    Listens to the 'counter' topic and processes received messages.
    """
    
    def __init__(self):
        super().__init__('counter_subscriber')
        
        # Create a subscription
        # Arguments: message_type, topic_name, callback_function, queue_size
        self.subscription = self.create_subscription(
            Int32,                    # Must match publisher's message type
            'counter',                # Must match publisher's topic name
            self.listener_callback,   # Function to call when message arrives
            10                        # Queue size
        )
        
        # Prevent unused variable warning
        self.subscription
        
        self.get_logger().info('Counter subscriber node initialized')
    
    def listener_callback(self, msg):
        """
        Called automatically whenever a message arrives on the topic.
        
        Args:
            msg: The received message (Int32 in this case)
        """
        # Access the message data
        received_value = msg.data
        
        # Process the data (here we just log it)
        self.get_logger().info(f'Received: {received_value}')
        
        # In a real application, you might:
        # - Update robot state
        # - Trigger actions
        # - Perform calculations
        # - Forward to other nodes


def main(args=None):
    rclpy.init(args=args)
    node = CounterSubscriber()
    
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        node.get_logger().info('Shutting down counter subscriber')
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
```

### Running Publisher and Subscriber Together

**Terminal 1** (Publisher):
```bash
python3 simple_publisher.py
```

**Terminal 2** (Subscriber):
```bash
python3 simple_subscriber.py
```

**Expected Output** (Terminal 2):
```
[INFO] [counter_subscriber]: Counter subscriber node initialized
[INFO] [counter_subscriber]: Received: 3
[INFO] [counter_subscriber]: Received: 4
[INFO] [counter_subscriber]: Received: 5
...
```

**Note**: The subscriber might not see values 0, 1, 2 if started after the publisher. This is normal for pub-sub patterns.

---

## 5.4 Common Pitfalls and Debugging

### Pitfall 1: Topic Name Mismatch

**Problem**: Publisher uses `'counter'`, subscriber uses `'Counter'` (capitalization differs)

**Symptom**: Subscriber never receives messages

**Solution**: Topic names are case-sensitive. Always verify:
```bash
# List active topics
ros2 topic list

# Check topic details
ros2 topic info /counter
```

### Pitfall 2: Message Type Mismatch

**Problem**: Publisher sends `Int32`, subscriber expects `String`

**Symptom**: No communication, warning in logs

**Solution**: Ensure exact message type match:
```bash
# View message type for a topic
ros2 topic type /counter
```

### Pitfall 3: Forgetting rclpy.init()

**Problem**: Calling ROS 2 functions before `rclpy.init()`

**Symptom**: Runtime error or crash

**Solution**: Always call `rclpy.init()` first in `main()`

### Debugging Tools
```bash
# List all running nodes
ros2 node list

# See node details
ros2 node info /counter_publisher

# Monitor messages on a topic
ros2 topic echo /counter

# Manually publish to test subscriber
ros2 topic pub /counter std_msgs/msg/Int32 "data: 42"

# View computational graph
rqt_graph
```

---

## Review Questions

1. **Conceptual**: Explain the difference between a ROS 2 node and a ROS 2 topic. When would you create multiple nodes versus having one node with multiple topics?

2. **Application**: You're building a robot vacuum cleaner. Identify at least 4 nodes it might need and 3 topics for communication between them.

3. **Analysis**: Why does ROS 2 use the publish-subscribe pattern instead of direct function calls between components? What are the advantages and disadvantages?

---

## Exercises

### Exercise 1: Modify the Publisher (Easy)

**Task**: Modify `simple_publisher.py` to publish a countdown from 10 to 0, then stop.

**Hints**:
- Use an `if` statement to check the counter value
- Call `self.destroy_timer(self.timer)` to stop the timer
- Use `rclpy.shutdown()` to exit

**Expected Behavior**: Node should publish 10, 9, 8, ..., 1, 0, then exit gracefully.

### Exercise 2: Temperature Monitor (Medium)

**Task**: Create two nodes:
1. `temperature_publisher.py`: Publishes random temperature values (15-30°C) every 2 seconds
2. `temperature_monitor.py`: Subscribes and logs a warning if temperature > 25°C

**Hints**:
- Use `random.uniform(15, 30)` for temperature
- Use `std_msgs/Float32` for decimal values
- Add conditional logic in subscriber callback

**Expected Behavior**: Monitor should print warnings only when temperature exceeds threshold.

### Exercise 3: Bidirectional Communication (Hard)

**Task**: Create a "command-response" system:
1. `robot_controller.py`: Publishes commands ("forward", "turn_left", etc.) every 3 seconds
2. `robot_simulator.py`: Subscribes to commands, simulates execution, publishes status back

**Requirements**:
- Use `std_msgs/String` for commands
- Create second topic for status responses
- Controller should log status updates
- Simulator should handle invalid commands gracefully

---

## Summary

This chapter introduced ROS 2 fundamentals for robotics:

- **ROS 2 Architecture**: Computational graph of nodes, topics, and messages built on DDS middleware
- **Node Creation**: How to create and manage ROS 2 nodes in Python using rclpy
- **Publisher Pattern**: Streaming data to topics for asynchronous communication
- **Subscriber Pattern**: Receiving and processing messages from topics
- **Debugging Tools**: Command-line utilities for inspecting and testing ROS 2 systems

**Key Takeaway**: ROS 2's modular architecture enables building complex robot systems from simple, independent components that communicate through well-defined interfaces.

---

## Further Reading

- [Official ROS 2 Documentation](https://docs.ros.org/en/humble/)
- [ROS 2 Design Document](https://design.ros2.org/) - Architectural decisions explained
- [DDS Specification](https://www.omg.org/spec/DDS/) - Understanding the underlying middleware
- [rclpy API Reference](https://docs.ros2.org/latest/api/rclpy/) - Complete Python API
- *Programming Robots with ROS* by Morgan Quigley - Comprehensive textbook (covers ROS 1 but concepts apply)

---

**Next Chapter**: [Chapter 6: Kinematics and Dynamics](../chapter-06-kinematics) - We'll apply ROS 2 to control robot motion using kinematic models.