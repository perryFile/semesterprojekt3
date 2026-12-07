#include "protocol/dataExecution.h"



DataExecution::DataExecution() {}

void DataExecution::init(){
    node_ = rclcpp::Node::make_shared("data_execution");

    pub_ = node_->create_publisher<geometry_msgs::msg::TwistStamped>(
        "/cmd_vel", 10);
}
void DataExecution::sendVelocities(float xVelocity, float zVelocity) {
    msg.header.stamp = node_->now();
    msg.header.frame_id = "base_link";
    msg.twist.linear.x = xVelocity;
    msg.twist.angular.z = zVelocity;
    pub_->publish(msg);
}

void DataExecution::moveRobot(float xVelocity, float zVelocity) {
    const auto now = std::chrono::steady_clock::now();

    if (now < disabledUntil) {
        sendVelocities(0.0f, 0.0f);
        return;
    }
    else if (now < boostUntil){
        xVelocity *= 0.22f / 0.15f;
    }
    else if (now < invertedUntil){
        xVelocity = -xVelocity;
        zVelocity = -zVelocity;
    }

    sendVelocities(xVelocity, zVelocity);
}

void DataExecution::stopRobot() {
    sendVelocities(0.0f, 0.0f);
}

void DataExecution::handleCommand(int robotID, int command) {
    const auto now = std::chrono::steady_clock::now();

    switch (command) {
        case 0: // Bomb
            disabledUntil = now + std::chrono::seconds(3);
            sendVelocities(0.0f, 0.0f);
            break;
        case 1: // SpeedBoost
            boostUntil = now + std::chrono::seconds(5);
            break;
        case 2: // InvertedControls
            invertedUntil = now + std::chrono::seconds(5);
            break;
        case 3: // StopAbility
            sendVelocities(0.0f, 0.0f);
            break;
    }
}
