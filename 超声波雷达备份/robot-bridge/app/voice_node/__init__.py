import yaml

with open("config/config.yaml", "r") as f:
    cfg = yaml.safe_load(f)

robot_id = str(cfg["robot_id"])
#robot_id = str(1942761289365458944)
#robot_id = str(1942761151209279488)
mqtt_cfg = cfg["mqtt"]
ros2_cfg = cfg["ros2"]
xfy_cfg = cfg["xfyun"]