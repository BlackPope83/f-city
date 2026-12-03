import xml.etree.ElementTree as ET, json, math, sys
t=ET.parse(sys.argv[1]).getroot()
nodes={n.get('id'):(float(n.get('lat')),float(n.get('lon'))) for n in t.iter('node')}
lat0,lon0=float(sys.argv[2]),float(sys.argv[3])
R=6378137
def xy(i):
    la,lo=nodes[i]
    return [round((lo-lon0)*math.pi/180*R*math.cos(lat0*math.pi/180),1), round(-(la-lat0)*math.pi/180*R,1)]
ways={}
out={'wp':[],'pool':[],'b':[],'r':[],'w':[],'g':[],'p':[],'rail':[],'tr':[],'lamps':[]}
for w in t.iter('way'):
    nd=[n.get('ref') for n in w.iter('nd') if n.get('ref') in nodes]
    tags={x.get('k'):x.get('v') for x in w.iter('tag')}
    ways[w.get('id')]=nd
    if len(nd)<2: continue
    pts=[xy(i) for i in nd]
    if 'building' in tags:
        lv=tags.get('building:levels'); h=tags.get('height')
        out['b'].append({'p':pts,'t':tags['building'],'l':lv,'h':h,'n':tags.get('name')})
    elif 'highway' in tags:
        out['r'].append({'p':pts,'t':tags['highway'],'n':tags.get('name'),'ln':tags.get('lanes'),'o':tags.get('oneway'),'j':tags.get('junction')})
    elif tags.get('natural')=='water' or 'water' in tags:
        out['w'].append(pts)
    elif tags.get('landuse') in ('grass','greenfield','meadow') or tags.get('leisure') in ('garden','park','pitch') or tags.get('natural')=='scrub':
        out['g'].append({'p':pts,'t':tags.get('landuse') or tags.get('leisure') or tags.get('natural')})
    elif tags.get('leisure')=='water_park':
        out['wp'].append(pts)
    elif tags.get('leisure')=='swimming_pool':
        out['pool'].append(pts)
    elif tags.get('amenity')=='parking':
        out['p'].append(pts)
    elif tags.get('railway')=='rail':
        out['rail'].append(pts)
    elif tags.get('natural')=='tree_row':
        out['tr'].append(pts)
for r in t.iter('relation'):
    tags={x.get('k'):x.get('v') for x in r.iter('tag')}
    if tags.get('natural')=='water' or 'building' in tags:
        for m in r.iter('member'):
            if m.get('type')=='way' and m.get('role')=='outer' and m.get('ref') in ways and len(ways[m.get('ref')])>2:
                pts=[xy(i) for i in ways[m.get('ref')]]
                if 'building' in tags: out['b'].append({'p':pts,'t':tags['building'],'l':tags.get('building:levels'),'h':None,'n':tags.get('name')})
                else: out['w'].append(pts)
for n in t.iter('node'):
    tg={x.get('k'):x.get('v') for x in n.iter('tag')}
    if tg.get('highway')=='street_lamp': out['lamps'].append(xy(n.get('id')))
print({k:len(v) for k,v in out.items()},file=sys.stderr)
json.dump(out,open(sys.argv[4],'w'),separators=(',',':'))
