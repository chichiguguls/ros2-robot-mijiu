#!/bin/bash
# 自动修复摄像头话题配置脚本

echo "======================================"
echo "  修复摄像头话题配置"
echo "======================================"
echo ""

# 颜色定义
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

# 设置工作目录
BRIDGE_DIR="/home/wheeltec/Music/robot-bridge/robot-bridge-master/robot-bridge"

cd "$BRIDGE_DIR" || exit 1

echo "当前工作目录: $(pwd)"
echo ""

# 要修改的文件列表
files_to_fix=(
    "config/config.yaml"
    "app/action_node/vision_person_detector.py"
)

echo "将要修改以下文件:"
for file in "${files_to_fix[@]}"; do
    if [ -f "$file" ]; then
        echo "  ✓ $file"
    else
        echo "  ✗ $file (不存在)"
    fi
done

echo ""
read -p "是否继续？(y/n): " confirm

if [ "$confirm" != "y" ] && [ "$confirm" != "Y" ]; then
    echo "取消操作"
    exit 0
fi

echo ""
echo "======================================"
echo "  创建备份"
echo "======================================"
echo ""

backup_time=$(date +%Y%m%d_%H%M%S)

for file in "${files_to_fix[@]}"; do
    if [ -f "$file" ]; then
        backup_file="${file}.bak.${backup_time}"
        cp "$file" "$backup_file"
        echo -e "${GREEN}✅${NC} 已备份: $file -> $backup_file"
    fi
done

echo ""
echo "======================================"
echo "  替换话题名称"
echo "======================================"
echo ""

# 替换规则
old_topic="/wheeltec/camera/image_raw"
new_topic="/camera/color/image_raw"

echo "替换规则:"
echo "  旧话题: $old_topic"
echo "  新话题: $new_topic"
echo ""

for file in "${files_to_fix[@]}"; do
    if [ -f "$file" ]; then
        # 检查文件中是否包含旧话题
        if grep -q "$old_topic" "$file"; then
            # 执行替换
            sed -i "s|$old_topic|$new_topic|g" "$file"
            # 统计替换次数
            count=$(grep -c "$new_topic" "$file")
            echo -e "${GREEN}✅${NC} $file - 已替换 $count 处"
        else
            echo -e "${YELLOW}⚠️${NC}  $file - 未找到旧话题，跳过"
        fi
    fi
done

echo ""
echo "======================================"
echo "  验证修改"
echo "======================================"
echo ""

for file in "${files_to_fix[@]}"; do
    if [ -f "$file" ]; then
        echo "文件: $file"
        if grep -q "$new_topic" "$file"; then
            echo -e "  ${GREEN}✅ 包含新话题${NC}"
        else
            echo -e "  ${YELLOW}⚠️  未找到新话题${NC}"
        fi
        
        if grep -q "$old_topic" "$file"; then
            echo -e "  ${YELLOW}⚠️  仍包含旧话题（可能需要手动检查）${NC}"
        fi
        echo ""
    fi
done

echo "======================================"
echo "  修复完成"
echo "======================================"
echo ""

echo "已修改的文件:"
for file in "${files_to_fix[@]}"; do
    if [ -f "$file" ]; then
        echo "  • $file"
    fi
done

echo ""
echo "备份文件位置:"
for file in "${files_to_fix[@]}"; do
    backup_file="${file}.bak.${backup_time}"
    if [ -f "$backup_file" ]; then
        echo "  • $backup_file"
    fi
done

echo ""
echo "下一步操作:"
echo "  1. 运行环境检查: ./检查环境.sh"
echo "  2. 查看修改说明: cat 摄像头话题修正说明.md"
echo "  3. 如需恢复备份: cp <备份文件> <原文件>"
echo ""
echo "✅ 完成！"

