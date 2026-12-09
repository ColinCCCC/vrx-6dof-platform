#!/bin/bash
# 停止本机所有 VRX/Gazebo/平台桥接实例，避免多实例抢 TF。
ps -eo pid=,args= | grep -E 'wamv_pose_bridge|deck_pose_bridge|platform_command_monitor|wave_publisher|gz sim' | grep -v grep | awk '{print $1}' | xargs -r kill -9
