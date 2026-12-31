"""Drive-through scenery on existing Adriatic geometry, no change to race physics."""
START=730.; END=860.; CLEARANCE=7.0

def inside(track,dist,lat=0.):
    return track.circuit_def['id']=='ADRIATIC' and START<=dist<=END and abs(lat)<=track.width/2+2.5

def tunnel_faces(track):
    if track.circuit_def['id']!='ADRIATIC': return ()
    half=track.width/2+2.5
    def section(s):
        _,pos,nrm,_,y,_,_=track.sample_at_distance(s)
        return [(float(pos[0]+nrm[0]*x),float(y+h),float(pos[1]+nrm[1]*x)) for x,h in ((-half,-.5),(-half,5.4),(-half*.68,CLEARANCE),(half*.68,CLEARANCE),(half,5.4),(half,-.5))]
    faces=[]
    for s in range(int(START),int(END),5):
        a,b=section(s),section(min(s+5,END))
        for i,col in enumerate(((95,93,86),(116,112,100),(63,66,68),(116,112,100),(95,93,86))):
            faces.append(((a[i],a[i+1],b[i+1],b[i]),col))
        if (s-int(START))%15==0:
            # Small emissive ceiling panel.
            p,q=a[2],a[3]; r,t=b[2],b[3]
            def mid(u,v,k): return tuple(u[i]+(v[i]-u[i])*k-(.04 if i==1 else 0) for i in range(3))
            faces.append(((mid(p,q,.43),mid(p,q,.57),mid(r,t,.57),mid(r,t,.43)),(252,224,152)))
    return tuple(faces)
