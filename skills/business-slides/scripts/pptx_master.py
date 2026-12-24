"""Promote verified dom-to-pptx frame shapes into a native master and layouts.

Only the single blank master/layout pair emitted by dom-to-pptx is accepted.
All body content and its relationships stay with the original slide.
"""
from copy import deepcopy
from uuid import uuid4
from lxml import etree as ET

NS = {'p':'http://schemas.openxmlformats.org/presentationml/2006/main',
      'a':'http://schemas.openxmlformats.org/drawingml/2006/main',
      'r':'http://schemas.openxmlformats.org/officeDocument/2006/relationships'}
MASTER = 'ppt/slideMasters/slideMaster1.xml'
MASTER_RELS = 'ppt/slideMasters/_rels/slideMaster1.xml.rels'
LAYOUT = 'ppt/slideLayouts/slideLayout{}.xml'
LAYOUT_RELS = 'ppt/slideLayouts/_rels/slideLayout{}.xml.rels'
THEME = 'ppt/theme/theme1.xml'
TYPES = '[Content_Types].xml'


def tag(key):
    prefix, local = key.split(':')
    return '{' + NS[prefix] + '}' + local


def find(node, path):
    return node.find(path, NS)


def add(node, key, **attrs):
    return ET.SubElement(node, tag(key), attrs)


def save(parts, path, node):
    parts[path] = ET.tostring(node, encoding='UTF-8', xml_declaration=True, standalone=True)


def relationship(rels, source, target=None):
    rel = deepcopy(source)
    used = {item.get('Id') for item in rels}
    rid = next(f'rId{i}' for i in range(1, len(used)+2) if f'rId{i}' not in used)
    rel.set('Id', rid)
    if target:
        rel.set('Target', target)
    rels.append(rel)
    return rid


def append_shape(tree, shape, name):
    copy = deepcopy(shape)
    info = find(copy, './/p:cNvPr')
    info.set('id', str(len(tree)))
    info.set('name', name)
    tree.append(copy)
    return copy


def matches(shape, box):
    xf = find(shape, 'p:spPr/a:xfrm')
    if xf is None:
        return False
    off, ext = find(xf,'a:off'), find(xf,'a:ext')
    coords = [off.get('x'), off.get('y'), ext.get('cx'), ext.get('cy')]
    # Allow Chromium's fractional pixel rounding, not nearby body shapes.
    return all(abs(int(v)/9525 - px) < 0.1 for v, px in zip(coords, box))


def get_shape(tree, field, page):
    kind, role = field['kind'], field['role']
    key = 'p:pic' if kind == 'image' else 'p:sp'
    found = [s for s in tree.findall(key, NS) if matches(s, field['box'])]
    if len(found) != 1:
        raise ValueError(f'Slide {page}: expected one {role}, found {len(found)}')
    shape = found[0]
    if kind == 'image':
        return shape
    text = ''.join(t.text or '' for t in shape.findall('.//a:t', NS))
    if text.split() != field.get('text', '').split():
        raise ValueError(f'Slide {page}: stale or mismatched {role} text')
    if kind == 'line':
        fill = find(shape, 'p:spPr/a:solidFill/a:srgbClr')
        if fill is None or fill.get('val').upper() != field['color'].lstrip('#').upper():
            raise ValueError(f'Slide {page}: wrong {role} fill')
    return shape


def font_style(node, fonts):
    for ea in node.findall('.//a:ea', NS) + node.findall('.//a:font[@script="Jpan"]', NS):
        ea.set('typeface', fonts['japanese'])
        ea.attrib.pop('charset', None)


def text_style(field, fonts):
    level = ET.Element(tag('a:lvl1pPr'), algn=field['align'][0], marL='0', indent='0')
    add(add(level,'a:lnSpc'),'a:spcPts',val=str(round(field['lineHeight']*75)))
    add(level,'a:buNone')
    props = add(level,'a:defRPr',sz=str(round(field['size']*75)), b=str(int(field['bold'])))
    add(add(props,'a:solidFill'),'a:srgbClr',val=field['color'].lstrip('#'))
    add(props,'a:latin',typeface=fonts['latin'])
    add(props,'a:ea',typeface=fonts['japanese'])
    return level


def placeholder(shape, field, cover, layout_tree, fonts):
    role = field['role']
    kind, idx, label = {
        'title': ('ctrTitle' if cover else 'title','0','タイトル'),
        'punch': ('subTitle','1','サブタイトル' if cover else 'パンチライン'),
        'number': ('sldNum','12','ページ番号'),
    }[role]
    find(shape,'p:nvSpPr/p:cNvPr').set('name',label)
    add(find(shape,'p:nvSpPr/p:nvPr'),'p:ph',type=kind,idx=idx)
    body = find(shape,'p:txBody')
    for paragraph in body.findall('a:p',NS):
        body.remove(paragraph)
    paragraph = add(body,'a:p')
    if role == 'number':
        run = add(paragraph,'a:fld',id='{'+str(uuid4()).upper()+'}',type='slidenum')
    else:
        run = add(paragraph,'a:r')
    add(run,'a:rPr',lang='ja-JP')
    add(run,'a:t').text = field['text']
    # A layout owns the frame geometry and typography, never the first slide's copy.
    if layout_tree is not None:
        sample = append_shape(layout_tree, shape, label)
        find(sample,'.//a:t').text = '‹#›' if role=='number' else label
        style = find(sample,'p:txBody/a:lstStyle')
        style.clear()
        style.append(text_style(field,fonts))
    find(shape,'p:spPr').clear()


def new_layout(parts, master, rels, types, index, cover, punch):
    layout = ET.fromstring(parts[LAYOUT.format(1)])
    links = ET.fromstring(parts[LAYOUT_RELS.format(1)])
    if index > 1:
        src = next(r for r in rels if r.get('Type').endswith('/slideLayout'))
        rid = relationship(rels,src,f'../slideLayouts/slideLayout{index}.xml')
        ids = find(master,'p:sldLayoutIdLst')
        add(ids,'p:sldLayoutId',id=str(max(int(i.get('id')) for i in ids)+1)).set(tag('r:id'),rid)
        entry = deepcopy(next(t for t in types if t.get('PartName')=='/'+LAYOUT.format(1)))
        entry.set('PartName','/'+LAYOUT.format(index))
        types.append(entry)
    layout.set('type','title' if cover else 'obj')
    cs = find(layout,'p:cSld')
    name = '表紙' if cover else '本文'
    if punch:
        name += 'と副題' if cover else 'とパンチライン'
    cs.set('name',name)
    bg = find(cs,'p:bg')
    if bg is not None:
        cs.remove(bg)
    return layout, links


def apply_master(parts, manifest):
    config, frames = manifest['master'], manifest['frames']
    fonts, colors = config['fonts'], config['colors']
    master, rels, theme, types = [ET.fromstring(parts[n]) for n in (MASTER,MASTER_RELS,THEME,TYPES)]
    tree = find(master,'p:cSld/p:spTree')
    if (len(tree)!=2 or len(find(master,'p:sldLayoutIdLst'))!=1 or
            len(find(ET.fromstring(parts[LAYOUT.format(1)]),'p:cSld/p:spTree'))!=2 or
            LAYOUT.format(2) in parts or len(frames)!=manifest['slideCount']):
        raise ValueError('Expected unmodified dom-to-pptx master, layout and slide count')
    find(master,'p:cSld').set('name',config['name'])
    find(master,'p:hf').set('sldNum','1' if config['brand']['showPageNumber'] else '0')
    theme.set('name', config['name'])
    font_style(theme, fonts)
    for font in theme.findall('.//a:latin', NS):
        font.set('typeface', fonts['latin'])
    palette = {'dk1':colors['text'], 'lt1':colors['background']}
    palette.update({f'accent{i}':v for i,v in enumerate(colors['series'][:6],1)})
    for name,value in palette.items():
        color = find(theme,'.//a:clrScheme/a:'+name)
        color.clear()
        add(color,'a:srgbClr',val=value.lstrip('#'))
    for key, style, spacing in [('title','titleStyle',1.4),('body','bodyStyle',1.5)]:
        base = find(master,'p:txStyles/p:'+style)
        base.clear()
        size = config['type'][key]
        base.append(text_style(dict(size=size,lineHeight=size*spacing,bold=False,
                                    color=colors['text'],align='left'),fonts))
    layouts = {}
    for n, frame in enumerate(frames,1):
        key = (frame['cover'],frame['hasPunch'])
        first = key not in layouts
        if first:
            idx = len(layouts)+1
            layouts[key] = (idx,*new_layout(parts,master,rels,types,idx,*key))
        idx, layout, links = layouts[key]
        layout_tree = find(layout,'p:cSld/p:spTree') if first else None
        sf = f'ppt/slides/slide{n}.xml'
        rf = f'ppt/slides/_rels/slide{n}.xml.rels'
        slide, src = ET.fromstring(parts[sf]), ET.fromstring(parts[rf])
        font_style(slide, fonts)
        st = find(slide,'p:cSld/p:spTree')
        assignment = next(r for r in src if r.get('Type').endswith('/slideLayout'))
        assignment.set('Target',f'../slideLayouts/slideLayout{idx}.xml')
        # An opaque export canvas would hide master graphics. Only remove the
        # exact plain background; keep all other unmarked objects on the slide.
        bg = get_shape(st,dict(kind='line',role='canvas',color=colors['background'],
                               box=[0,0,manifest['width'],manifest['height']]),n)
        if st.index(bg)!=2 or find(bg,'p:spPr/a:prstGeom').get('prst')!='rect':
            raise ValueError(f'Slide {n}: ambiguous canvas')
        st.remove(bg)
        moved = set()
        for field in frame['fields']:
            shape = get_shape(st,field,n)
            role = field['role']
            if role in ('title','punch','number'):
                placeholder(shape,field,frame['cover'],layout_tree,fonts)
                continue
            common = role in ('footerLine','footerLogo','confidential')
            copy_frame = n==1 if common else first
            if field['kind']=='image':
                blip = find(shape,'.//a:blip')
                rid = blip.get(tag('r:embed'))
                image = next(r for r in src if r.get('Id')==rid and r.get('Type').endswith('/image'))
                moved.add(image)
                if copy_frame:
                    blip.set(tag('r:embed'),relationship(rels if common else links,image))
            if copy_frame:
                append_shape(tree if common else layout_tree,shape,role)
            st.remove(shape)
        for image in moved:
            if not slide.xpath('//*[@r:embed=$rid]',namespaces=NS,rid=image.get('Id')):
                src.remove(image)
        save(parts,sf,slide)
        save(parts,rf,src)
    for idx,layout,links in layouts.values():
        save(parts,LAYOUT.format(idx),layout)
        save(parts,LAYOUT_RELS.format(idx),links)
    for path,node in [(MASTER,master),(MASTER_RELS,rels),(TYPES,types),(THEME,theme)]:
        save(parts,path,node)
