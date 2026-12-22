from io import BytesIO
from datetime import datetime, timezone
from uuid import uuid4
from xml.sax.saxutils import escape
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.graphics.shapes import Drawing, Rect, Line, Circle, String
import re

def visible_clinical(items):
    cleaned = [v.replace('; coexistence with iron deficiency is possible.', '.').replace('; ferritin criteria are limited by trimester and inflammation.', '.') for v in items]
    return [v for v in cleaned if not re.search(r'\b(?:iron|ferritin|tsat|transferrin)\b', v, re.I)]

def make_report(x,r):
    out=BytesIO(); navy=colors.HexColor('#203747'); gray=colors.HexColor('#e8f1f2')
    styles=getSampleStyleSheet(); body=ParagraphStyle('ReportBody',parent=styles['BodyText'],fontSize=9,leading=13,spaceAfter=5); heading=ParagraphStyle('Section',parent=styles['Heading2'],textColor=navy,fontSize=12,spaceBefore=12,spaceAfter=7)
    def p(v): return Paragraph(escape(str(v)),body)
    def pretty(v):
        labels={'not_anemic':'No anemia detected by Hb screening','mild':'Mild Anemia','moderate':'Moderate Anemia','severe':'Severe Anemia','undetermined':'Assessment inconclusive'}
        if v in labels: return labels[v]
        return str(v).replace('_',' ').capitalize() if v is not None else 'Not available'
    def table(rows,widths):
        t=Table([[p(v) for v in row] for row in rows],colWidths=widths,repeatRows=1,hAlign='LEFT');t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),gray),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,colors.HexColor('#f8f9fc')]),('VALIGN',(0,0),(-1,-1),'TOP'),('BOTTOMPADDING',(0,0),(-1,-1),5),('LINEBELOW',(0,0),(-1,0),.6,navy)]));return t
    story=[Paragraph('AnemoScan',styles['Title']),Paragraph('HEMATOLOGY | RESEARCH SCREENING', ParagraphStyle('Subtitle',parent=body,alignment=1,textColor=navy)),Paragraph('Anemia screening report',heading),p('Report ID: AS-'+uuid4().hex[:12].upper()),p('Generated: '+datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')),p('Blood collection: '+str(x.test_date or 'Not recorded')),table([['Name','Age / sex','Pregnancy'],[x.name or 'Not provided',f'{x.age_years:g} years / {pretty(x.sex)}',x.pregnancy+(f' / trimester {x.trimester}' if x.trimester else '')]],[190,160,149]),Paragraph('01  Laboratory measurements',heading)]
    limits=r.get('hemoglobin_cutoffs_g_dl'); adult=18<=x.age_years<=65 and x.pregnancy!='yes' and (x.sex=='male' or x.pregnancy=='no'); mcv=(x.mcv_reference_low,x.mcv_reference_high) if x.mcv_reference_low is not None else (80,100) if adult else None
    rows=[['Parameter','Measured value','Interpretive reference','Finding']]
    for key,label,unit,ref,flag in [('hemoglobin','Hemoglobin','g/dL',f'Adjusted Hb below {limits[0]:g}' if limits else 'Not established','See integrated assessment'),('rbc_count','RBC','10^12/L','Use lab range',''),('mcv','MCV','fL',f'{mcv[0]:g} - {mcv[1]:g}' if mcv else 'Use lab range',pretty(r['mcv_pattern'])),('mch','MCH','pg','Use lab range',''),('mchc','MCHC','g/dL','Use lab range',''),('rdw_cv','RDW-CV','%','Use lab range',''),('ferritin','Ferritin','ng/mL','Use lab range',''),('crp','CRP','mg/L','Context dependent',''),('tsat','TSAT','%','Use lab range','')]:
        v=getattr(x,key);rows.append([label,f'{v:g} {unit}' if v is not None else 'Not available',ref,(flag or 'See laboratory range') if v is not None else 'Not assessed'])
    story += [table(rows,[100,105,155,139]),p('Values transcribed by user; not independently measured. References are screening thresholds, not universal laboratory intervals.'),Paragraph('02  Integrated findings',heading),table([['Assessment','Result'],['Anemia severity',pretty(r['severity'])],['Morphology',pretty(r['mcv_pattern'])],['Machine learning: BTT screening',pretty(r['btt_screening'].get('classification') or r['btt_screening']['status'])]],[165,334])]
    adj=r['hemoglobin_adjustment']
    story.append(p(f"Measured Hb: {adj['measured_g_dl']} g/dL; Hb after available adjustments: {adj['adjusted_g_dl']} g/dL."))
    for v in [r['btt_screening'].get('reason'),*[v for v in visible_clinical(r['clinical_findings']) if v != 'Reported symptoms are nonspecific and require clinical interpretation.']]:
        if v: story.append(p(v))
    story += [p('Screening results require professional interpretation.'),Paragraph('03  Clinical context',heading),p('Symptoms reported: '+(', '.join(x.symptoms).replace('_',' ') or 'None reported; absence not confirmed')),p(f'Inflammation: {x.chronic_inflammation}; kidney disease: {x.kidney_disease}; heavy bleeding: {x.heavy_bleeding}'),Paragraph('04  Recommended next steps',heading)]
    for i,v in enumerate(visible_clinical(r['suggested_next_steps']),1): story.append(p(f'{i}. {v}'))
    story += [Paragraph('References and limitations',heading),p('Screening findings require clinical interpretation. Hb is not adjusted for elevation; smoking adjustment depends on available information.'),p(str(r.get('limitation') or '').replace('Provisional assessment.','').strip()),p('BTT model: no external validation; pregnancy eligibility in training was unverified; HPLC-normal controls do not establish a specific anemia cause. Symptoms alone cannot establish a cause.'),p('WHO hemoglobin guideline (2024): '+r['source'])]
    def footer(c,d):
        c.setStrokeColor(navy);c.line(48,43,547,43);c.setFont('Helvetica',8);c.setFillColor(navy);c.drawString(48,30,'AnemoScan | Research screening | Confidential if identified');c.drawRightString(547,30,f'Page {d.page}')
    SimpleDocTemplate(out,pagesize=A4,leftMargin=48,rightMargin=48,topMargin=35,bottomMargin=58).build(story,onFirstPage=footer,onLaterPages=footer);return out.getvalue()


def make_comparison_report(data):
    out=BytesIO(); navy=colors.HexColor('#203747'); teal=colors.HexColor('#397c80'); styles=getSampleStyleSheet()
    body=ParagraphStyle('ComparisonBody',parent=styles['BodyText'],fontSize=9,leading=13,spaceAfter=7)
    def p(v): return Paragraph(escape(str(v)),body)
    story=[Paragraph('AnemoScan',styles['Title']),Paragraph(data.kind+' | Research comparison',styles['Heading2']),p('Patient: '+data.name),p('Latest collection: '+str(data.date)),p('Generated: '+datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')),p('User-submitted comparison snapshot; not independently verified or diagnostic.')]
    for note in data.notes: story.append(p(note))
    n=max(len(r) for r in data.rows)
    if n:
        widths=[499/n]*n
        if n==5 and data.kind=='AnemoCompare': widths=[100,75,75,75,174]
        if n==6: widths=[85,65,65,65,65,154] if data.kind=='AnemoTrack' else [85,70,65,65,154,60]
        table=Table([[p(c) for c in row]+[p('')]*(n-len(row)) for row in data.rows],colWidths=widths,repeatRows=1)
        table.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#e8f1f2')),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,colors.HexColor('#f3f6f8')]),('VALIGN',(0,0),(-1,-1),'TOP'),('LINEBELOW',(0,0),(-1,0),1,teal)]));story.append(table)
    if data.kind=='AnemoCompare':
        values=[]
        for row in data.rows[1:]:
            if len(row)!=5: continue
            m=re.match(r'^\s*(\d+(?:\.\d+)?)',row[4])
            if m and 0<=float(m.group(1))<=100: values.append((row[0],float(m.group(1))))
        if values:
            story.append(Spacer(1,14));story.append(p('Population position | percentile rank'))
            chart=Drawing(499,40+25*len(values)); chart.add(String(155,8,'0',fontSize=8));chart.add(String(305,8,'50',fontSize=8));chart.add(String(455,8,'100',fontSize=8))
            for i,(label,value) in enumerate(values):
                y=chart.height-20-i*25;chart.add(String(0,y-3,label[:28],fontSize=8));chart.add(Line(155,y,455,y,strokeColor=colors.HexColor('#c5d9d6'),strokeWidth=5));chart.add(Circle(155+3*value,y,4,fillColor=teal,strokeColor=teal));chart.add(String(465,y-3,f'{value:g}',fontSize=8))
            story.append(chart)
    elif data.kind=='AnemoTrack':
        for row in data.rows[1:]:
            if len(row)==6 and row[0].startswith('Hb '):
                try: a,b=float(row[1]),float(row[2])
                except ValueError: break
                if not (0<=a<=40 and 0<=b<=40): break
                chart=Drawing(499,150);lo=min(a,b)-1;hi=max(a,b)+1
                y=lambda v:30+90*(v-lo)/(hi-lo)
                for i in range(4):
                    v=lo+(hi-lo)*i/3;chart.add(Line(65,y(v),440,y(v),strokeColor=colors.HexColor('#dce7e5')));chart.add(String(5,y(v)-3,f'{v:.1f}',fontSize=8))
                chart.add(Line(110,y(a),390,y(b),strokeColor=teal,strokeWidth=2));
                for x,v,label in [(110,a,'Previous'),(390,b,'Latest')]:
                    chart.add(Circle(x,y(v),4,fillColor=teal));chart.add(String(x,y(v)+8,f'{v:g}',fontSize=9,textAnchor='middle'));chart.add(String(x,12,label,fontSize=9,textAnchor='middle'))
                story.append(Spacer(1,12));story.append(p('Selected report comparison | measured Hb (g/dL)'));story.append(chart);break
    story.append(p('Academic research prototype. Synthetic data only. Population percentiles are descriptive, not diagnostic thresholds. Changes do not establish treatment efficacy.'))
    def footer(c,d):
        c.setStrokeColor(teal);c.line(48,43,547,43);c.setFont('Helvetica',8);c.setFillColor(navy);c.drawString(48,30,'AnemoScan | Research screening');c.drawRightString(547,30,f'Page {d.page}')
    SimpleDocTemplate(out,pagesize=A4,leftMargin=48,rightMargin=48,topMargin=35,bottomMargin=58).build(story,onFirstPage=footer,onLaterPages=footer);return out.getvalue()
