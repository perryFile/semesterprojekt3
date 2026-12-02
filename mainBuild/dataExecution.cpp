#include "dataExecution.h"

DataExecution::DataExecution()
    : node_(rclcpp::Node::make_shared("data_execution")),
      pub_(node_->create_publisher<geometry_msgs::msg::TwistStamped>("/cmd_vel", 10)) {}

void DataExecution::moveRobot(float xVelocity, float zVelocity) {
    msg.header.stamp = node_->now();
    msg.header.frame_id = "base_link";
    msg.twist.linear.x = xVelocity;
    msg.twist.angular.z = zVelocity;
    pub_->publish(msg);
}

void DataExecution::stopRobot() {
    moveRobot(0.0f, 0.0f);
}

void DataExecution::handleCommand(int robotID, int command) {
    const auto now = std::chrono::steady_clock::now();

    switch (command) {
        case 0: // 
            if (now < disabledUntil) {
                moveRobot(0.0f, 0.0f); // Bomb aktiv
            } else {
                const float xVel = (inverted ? -baseXVelocity : baseXVelocity) * speedScale;
                moveRobot(xVel, 0.0f); 
            }
            break;
        case 1: // Bomb
            disabledUntil = now + std::chrono::seconds(3);
            moveRobot(0.0f, 0.0f);
            break;
        case 2: // SpeedBoost
            speedScale = 0.22f / 0.15f;         // 0.15 -> 0.22
            break;
        case 3: // InvertedControls
            inverted = !inverted;
            break;
        case 4: // StopAbility
            moveRobot(0.0f, 0.0f); 
            break;
    }
}

void DataExecution::getCommand(int robotID, int command){
     switch (command) {
        case 0: // non?
            std::cout << "Robot " << robotID << " has no active command." << std::endl;
            break;
        case 1: // Bomb
            std::cout << "Robot " << robotID << " has activated the Bomb ability." << std::endl;
            break;
        case 2: // SpeedBoost
            std::cout << "Robot " << robotID << " has activated the SpeedBoost ability." << std::endl;
            speedScale = 0.22f / 0.15f;         // 0.15 -> 0.22
            break;
        case 3: // InvertedControls
            std::cout << "Robot " << robotID << " has activated the InvertedControls ability." << std::endl;
            inverted = !inverted;
            break;
     }
}
