# bash look9.sh SHEET OUT : finish all pictures of a trial sheet, three programs side by side, 4 per page
cd "$(dirname "$0")"; L=($(ls s_$1 | grep "npz$" | sed 's/.npz//;s/^0//')); n=0; for ((i=0;i<${#L[@]};i+=4)); do n=$((n+1)); (FR=s_$1 LB=1 K=${3:-.42} N=4 BW=324 BH=576 CT=1 timeout 110 ../v/bin/python comp9.py still $2$n.jpg ${L[@]:i:4} > /dev/null) & done; wait; ls $2?.jpg
