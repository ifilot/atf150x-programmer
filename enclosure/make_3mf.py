"""Pack the four OpenSCAD volumes into a two-object PrusaSlicer project."""
from collections import Counter
from pathlib import Path
from xml.etree import ElementTree as ET
from zipfile import ZipFile, ZIP_DEFLATED

root = Path(__file__).resolve().parent
output = root / 'ATF150X-rev2-enclosure.3mf'
core = 'http://schemas.microsoft.com/3dmanufacturing/core/2015/02'
model = ET.Element('model', xmlns=core, unit='millimeter')
ET.SubElement(model, 'metadata', name='Title').text = 'ATF150X rev2 enclosure'
resources = ET.SubElement(model, 'resources')
build = ET.SubElement(model, 'build')
model.set('xmlns:slic3rpe','http://schemas.slic3r.org/3mf/2017/06')
ET.SubElement(model, 'metadata', name='slic3rpe:Version3mf').text = '1'
model_config = ET.Element('config')
colors = '#162C49;#F2EDE1;#FF5722;#4F995D;#959595'
profile = []
preset = root / 'work/xl.ini'
if preset.exists():
    lines = preset.read_text(encoding='utf-8').splitlines()
else:
    with ZipFile(output) as existing:
        config = existing.read('Metadata/Slic3r_PE.config').decode()
    lines = [line.removeprefix('; ') for line in config.splitlines()]
for line in lines:
    key, sep, value = line.partition(' = ')
    if not sep or key.startswith('#'):
        continue
    if key in ('filament_colour', 'extruder_colour'):
        value = colors
    if key == 'perimeters':
        value = '4'
    if key in ('print_host','printhost_apikey','printhost_password','post_process'):
        assert not value
    profile.append('; '+key+' = '+value)

def add_volume(path, name, tool, offset, vertices, faces, settings):
    points = [tuple(map(float, line.split()[1:]))
              for line in (root/path).read_text().splitlines()
              if line.lstrip().startswith('vertex ')]
    len_before = len(vertices)
    index = {p: i+len_before
             for i, p in enumerate(dict.fromkeys(points))}
    start = len(faces)
    for x,y,z in index:
        ET.SubElement(vertices,'vertex',x=f'{x+145.71:.6f}',
                      y=f'{y+offset:.6f}',z=f'{z:.6f}')
    assert len(points)%3 == 0
    for i in range(0,len(points),3):
        a,b,c = (str(index[p]) for p in points[i:i+3])
        ET.SubElement(faces,'triangle',v1=a,v2=b,v3=c)
    volume = ET.SubElement(settings,'volume',firstid=str(start),lastid=str(len(faces)-1))
    for key, value in [('name',name), ('volume_type','ModelPart'), ('extruder',str(tool))]:
        ET.SubElement(volume,'metadata',type='volume',key=key,value=value)

parts = [
    ('Base',115.06,[('work/body.stl','Navy shell',1),('work/band.stl','Orange-red band',3)]),
    ('Lid',191.60,[('stl/lid.stl','Ivory cover',2),('work/inlays.stl','Orange-red stripes and pin 1',3)])]
for number,(name,offset,volumes) in enumerate(parts,1):
    settings = ET.SubElement(model_config,'object',id=str(number),instances_count='1')
    ET.SubElement(settings,'metadata',type='object',key='name',value=name)
    obj = ET.SubElement(resources,'object',id=str(number),type='model',name=name)
    mesh = ET.SubElement(obj,'mesh')
    vertices = ET.SubElement(mesh,'vertices')
    faces = ET.SubElement(mesh,'triangles')
    for path,title,tool in volumes:
        add_volume(path,title,tool,offset,vertices,faces,settings)
    ET.SubElement(build,'item',objectid=str(number),transform='1 0 0 0 1 0 0 0 1 0 0 0')

with ZipFile(output, 'w', compression=ZIP_DEFLATED) as archive:
    archive.writestr('[Content_Types].xml', '''<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
    <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
    <Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/>
</Types>''')
    archive.writestr('_rels/.rels', '''<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
    <Relationship Id="rel0" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel" Target="/3D/3dmodel.model"/>
</Relationships>''')
    archive.writestr('Metadata/Slic3r_PE_model.config',ET.tostring(model_config,encoding='utf-8',xml_declaration=True))
    archive.writestr('Metadata/Slic3r_PE.config','\n'.join(profile)+'\n')
    archive.writestr('Metadata/Prusa_Slicer_wipe_tower_information.xml',
                     '<wipe_tower_information bed_idx="0" position_x="60" position_y="145" rotation_deg="0"/>')
    archive.writestr('3D/3dmodel.model', ET.tostring(model, encoding='utf-8', xml_declaration=True))

with ZipFile(output) as archive:
    assert archive.testzip() is None
    doc = ET.fromstring(archive.read('3D/3dmodel.model'))
    settings = ET.fromstring(archive.read('Metadata/Slic3r_PE_model.config'))
    tools = [[v.find("metadata[@key='extruder']").get('value') for v in obj.findall('volume')]
             for obj in settings.findall('object')]
    assert tools == [['1','3'],['2','3']]
    items = doc.findall('.//{*}item')
    assert len(items) == 2
    previous = None
    for item in items:
        obj = doc.find(".//{*}object[@id='"+item.get('objectid')+"']")
        shift = list(map(float, item.get('transform').split()[-3:]))
        pts = [tuple(float(v.get(k))+d for k,d in zip('xyz', shift))
               for v in obj.findall('.//{*}vertex')]
        bounds = [(min(axis),max(axis)) for axis in zip(*pts)]
        assert bounds[2][0] == 0
        if previous is not None:
            assert bounds[1][0]-previous >= 7.999
        previous = bounds[1][1]
        edges = Counter()
        volume = 0
        for tri in obj.findall('.//{*}triangle'):
            i,j,k = [int(tri.get(key)) for key in ('v1','v2','v3')]
            edges.update([(i,j),(j,k),(k,i)])
            (a,b,c),(d,e,f),(g,h,l) = pts[i],pts[j],pts[k]
            volume += (a*(e*l-f*h)+b*(f*g-d*l)+c*(d*h-e*g))/6
        assert volume > 0 and all(edges[j,i]==n==1 for (i,j),n in edges.items())
        print(obj.get('name'), bounds, round(volume,2), 'mm³')
