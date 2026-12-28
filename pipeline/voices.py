import json,subprocess,os,numpy as np,sys
G=dict(
 run=["Hey! No running in here.","Slow down, inmate. Walk.","Where's the fire? Walk!"],
 crouch=["What are you doing down there?","Get up off the floor.","Why are you sneaking around?"],
 odd=["Hey. What are you doing there?","That looks suspicious. Stay right there.","You. Don't move."],
 fight=["Hey! Break it up!","Hands off him! Now!"],
 comply=["Good. Stand still. Let me check you.","Hands where I can see them."],
 clear=["All right. Move along.","You're clean. This time.","Go on. I'm watching you."],
 found=["Well, well. What's this? I'll take that.","And where did you get this?"],
 defy=["I said stop!","Last warning! Stop right there!","Wrong answer. Get him!"],
 huh=["Huh? What was that?","Did you hear that?","Is somebody there?","I heard something."],
 saw=["Is that somebody over there?","Hey. Who is that?"],
 spot=["There he is! Stop!","Hey! You! Get on the ground!","Inmate out of bounds! Stop him!"],
 radio=["Control, I have a runner. Send everyone.","All units, move in on my position.","Backup, now! He's getting away."],
 lost=["Where did he go?","I lost him. Spread out.","He can't be far. Check the corners."],
 found0=["Must have been nothing.","Nothing here. Rats, probably."],
 down=["Officer down! Officer down!","He's out cold! Sound the alarm!"],
 wake=["Ugh, my head. Who hit me?","Where is he? Where is he!"],
 watch=["I've got my eye on you.","Eyes front, inmate.","You look nervous today.","Keep it moving."],
 chat=["Did you see the game last night?","My feet are killing me.","Six more hours of this.","They never fix that light.","You eat yet? I'm starving."],
 chat2=["Don't get me started.","Yeah. Tell me about it.","You say that every day."],
 count=["Roll call! Everybody in the hall. Now!","Stand on the line and shut up. Counting."],
 grab=["Got you!","Down! Get down!","Nice try, inmate."],
 pain=["Agh!","Oof!","Ow! You're dead!"],
 mess=["Who made this mess? Somebody is mopping that up."])
LG={'g0':('am_fenrir',1.06),'g1':('am_onyx',1.0),'g2':('am_adam',1.05),'g3':('am_michael',1.04),'g4':('am_eric',1.08)}
C={
 'isaiah':('am_onyx',.86,dict(ask=["Thirty years laying pipe, and I'll tell you this: there are covers and slabs in here that were never set right. I could lend you a bar. But I can't read a thing without my spare glasses."],done=["There we are. Now I can see you're serious. Take the bar."],idle=["Slab, bar, patience. In that order."],hi=["Morning, son.","Watch your step. That floor's older than you."])),
 'rafael':('em_alex',.98,dict(ask=["My daughter writes every month. The wind took this one off the mail cart. Bring it back and I'll make you something useful."],done=["She got into college. Look at that. Here. I made this from a bed rail. Come back if you lose it."],idle=["You have all I can make. Use it."],spare=["Lost it already? I keep spares."],hi=["Que tal, my friend.","Careful. They are searching pockets today."])),
 'malik':('am_michael',.9,dict(ask=["I made bronze heads for museums. Bring me a tub of dough and I'll make one of you, asleep. They count heads, not heartbeats."],done=["Turn your face to the light. Good. By tonight your bed will never be empty."],idle=["Your head is under the bunk. It snores better than you do."],hi=["Good bone structure. Has anyone told you that?","Hands are for making things."])),
 'dez':('am_puck',1.08,dict(ask=["My radio's dead. Get me a battery and I'll drum along all night. Loud. You hear what I'm saying?"],done=["Now we've got rhythm. Make your noise under mine."],idle=["I've got the beat covered tonight."],hi=["Hey, hey. You hear that? Nothing. It's killing me.","Feel that? That's a groove."])),
 'andre':('am_echo',.96,dict(ask=["I've counted the guards' steps for four years. They change their minds now, but I still know their habits. My chess set is missing its queen, and I don't think well without her."],done=["The queen returns. From now on I'll tell you where every guard is."],idle=["Watch the red marks. Stay out of their way."],hi=["Three moves ahead. Always.","The tall one limps on Tuesdays."])),
 'terrence':('am_fenrir',.88,dict(ask=["I hold the heavyweight belt in here. Hands are my living, and somebody walked off with my wraps. Find them and I owe you one."],done=["That's right. Anything heavy, I'm there. And once a day I'll give the guards something to look at."],idle=["I gave them a show today. Tomorrow, champ."],go=["You ready? Say go, and every guard near the hall comes running to the yard door."],hi=["Keep your chin down, champ.","Hit first. Hit clean. Walk away."])),
 'mateo':('em_santa',1.0,dict(ask=["The cook always has the back room key for one hour. One hour is enough to press it into soap. Get me a bar."],done=["Give me a minute. And there. It's rough, but it turns."],idle=["Keep that key out of sight."],hi=["Don't eat the stew. Trust me.","I put extra on your tray."])),
 'kai':('pm_alex',1.0,dict(ask=["I patch the guards' uniforms. One jacket went missing on paper last week. I can fit it to you, but I lost my thread."],done=["Arms up. Perfect. From a distance, you're staff. Up close, you're not."],idle=["Keep your distance and keep walking."],spare=["They took the jacket? Lucky for you I always cut two."],hi=["Those trousers are a crime.","Stand straight. It hangs better."])),
 'doc':('bm_george',.95,dict(ask=["Sit. You look like a man who plans to get hurt. I'll keep a signed form in my drawer. If they drag you in, it covers you once."],idle=["I've already signed one form for you. Try not to need another."],hi=["Next, please.","Any pain? Besides the obvious?"])),
 'creed':('am_adam',.86,dict(taunt=["You splashed my boots. Put your hands up.","You looking at me? Come on then.","I've been bored all week. Let's go."],laugh=["Ha! Ha ha! Smooth."],pain=["Agh!","Ugh! Lucky shot."],beat=["All right! All right, enough. You win."],win=["Stay down. That's what I thought."],hi=["Walk away, small fry."])),
 'me':('am_liam',1.05,dict(pain=["Agh!","Ugh!","Oof!"],hit=["Hah!","Hup!"],relief=["Ahh. That's better."],strain=["Hnnng!","Come on, come on."],slip=["Whoa! Whoa!"],yes=["Yes, sir.","Just walking, officer."],urge=["I really need the bathroom."],clean=["Clean as a whistle."])),
 'pa':('bm_daniel',.95,dict(count=["Attention. Roll call. All inmates report to the main hall."],night=["Lights out in ten minutes. Return to your cells."],alarm=["Lockdown. Lockdown. An inmate is out of his cell."],morning=["Good morning, Block C. Cells are open."])),
}

CI={'sick':[("You look terrible, Harlan. Go home.",'am_onyx',1.0),("It's just a fever. That inmate in the infirmary bit me.",'am_echo',.86),("He bit you? Let me see that.",'am_onyx',1.0),("I'm so cold. I can't feel my hands.",'am_echo',.78),("Harlan! Harlan! Somebody get the doctor!",'am_onyx',1.12),("Control, officer down at the Block C desk.",'am_michael',1.08),("He's not breathing. Wait. He moved.",'am_onyx',.95),("Oh God. Get off him! Harlan, stop!",'am_michael',1.15),("Lockdown failure. All cell doors are open. Lockdown failure.",'bm_daniel',.95)],'scream':[("Aaaah! No! No! Aaaagh!",'am_onyx',1.1)]}
ZM=dict(bitten=["It bit me. Oh no. It bit me.","I'm bitten!"],cold=["I'm so cold.","I don't feel right."],dead=["They're all dead."],ammo=["I'm out!","Reloading!"],turn=["No. No, not like this."],start=["What the hell is going on out there?"])
if __name__=='__main__':
    from kokoro_onnx import Kokoro; k=Kokoro('src-data/kokoro.onnx','src-data/voices.bin')
    LX=[('ci',c,i,t,v,sp) for c,L in CI.items() for i,(t,v,sp) in enumerate(L)]+[('me',c,i,t,'am_liam',1.05) for c,L in ZM.items() for i,t in enumerate(L)]
    jobs=[(g,c,i,t,v,s) for g,(v,s) in LG.items() for c,L in G.items() for i,t in enumerate(L)]+[(w,c,i,t,v,s) for w,(v,s,D) in C.items() for c,L in D.items() for i,t in enumerate(L)]
    jobs+=LX
    os.makedirs('out/v',exist_ok=True); part,n=int(sys.argv[1]),int(sys.argv[2]); print(len(jobs))
    for j,(w,c,i,t,v,s) in enumerate(jobs):
        f=f'out/v/{w}_{c}_{i}.mp3'
        if j%n!=part or os.path.exists(f): continue
        loud=c in('spot','defy','down','grab','fight','taunt','pain','slip','radio'); a,r=k.create(t,voice=v,speed=s*(1.1 if loud else 1),lang='en-us'); a=np.asarray(a,'f4')
        e=np.where(np.abs(a)>.01)[0]; a=a[max(0,e[0]-300):e[-1]+1200] if len(e) else a
        if loud: a=np.tanh(a/np.abs(a).max()*2.4)
        a=a/np.sqrt((a**2).mean())*.1; a=np.clip(a,-.98,.98)
        subprocess.run(['ffmpeg','-y','-v','error','-f','f32le','-ar',str(r),'-ac','1','-i','-','-ar','24000','-b:a','40k','-write_xing','0','-id3v2_version','0',f],input=a.astype('f4').tobytes(),check=True)
    print('done')
