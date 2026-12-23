import re
import fitz

RULES = {
 'hemoglobin': (r'hemoglob(?:in|in)|haemoglobin|hb', r'g(?:m)?/dl|g/l', 30),
 'rbc_count': (r'(?:total )?rbc(?: count)?|red blood cell count', r'million/ul|mill/cumm|10\^?12/l|10\^?6/ul', 15),
 'mcv': (r'mean corpuscular volume|mcv', r'fl', 250),
 'mch': (r'mean corp(?:uscular)?\.? hemoglobin|mch', r'pg', 100),
 'mchc': (r'mch concentration|mean corpuscular hemoglobin concentration|mchc', r'g(?:m)?/dl|g/l', 60),
 'rdw_cv': (r'red cell dist\. width \(rdw-cv\)|red cell distribution width(?: \(rdw-cv\))?|rdw(?:-cv)?', r'%', 100),
 'ferritin': (r'(?:serum )?ferritin', r'ng/ml|ug/l', 100000),
 'crp': (r'c-reactive protein|crp', r'mg/l|mg/dl', 1000),
 'tsat': (r'transferrin saturation|tsat', r'%', 100),
}
NUM=r'\d+(?:\.\d+)?'
def parse_pages(pages):
    candidates={}; notes=[]
    def add(k,v): candidates.setdefault(k,set()).add(v)
    for text in pages:
        for line in text.splitlines():
            line=line.lower().strip().replace('µ','u').replace('μ','u').replace('¹²','12').replace('⁶','6').replace('–','-')
            for k,(label,unit,maximum) in RULES.items():
                m=re.match(r'^(?:'+label+r')(?:\s*\((?:hb|mcv|mch|mchc|crp|tsat)\))?\s*:?\s+('+NUM+r')\s+(.*)$',line)
                if not m: continue
                tail=m[2]; u=re.search(r'(?<![a-z0-9])('+unit+r')(?![a-z0-9])',tail)
                if not u: continue
                value=float(m[1]); symbol=u[1]
                if k in ('hemoglobin','mchc') and symbol=='g/l': value/=10
                if k=='crp' and symbol=='mg/dl': value*=10
                if 0<=value<=maximum and (value>0 or k in ('crp','ferritin','tsat')):
                    add(k,value)
                    if k=='mcv':
                        r=re.search('('+NUM+r')\s*-\s*('+NUM+')',tail)
                        if r and 0<float(r[1])<float(r[2])<=250:
                            add('mcv_reference_low',float(r[1]));add('mcv_reference_high',float(r[2]))
    values={k:next(iter(v)) for k,v in candidates.items() if len(v)==1}
    for k,v in candidates.items():
        if len(v)>1: notes.append('Conflicting '+k+' measurements; enter manually.')
    if 'mcv' not in values or not all(k in values for k in ('mcv_reference_low','mcv_reference_high')):
        for k in ('mcv_reference_low','mcv_reference_high'): values.pop(k,None)
    return {'values':values,'warnings':notes}

def extract(data):
    if data.startswith(b'%PDF-'): kind='pdf'
    elif data.startswith(b'\x89PNG\r\n\x1a\n'): kind='png'
    elif data.startswith(b'\xff\xd8\xff'): kind='jpeg'
    else: raise ValueError('Use PDF, JPG or PNG.')
    pages=[]
    with fitz.open(stream=data,filetype=kind) as doc:
        if doc.needs_pass or not 1<=len(doc)<=10: raise ValueError('Use an unlocked report of at most 10 pages.')
        for page in doc:
            text=page.get_text(sort=True) if kind=='pdf' else ''
            if len(text.strip())<80:
                if page.rect.width*page.rect.height>20000000: raise ValueError('Page too large.')
                tp=page.get_textpage_ocr(language='eng',dpi=150,full=True)
                text=page.get_text(sort=True,textpage=tp)
            pages.append(text)
    return parse_pages(pages)
