#!/bin/bash
# 统一所有文档和脚本中的路径为原始环境

echo "======================================"
echo "  统一路径为原始环境"
echo "======================================"
echo ""

OLD_PATH="/home/wheeltec/wheeltec_ros2/src/robot-bridge-master/robot-bridge"
NEW_PATH="/home/wheeltec/Music/robot-bridge/robot-bridge-master/robot-bridge"

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

echo "将所有文件中的路径从："
echo "  $OLD_PATH"
echo "改为："
echo "  $NEW_PATH"
echo ""

# 要修改的文件列表
files=(
    "快速启动.sh"
    "检查环境.sh"
    "修复摄像头话题.sh"
    "启动手册.md"
    "召唤功能完整操作指南.md"
    "快速参考-召唤功能.md"
    "启动前必读.md"
    "路径配置说明.md"
    "常见问题解决.md"
    "摄像头配置完整指南.md"
    "摄像头话题修正说明.md"
    "更新记录.md"
    "目录说明.md"
    "HYBRID_QUICK_REFERENCE.md"
    "README_HYBRID_LOCATOR.md"
)

count=0
for file in "${files[@]}"; do
    if [ -f "$file" ]; then
        # 检查文件是否包含旧路径
        if grep -q "$OLD_PATH" "$file"; then
            echo "修改: $file"
            # 使用 sed 替换
            sed -i "s|$OLD_PATH|$NEW_PATH|g" "$file"
            ((count++))
        else
            echo "跳过: $file (未找到旧路径)"
        fi
    else
        echo "跳过: $file (文件不存在)"
    fi
done

echo ""
echo "======================================"
echo "  修改完成"
echo "======================================"
echo ""
echo "共修改 $count 个文件"
echo ""

# 验证关键文件
echo "验证关键配置："
echo ""

echo "1. startup.sh:"
grep "BASE_DIR=" startup.sh | head -1

echo ""
echo "2. 快速启动.sh:"
grep "BRIDGE_DIR=" 快速启动.sh | head -1

echo ""
echo "3. 检查环境.sh:"
grep "wheeltec/Music" 检查环境.sh | head -1

echo ""
echo "✅ 所有路径已统一为原始环境路径！"
echo ""
echo "下一步："
echo "  cd /home/wheeltec/Music/robot-bridge/robot-bridge-master/robot-bridge"
echo "  ./startup.sh"

