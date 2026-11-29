#!/bin/busybox sh
# --- Z3 (msm8909w) Linux init ---
/bin/busybox --install -s /bin 2>/dev/null

mount -t proc     proc     /proc
mount -t sysfs    sysfs    /sys
mount -t devtmpfs devtmpfs /dev 2>/dev/null

echo
echo "=============================="
echo " Z3 Linux booting (msm8909w)  "
echo "=============================="
cat /proc/version
echo "cmdline: $(cat /proc/cmdline)"
echo

if [ -e /dev/fb0 ]; then
  echo "[ok] /dev/fb0 present"
  echo "size: $(cat /sys/class/graphics/fb0/virtual_size 2>/dev/null)"
else
  echo "[..] no /dev/fb0 (fbcon may be disabled in stock kernel)"
fi

if [ -e /sys/class/leds/lcd-backlight/brightness ]; then
  echo 255 > /sys/class/leds/lcd-backlight/brightness
  echo "[ok] backlight on"
fi

echo
echo "Starting shell on ttyHSL0 ..."
exec setsid cttyhack sh
