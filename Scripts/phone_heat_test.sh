#!/system/bin/sh
# Compares 120 Hz and 60 Hz frame pacing on battery power. It runs on the phone by itself, because a USB cable charges it.
# Docs/PERFORMANCE.md, "Heat and battery", tells how to use it. It changes no phone settings.
OUT=/data/local/tmp/roadcrash_heat.csv
MINUTES=${1:-4}   # for each of the four parts
POWER=${2:-battery}   # "plugged" starts at once, on the cable: heat and frame times still compare, battery use does not
LOG=/sdcard/Android/data/com.akashshaw.roadcrash/files/UnrealGame/RoadCrash/RoadCrash/Saved
game() { am broadcast -a android.intent.action.RUN -e cmd "$1" >/dev/null; }
field() { dumpsys battery | grep -m1 "$1" | sed 's/.*: *//'; }

echo "waiting for the cable to be unplugged" > $OUT.state
n=0
while [ "$POWER" = battery ] && dumpsys battery | grep -q "powered: true"; do sleep 2; n=$((n+1)); [ $n -gt 1800 ] && { echo "gave up waiting" > $OUT.state; exit 1; }; done
am force-stop com.akashshaw.roadcrash
rm -f $LOG/Profiling/CSV/*.csv
am start -n com.akashshaw.roadcrash/com.epicgames.unreal.SplashActivity --es cmdline '../../../RoadCrash/RoadCrash.uproject -csvGpuStats' >/dev/null
sleep 12
game "RoadCrash.Seed 7"; game "RoadCrash.Autoplay 1"; game "RoadCrash.Start Endless 3000"
echo "seconds,part,pace,level,charge_uah,millivolts,current_ua,battery_c10,skin_c,status,front" > $OUT
begin=$(date +%s)
part=0
for pace in 120 60 60 120; do   # this order cancels the effect of the phone warming up
	part=$((part+1)); echo "part $part of 4" > $OUT.state
	game "r.SetFramePace $pace"
	i=0
	while [ $i -lt $((MINUTES*4)) ]; do
		heat=$(dumpsys thermalservice)
		skin=$(echo "$heat" | sed -n '/Current temperatures from HAL/,$p' | grep -m1 'mType=3' | sed 's/.*mValue=\([0-9.]*\).*/\1/')
		status=$(echo "$heat" | grep -m1 'Thermal Status' | sed 's/.*: *//')
		front=$(dumpsys window | grep -m1 mCurrentFocus | grep -c roadcrash)
		echo "$(($(date +%s)-begin)),$part,$pace,$(field ' level'),$(field 'Charge counter'),$(field '^  voltage'),$(cmd battery get -f current_now),$(field 'temperature'),$skin,$status,$front" >> $OUT
		if [ $((i%8)) = 4 ]; then game "csvprofile start"; sleep 10; game "csvprofile stop"; sleep 4; else sleep 14; fi
		i=$((i+1))
	done
done
game "t.MaxFPS 5"
echo "finished" > $OUT.state
