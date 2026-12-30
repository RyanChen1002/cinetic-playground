"""Score and effects timeline. Source audio in sound/ stays untouched."""
from pathlib import Path
import stage

def mix(picture,file,fps,log):
    sound=Path(__file__).resolve().parent/'sound'
    source=sound/'Engines.wav'
    def whoosh(t,db,speed,name,from_x,to_x,heavy=False):
        f=round(fps*t)
        hit,start,span=(5010,3.12,4.88) if heavy else (1580,.12,3.19)
        cue=stage.Cue(str(source),f,hit,start,span,db,action=name,speed=speed,tail=.53)
        return cue.follow([(f-fps*.46,from_x),(f+fps*.51,to_x)],1)
    cues=[
        whoosh(1.32,-7.2,1.02,'Diving off the bank',.08,.86,True),
        whoosh(3.46,-9,1.12,'Skimming the river',.92,.1),
        whoosh(5.34,-6.4,1.29,'Pass by the lower sphere',.14,.72,True),
        whoosh(7.34,-9.5,.92,'Clearing the observation deck',.25,.87),
        whoosh(10.54,-4.9,.88,'Jets reignite',.32,.67,True),
        whoosh(12.13,-10.3,1.21,'Turn into the sun',.86,.17),
        whoosh(14.53,-10.6,.82,'High pass',.1,.79),
        whoosh(16.46,-5.6,1.13,'Final boost',.02,1.,True),
    ]
    ducks=[(round(fps*t),.24,.63,dip) for t,dip in [(1.35,2.),(5.34,2.),(10.54,1.3),(16.47,1.6)]]
    stage.finish(picture,file,20,fps,(sound/'Flight.wav',0),cues,ducks,fade=1.08,log=log)
