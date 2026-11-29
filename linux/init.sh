#!/bin/busybox sh
# --- Z3 (msm8909w) Linux init ---
# 关键：永不退出。init 一旦退出，内核会 panic 并触发看门狗复位 → 无限重启。

/bin/busybox --install -s /bin 2>/dev/null

# 尽早把 stdin/stdout/stderr 接到 console，保证串口能看到
exec > /dev/console 2>&1
exec < /dev/console 2>/dev/null

echo
echo "=================================="
echo " Z3 Linux init starting"
echo "=================================="
cat /proc/version 2>/dev/null
echo "cmdline: $(cat /proc/cmdline 2>/dev/null)"
echo

mount -t proc     proc     /proc  2>/dev/null
mount -t sysfs    sysfs    /sys   2>/dev/null
mount -t devtmpfs devtmpfs /dev   2>/dev/null
mkdir -p /dev/pts /dev/shm /tmp /run 2>/dev/null
mount -t devpts   devpts   /dev/pts 2>/dev/null
mount -t tmpfs    tmpfs    /tmp     2>/dev/null

# 兜底设备节点
[ -e /dev/console ] || mknod -m 600 /dev/console c 5 1 2>/dev/null
[ -e /dev/null ]    || mknod -m 666 /dev/null    c 1 3 2>/dev/null

if [ -e /dev/fb0 ]; then
  echo "[ok] /dev/fb0 present, size=$(cat /sys/class/graphics/fb0/virtual_size 2>/dev/null)"
else
  echo "[--] no /dev/fb0 (fbcon maybe disabled)"
fi
if [ -e /sys/class/leds/lcd-backlight/brightness ]; then
  echo 255 > /sys/class/leds/lcd-backlight/brightness 2>/dev/null && echo "[ok] backlight max"
fi

echo
echo "Shell on console."
echo

# 主循环：shell 怎么退出都重新拉起，绝不 panic
while true; do
  setsid cttyhack sh -i 2>/dev/null || sh -i 2>/dev/null || sleep 1
  echo "[init] shell exited, restarting in 1s..."
  sleep 1
done