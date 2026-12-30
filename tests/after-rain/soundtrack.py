"""Conform foley transients to heel strikes and let the last steps recede."""
from pathlib import Path
import stage
import numpy as np

def finish(folder,picture,output,fps,rate):
    source=Path(__file__).resolve().parent
    # Selected source attacks from the dry recording in milliseconds.
    steps=[1730,2590,4160,4890,190,5600,1010,3430]
    cues=[]
    for i in range(16):
        # The two heels land on mocap samples 7 and 24 (30 Hz).
        time=(7+17*i)/(rate*30.)
        if time>=9.89:break
        peak=steps[i%len(steps)]
        gain=-6.8-.52*min(6,i)-max(0.,time-5.8)*2.46
        pan=.09*(-1)**i-.15*stage.phase(time,5.,8.)
        cues.append(stage.Cue(str(source/'steps.wav'),round(time*fps),peak,
            (peak-156)/1000,.48,gain,action='Footfall '+str(i+1),speed=.86+.065*np.sin(i*2.4),pan=pan,tail=.085))
    stage.finish(picture,output,10,fps,(source/'lane.wav',0),cues,fade=.41,lufs=-17,log=folder/'cues.json')
