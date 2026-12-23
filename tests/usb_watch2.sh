#!/system/bin/sh
LOG=/data/local/tmp/usb_watch.log
ROLE=/sys/class/usb_role/23000000.usb-role-switch/role
UDC=/config/usb_gadget/g1/UDC
echo "watch start $(date)" > $LOG
i=0
while [ $i -lt 120 ]; do
  role=$(cat $ROLE 2>/dev/null)
  prop=$(getprop persist.vendor.usb_mode)
  if [ "$prop" = "host" ] || [ "$role" = "host" ]; then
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
    echo "logcat UsbModeFragment:" >> $LOG
    logcat -d -s UsbModeFragment 2>/dev/null | tail -20 >> $LOG
    uiautomator dump /data/local/tmp/host_ui.xml >/dev/null 2>&1
    screencap -p /data/local/tmp/host.png
    echo "captured ui at $(date)" >> $LOG
    sleep 5
    echo "restoring device at $(date)" >> $LOG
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
    echo "restored: role=$(cat $ROLE 2>/dev/null) prop=$(getprop persist.vendor.usb_mode) udc=$(cat $UDC 2>/dev/null)" >> $LOG
    exit 0
  fi
  sleep 0.5
  i=$((i+1))
done
echo "timeout role=$role prop=$prop" >> $LOG
