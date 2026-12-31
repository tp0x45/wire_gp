"""Original fictional motorsport identities; visual geometry only, not physics."""
# Preserve stable historical race tags for championship/save compatibility.
TEAMS = (
 ('FER','SCUDERIA ROSSA',(224,29,47),(246,231,214),'ARROW'),
 ('MCL','PAPAYA WORKS',(255,128,24),(39,45,57),'BLADE'),
 ('MER','SILVER CURRENT',(188,202,210),(16,207,184),'SCULPT'),
 ('RBR','NIGHT HAWK',(39,61,120),(240,59,53),'ARROW'),
 ('AST','VERDANT RACING',(22,128,104),(211,235,72),'SCULPT'),
 ('WIL','COBALT MOTORSPORT',(36,105,226),(240,247,250),'BLADE'),
 ('ALP','PINK PULSE',(42,126,213),(245,112,181),'ARROW'),
 ('HAA','POLAR VELOCITY',(229,233,237),(226,39,52),'BLADE'),
 ('AUD','CARBON FOUR',(162,174,183),(239,55,65),'SCULPT'),
 ('RB ','AZURE CORSA',(227,235,246),(41,99,222),'ARROW'),
)
SHAPES=('CLASSIC','ARROW','BLADE','SCULPT')

def team_for(tag):
    return next((t for t in TEAMS if tag.startswith(t[0])),TEAMS[0])

def shape_point(pt,shape):
    """Shape nose, sidepod shoulder, engine cover and wings; leave wheel envelope and floor fixed."""
    x,y,z=pt
    if shape=='CLASSIC': return pt
    n,p,h,w={'ARROW':(.78,.91,1.02,.94),'BLADE':(1.12,.86,.92,1.0),'SCULPT':(.92,1.04,1.13,.88)}[shape]
    if z>.65 and abs(x)<=.28 and y>.15: x*=n
    if -1.46<=z<=.42 and .30<abs(x)<.76 and y>=.40: x*=p
    if -1.95<z<.03 and abs(x)<=.22 and y>.48: y=.48+(y-.48)*h
    if z>2.16 and abs(x)>.5 and y<.38: x*=w
    if z<-2.10 and abs(x)>.35 and y>.50: x*=w
    return x,y,z

def brand_faces(primary,accent,shape):
    """Color-block graphics on shoulder and rear wing; no third-party logo assets."""
    if shape=='CLASSIC': return []
    faces=[]
    for s in (-1,1):
        faces.append(([(s*.31,.456,-1.42),(s*.68,.456,-1.42),(s*.66,.491,-.64),(s*.37,.49,-.88)],accent))
        faces.append(([(s*.39,.49,-.80),(s*.66,.491,-.64),(s*.67,.502,-.43),(s*.47,.50,-.55)],(237,240,240)))
    return faces

def emblem_edges(shape):
    # Distinct original geometric badges, facing rear; avoid number plate at center.
    x=-.34; y=.80; z=-2.405
    points={'CLASSIC':(), 'ARROW':((-.07,0),(0,.07),(.07,0),(0,.025),(-.07,0)),
            'BLADE':((-.075,0),(-.025,.07),(.075,.07),(.025,0),(-.075,0)),
            'SCULPT':((-.07,.06),(-.07,0),(.07,0),(.07,.06),(-.07,.06))}[shape]
    return [((x+a[0],y+a[1],z),(x+b[0],y+b[1],z)) for a,b in zip(points,points[1:])]


def vector_color(rgb):
    """Lift dark livery colors on black vector backgrounds while preserving hue."""
    peak=max(rgb)
    if peak>=180: return rgb
    return tuple(round(c+(180-peak)*.58) for c in rgb)
