#!/system/bin/sh
LOG=/data/local/tmp/reboot_host.log
ROLE=/sys/class/usb_role/23000000.usb-role-switch/role
echo "waiting for host $(date)" > $LOG
i=0
while [ $i -lt 60 ]; do
  role=$(cat $ROLE 2>/dev/null)
  prop=$(getprop persist.vendor.usb_mode)
  if [ "$role" = "host" ] || [ "$prop" = "host" ]; then
    echo "host detected $(date): role=$role prop=$prop" >> $LOG
    break
  fi
  sleep 0.5
  i=$((i+1))
done
sleep 3
echo "rebooting at $(date)" >> $LOG
reboot
