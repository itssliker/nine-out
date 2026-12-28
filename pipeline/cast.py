# every face is an original mix of base shapes
A,C,S='african','caucasian','asian'
f=lambda **k:{a.replace('__','/').replace('_','-'):v for a,v in k.items()}
CAST=[
 dict(id='isaiah',race={A:.95,C:.05},old=.62,bulk=.1,muscle=0,tone=(112,74,54),hair=(150,146,140),style='short',recede=1,beard=.75,beardlen=.011,stub=.9,grey=.6,face=f(nose__nose_scale_horiz_incr=.4,head__head_oval=.6,eyes__lr_eye_bag_incr=.7,mouth__mouth_laugh_lines_in=.6)),
 dict(id='terrence',race={A:1},old=.12,bulk=.3,muscle=.9,tone=(82,51,37),hair=(16,12,11),style='buzz',beard=0,stub=.5,face=f(head__head_square=.7,neck__neck_scale_horiz_incr=.8,chin__chin_width_incr=.6,nose__nose_width2_incr=.5,eyebrows__eyebrows_trans_down=.4)),
 dict(id='andre',race={A:.8,C:.2},old=.2,bulk=-.35,muscle=0,tone=(130,86,62),hair=(20,15,13),style='fade',beard=.35,beardlen=.004,stub=.8,face=f(head__head_rectangular=.6,nose__nose_scale_horiz_decr=.3,chin__chin_height_incr=.4,cheek__lr_cheek_bones_incr=.5)),
 dict(id='malik',race={A:1},old=.1,bulk=-.2,muscle=.2,tone=(92,57,40),hair=(17,13,12),style='locs',beard=.7,beardlen=.008,stub=.8,face=f(head__head_diamond=.6,nose__nose_flaring_incr=.4,mouth__mouth_lowerlip_volume_incr=.4,eyes__lr_eye_scale_incr=.2)),
 dict(id='dez',race={A:.72,C:.28},old=.05,bulk=-.3,muscle=0,tone=(150,102,74),hair=(22,16,14),style='afro',beard=0,stub=.35,face=f(head__head_round=.5,nose__nose_point_width_incr=.4,mouth__mouth_scale_horiz_incr=.3,eyebrows__eyebrows_trans_up=.4)),
 dict(id='rafael',race={C:.45,S:.55},old=.35,bulk=.35,muscle=.3,tone=(176,124,92),hair=(20,16,15),style='slick',beard=.42,mous=1,beardlen=.005,stub=.95,face=f(head__head_square=.4,nose__nose_hump_incr=.6,nose__nose_scale_vert_incr=.3,cheek__lr_cheek_volume_incr=.3,chin__chin_cleft_incr=.3)),
 dict(id='mateo',race={C:.75,S:.25},old=.22,bulk=.4,muscle=.1,tone=(203,154,124),hair=(62,38,24),style='short',beard=.85,beardlen=.012,stub=.9,eye=(88,104,72),face=f(head__head_round=.6,head__head_fat_incr=.4,nose__nose_volume_incr=.4,nose__nose_curve_concave=.3)),
 dict(id='kai',race={S:.85,C:.15},old=.05,bulk=-.35,muscle=.1,tone=(196,148,114),hair=(15,13,14),style='bun',beard=0,stub=.25,face=f(head__head_invertedtriangular=.5,cheek__lr_cheek_bones_incr=.6,nose__nose_scale_vert_decr=.2,chin__chin_triangle=.4)),
 dict(id='you',race={C:.6,A:.25,S:.15},old=.15,bulk=0,muscle=.35,tone=(182,130,98),hair=(30,22,18),style='fade',beard=0,stub=.85,face=f(head__head_rectangular=.35,chin__chin_prominent_incr=.4,nose__nose_width1_decr=.3,eyebrows__eyebrows_angle_down=.3)),
 dict(id='g0',race={C:1},old=.4,bulk=.35,muscle=.4,tone=(214,164,138),hair=(92,70,50),style='buzz',beard=.36,mous=1,beardlen=.006,stub=.6,eye=(96,120,140),face=f(head__head_square=.7,nose__nose_volume_incr=.6,neck__neck_scale_horiz_incr=.5,eyes__lr_eye_bag_incr=.6)),
 dict(id='g1',race={A:1},old=.25,bulk=.1,muscle=.6,tone=(104,66,47),hair=(16,13,12),style='buzz',beard=0,stub=.4,face=f(head__head_rectangular=.6,chin__chin_height_incr=.5,cheek__lr_cheek_bones_incr=.4)),
 dict(id='g2',race={C:.7,S:.3},old=.2,bulk=0,muscle=.5,tone=(198,150,120),hair=(34,24,18),style='buzz',beard=.5,beardlen=.006,stub=.9,face=f(head__head_oval=.7,nose__nose_hump_incr=.5,eyebrows__eyebrows_trans_down=.5)),
 dict(id='g3',race={A:.45,C:.55},old=.3,bulk=.45,muscle=.3,tone=(150,104,78),hair=(20,16,14),style='buzz',beard=0,stub=.8,face=f(head__head_round=.5,head__head_fat_incr=.6,nose__nose_width3_incr=.4)),
 dict(id='g4',race={C:.9,S:.1},old=.1,bulk=-.1,muscle=.4,tone=(222,176,150),hair=(120,84,54),style='buzz',beard=0,stub=.35,eye=(104,126,110),face=f(head__head_triangular=.5,nose__nose_scale_vert_incr=.4,nose__nose_point_up=.3)),
 dict(id='doc',race={C:.55,S:.45},old=.45,bulk=-.1,muscle=0,tone=(198,150,122),hair=(112,108,104),style='short',recede=.6,beard=.45,beardlen=.006,stub=.7,grey=.4,face=f(head__head_oval=.7,nose__nose_scale_vert_incr=.3,eyes__lr_eye_bag_incr=.4,cheek__lr_cheek_bones_incr=.3)),
]
