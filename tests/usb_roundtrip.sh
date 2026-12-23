#!/system/bin/sh
LOG=/data/local/tmp/usb_roundtrip.log
ROLE=/sys/class/usb_role/23000000.usb-role-switch/role
UDC=/config/usb_gadget/g1/UDC
echo "roundtrip start $(date)" > $LOG
i=0
role=$(cat $ROLE 2>/dev/null)
prop=$(getprop persist.vendor.usb_mode)
while [ $i -lt 120 ]; do
  role=$(cat $ROLE 2>/dev/null)
  prop=$(getprop persist.vendor.usb_mode)
  if [ "$role" = "host" ] || [ "$prop" = "host" ]; then
    break
  fi
  sleep 0.5
  i=$((i+1))
done
echo "detected host at $(date): role=$role prop=$prop" >> $LOG
sleep 5
echo "after5: role=$(cat $ROLE 2>/dev/null) prop=$(getprop persist.vendor.usb_mode)" >> $LOG
echo "regulators:" >> $LOG
for r in /sys/class/regulator/*; do
  n=$(cat $r/name 2>/dev/null)
  case "$n" in
    *vbus*|*host*|*otg*) echo "  $n state=$(cat $r/state 2>/dev/null) microvolts=$(cat $r/microvolts 2>/dev/null)" >> $LOG ;;
  esac
done
echo "udc: $(ls /sys/class/udc 2>/dev/null)" >> $LOG
echo "xhci: $(ls -d /sys/bus/platform/devices/*xhci* 2>/dev/null | head -2)" >> $LOG
echo "dumpsys usb:" >> $LOG
dumpsys usb 2>/dev/null | grep -E 'data_role|power_role|current_mode|source_power|sink_power|connected=|can_change' >> $LOG
uiautomator dump /data/local/tmp/host_ui.xml >/dev/null 2>&1
screencap -p /data/local/tmp/host.png
echo "host ui captured at $(date)" >> $LOG

# Tap the Device / ADB mode row in TvSettings while host mode is active.
input tap 1340 315
echo "tapped device row at $(date)" >> $LOG
n=0
ok=0
while [ $n -lt 40 ]; do
  role=$(cat $ROLE 2>/dev/null)
  if [ "$role" = "device" ]; then
    ok=1
    break
  fi
  sleep 0.25
  n=$((n+1))
done
sleep 2
echo "after ui tap: role=$(cat $ROLE 2>/dev/null) prop=$(getprop persist.vendor.usb_mode) udc=$(cat $UDC 2>/dev/null) ok=$ok" >> $LOG
if [ "$ok" != "1" ]; then
  echo "fallback restore" >> $LOG
  echo none > $UDC
  setprop persist.vendor.usb_mode device
  n=0
  while [ ! -e /sys/class/udc/23000000.usb ] && [ $n -lt 60 ]; do
    sleep 0.05
    n=$((n+1))
  done
  sleep 0.2
  echo 23000000.usb > $UDC
  sleep 2
fi
uiautomator dump /data/local/tmp/device_ui.xml >/dev/null 2>&1
screencap -p /data/local/tmp/device.png
echo "roundtrip done at $(date) role=$(cat $ROLE 2>/dev/null) prop=$(getprop persist.vendor.usb_mode) udc=$(cat $UDC 2>/dev/null)" >> $LOG
