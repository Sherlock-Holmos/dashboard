#!/bin/bash

# Audit Intelligence Cockpit - 一键启动脚本
# 用于 Linux 和 macOS 系统

set -e

# 获取脚本所在目录
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo ""
echo -e "${BLUE}╔════════════════════════════════════════════════════════════╗${NC}"
echo -e "${BLUE}║   Audit Intelligence Cockpit - 一键启动脚本             ║${NC}"
echo -e "${BLUE}╚════════════════════════════════════════════════════════════╝${NC}"
echo ""

# 检查依赖环境
check_command() {
    if ! command -v $1 &> /dev/null; then
        echo -e "${RED}✗ 错误: 未找到 $2${NC}"
        echo -e "${YELLOW}请先安装: $3${NC}"
        exit 1
    fi
}

echo -e "${BLUE}[1/4] 检查环境...${NC}"
check_command "java" "Java" "https://www.java.com/download/"
check_command "mvn" "Maven" "https://maven.apache.org/download.cgi"
check_command "node" "Node.js" "https://nodejs.org/"
echo -e "${GREEN}✓ 所有依赖已安装${NC}"
echo ""

# 显示版本信息
echo -e "${BLUE}环境信息:${NC}"
java -version 2>&1 | head -1
mvn -v 2>&1 | head -1
node -v
echo ""

# 清理旧进程
kill_port() {
    local port=$1
    if lsof -i :$port >/dev/null 2>&1; then
        echo -e "${YELLOW}⚠ 端口 $port 已被占用，清理中...${NC}"
        lsof -ti:$port | xargs kill -9 2>/dev/null || true
        sleep 1
    fi
}

# 构建项目
echo -e "${BLUE}[2/4] 编译项目...${NC}"
mvn -pl backend,data-service,message-center clean package -DskipTests -q
echo -e "${GREEN}✓ 编译完成${NC}"
echo ""

# 启动 Java 服务
echo -e "${BLUE}[3/4] 启动后端服务...${NC}"

# 清理端口
kill_port 8080
kill_port 8081
kill_port 8082

# 启动 backend (8080)
echo "  启动 backend (8080)..."
java -jar backend/target/backend-0.1.0.jar > logs/backend.log 2>&1 &
BACKEND_PID=$!
sleep 3

# 启动 data-service (8081)
echo "  启动 data-service (8081)..."
java -jar data-service/target/data-service-0.1.0.jar > logs/data-service.log 2>&1 &
DATA_SERVICE_PID=$!
sleep 3

# 启动 message-center (8082)
echo "  启动 message-center (8082)..."
java -jar message-center/target/message-center-0.1.0.jar > logs/message-center.log 2>&1 &
MESSAGE_CENTER_PID=$!
sleep 3

echo -e "${GREEN}✓ 后端服务已启动${NC}"
echo ""

# 启动前端
echo -e "${BLUE}[4/4] 启动前端服务...${NC}"
kill_port 5173

cd frontend
npm install > /dev/null 2>&1 || true
npm run dev > ../logs/frontend.log 2>&1 &
FRONTEND_PID=$!
cd ..

sleep 2
echo -e "${GREEN}✓ 前端服务已启动${NC}"
echo ""

# 显示启动结果
echo -e "${BLUE}╔════════════════════════════════════════════════════════════╗${NC}"
echo -e "${GREEN}✓ 所有服务已启动${NC}"
echo -e "${BLUE}╠════════════════════════════════════════════════════════════╣${NC}"
echo -e "  ${BLUE}后端服务:${NC}"
echo -e "    - Backend:       http://localhost:8080"
echo -e "    - Data Service:  http://localhost:8081"
echo -e "    - Message:       http://localhost:8082"
echo ""
echo -e "  ${BLUE}前端服务:${NC}"
echo -e "    - Dashboard:     http://localhost:5173"
echo ""
echo -e "  ${BLUE}进程ID:${NC}"
echo -e "    - Backend:       $BACKEND_PID"
echo -e "    - Data Service:  $DATA_SERVICE_PID"
echo -e "    - Message:       $MESSAGE_CENTER_PID"
echo -e "    - Frontend:      $FRONTEND_PID"
echo -e "${BLUE}╚════════════════════════════════════════════════════════════╝${NC}"
echo ""
echo -e "${YELLOW}按 Ctrl+C 停止所有服务${NC}"
echo ""

# 等待中止信号
trap "shutdown" SIGINT SIGTERM

shutdown() {
    echo ""
    echo -e "${YELLOW}正在停止所有服务...${NC}"
    
    kill $BACKEND_PID 2>/dev/null || true
    kill $DATA_SERVICE_PID 2>/dev/null || true
    kill $MESSAGE_CENTER_PID 2>/dev/null || true
    kill $FRONTEND_PID 2>/dev/null || true
    
    sleep 2
    echo -e "${GREEN}✓ 所有服务已停止${NC}"
    exit 0
}

# 保持脚本运行
wait
