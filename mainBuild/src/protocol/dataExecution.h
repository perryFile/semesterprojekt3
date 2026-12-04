// DataExecution.h
#ifndef DATAEXECUTION_H
#define DATAEXECUTION_H

#include <memory>
#include <chrono>
#include <rclcpp/rclcpp.hpp>
#include <geometry_msgs/msg/twist_stamped.hpp>


class DataExecution {

public:
    DataExecution();
    void init();
    void handleCommand(int robotID, int command);
    void stopRobot();
    void moveRobot(float xVelocity, float zVelocity);
    ~DataExecution() = default;

private:
    geometry_msgs::msg::TwistStamped msg;
    std::shared_ptr<rclcpp::Node> node_;
    rclcpp::Publisher<geometry_msgs::msg::TwistStamped>::SharedPtr pub_;

    std::chrono::steady_clock::time_point disabledUntil{};
    std::chrono::steady_clock::time_point boostUntil{};
    std::chrono::steady_clock::time_point invertedUntil{};
    float baseXVelocity = 0.15f;
    void sendVelocities(float xVelocity, float zVelocity);

};

#endif // DATAEXECUTION_H